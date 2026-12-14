"""Reload this integration from disk without restarting Home Assistant.

The Marketplace asks for a restart after every update of an integration that
is already loaded. Once this module is running, that repair loads the new
files instead. The first install of this behavior still needs one restart,
because the code that listens for the repair is not in memory yet.
"""

import asyncio
import contextlib
import hashlib
import importlib
import importlib.util
import json
import logging
from pathlib import Path
import sys

from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import Event, HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.helpers.translation import async_invalidate_translations
from homeassistant.loader import (
    BASE_PRELOAD_PLATFORMS,
    async_clear_custom_components_cache,
)

from .const import DOMAIN, VERSION

_LOGGER = logging.getLogger(__name__)

_PACKAGE = __name__.rpartition(".")[0]
_ROOT = Path(__file__).parent
_SERVICE = "reload_code"
_DATA = f"{DOMAIN}_reload"
_RELOADING = f"{DOMAIN}_reload_running"
_RUNNING_CODE = ""


def _signature() -> str | None:
    """Hash the Python files and the manifest requirements."""
    try:
        digest = hashlib.sha256()
        paths = sorted(
            path for path in _ROOT.rglob("*.py") if "__pycache__" not in path.parts
        )
        for path in paths:
            digest.update(str(path.relative_to(_ROOT)).encode())
            digest.update(path.read_bytes())
        manifest = json.loads((_ROOT / "manifest.json").read_text(encoding="utf-8"))
        digest.update(json.dumps(manifest.get("requirements", [])).encode())
    except OSError:
        return None
    return digest.hexdigest()


_RUNNING_CODE = _signature() or ""


def _syntax_error() -> str | None:
    """Return the first Python file that does not compile."""
    paths = sorted(
        path for path in _ROOT.rglob("*.py") if "__pycache__" not in path.parts
    )
    for path in paths:
        try:
            compile(path.read_bytes(), str(path), "exec")
        except SyntaxError as err:
            return f"{path.relative_to(_ROOT)} line {err.lineno}: {err.msg}"
    return None


def _forget_code(hass: HomeAssistant) -> list[tuple[dict, str, object]]:
    """Drop cached modules so the next import reads the files again."""
    dropped: list[tuple[dict, str, object]] = []
    caches = (
        (sys.modules, _PACKAGE),
        (hass.data.get("components", {}), DOMAIN),
        (hass.data.get("missing_platforms", {}), DOMAIN),
    )
    for cache, root in caches:
        names = [name for name in cache if name == root or name.startswith(root + ".")]
        for name in names:
            dropped.append((cache, name, cache.pop(name)))
    importlib.invalidate_caches()
    return dropped


def _restore_code(dropped: list[tuple[dict, str, object]]) -> None:
    """Put modules removed by _forget_code back into their caches."""
    for cache, name, module in dropped:
        cache[name] = module
    parent, _, child = _PACKAGE.rpartition(".")
    if parent in sys.modules and _PACKAGE in sys.modules:
        setattr(sys.modules[parent], child, sys.modules[_PACKAGE])


def _import_code() -> None:
    """Import the package, its config flow, and its platforms."""
    importlib.import_module(_PACKAGE)
    importlib.import_module(f"{_PACKAGE}.config_flow")
    const = importlib.import_module(f"{_PACKAGE}.const")
    platforms = [platform.value for platform in const.PLATFORMS]
    for name in (*platforms, *BASE_PRELOAD_PLATFORMS):
        if importlib.util.find_spec(f"{_PACKAGE}.{name}") is not None:
            importlib.import_module(f"{_PACKAGE}.{name}")


def _clear_restart_repairs(hass: HomeAssistant) -> None:
    """Remove the Marketplace restart repair for this integration."""
    registry = ir.async_get(hass)
    for (domain, issue_id), issue in list(registry.issues.items()):
        if (
            domain == "marketplace"
            and issue_id.startswith("restart_required_")
            and issue.issue_domain == DOMAIN
        ):
            ir.async_delete_issue(hass, domain, issue_id)


def async_register(hass: HomeAssistant) -> None:
    """Register the admin action that reloads the integration."""

    async def _reload_code(_call: ServiceCall) -> None:
        """Reload the files that are currently on disk."""
        await _async_reload_code(hass)

    async_register_admin_service(hass, DOMAIN, _SERVICE, _reload_code)


async def async_setup_entry_done(hass: HomeAssistant) -> None:
    """Start watching for an update once an entry is running."""
    data = hass.data.setdefault(_DATA, {})
    if "unsub" not in data:

        async def _on_issue(event: Event) -> None:
            """Reload when the Marketplace asks for a restart of this integration."""
            if event.data.get("action") not in ("create", "update"):
                return
            if event.data.get("domain") != "marketplace":
                return
            issue_id = str(event.data.get("issue_id", ""))
            if not issue_id.startswith("restart_required_"):
                return
            if issue_id.endswith("_uninstall"):
                return
            issue = ir.async_get(hass).async_get_issue("marketplace", issue_id)
            if issue is None or issue.issue_domain != DOMAIN:
                return
            hass.async_create_task(_async_reload_after_update(hass))

        data["unsub"] = hass.bus.async_listen(
            ir.EVENT_REPAIRS_ISSUE_REGISTRY_UPDATED, _on_issue
        )
    if hass.data.get(_RELOADING):
        return
    signature = await hass.async_add_executor_job(_signature)
    if signature == _RUNNING_CODE:
        _clear_restart_repairs(hass)


def async_unload_entry_done(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Stop the update listener when the last entry unloads."""
    loaded = [
        item
        for item in hass.config_entries.async_entries(DOMAIN)
        if item is not entry and item.state is ConfigEntryState.LOADED
    ]
    if loaded:
        return
    unsub = hass.data.get(_DATA, {}).pop("unsub", None)
    if unsub:
        unsub()


async def _async_reload_after_update(hass: HomeAssistant) -> None:
    """Wait until the download has finished, then load the new files."""
    await asyncio.sleep(2)
    await _async_reload_if_updated(hass)


def _refresh_brand_metadata(hass: HomeAssistant) -> None:
    """Drop the cached directory listing so a new brand icon is visible.

    The loader records ``brand`` only while scanning custom components.
    An update writes ``brand/icon.png`` without a restart, and the
    Marketplace keeps serving the placeholder until that scan runs again.
    """
    async_clear_custom_components_cache(hass)


async def _async_reload_if_updated(hass: HomeAssistant) -> None:
    """Reload changed Python, or refresh brand metadata when only files changed."""
    if hass.data.get(_RELOADING):
        return
    signature = await hass.async_add_executor_job(_signature)
    if signature == _RUNNING_CODE:
        _refresh_brand_metadata(hass)
        _clear_restart_repairs(hass)
        _LOGGER.debug("Update did not change Python; brand metadata refreshed")
        return
    try:
        await _async_reload_code(hass)
    except HomeAssistantError:
        _LOGGER.exception("Update was downloaded but the new code did not load")


async def _async_restore_entries(
    entries: list[ConfigEntry], hass: HomeAssistant
) -> None:
    """Set entries up again after a failed reload."""
    for entry in entries:
        with contextlib.suppress(HomeAssistantError, RuntimeError, ValueError):
            await hass.config_entries.async_setup(entry.entry_id)


async def _async_reload_code(hass: HomeAssistant) -> None:
    """Unload, import the files on disk, and set the entries up again."""
    if hass.data.get(_RELOADING):
        raise HomeAssistantError("The integration is already reloading")
    problem = await hass.async_add_executor_job(_syntax_error)
    if problem:
        raise HomeAssistantError(f"The new files were not loaded: {problem}")

    entries = hass.config_entries.async_entries(
        DOMAIN, include_ignore=False, include_disabled=False
    )
    hass.data[_RELOADING] = True
    unloaded: list[ConfigEntry] = []
    try:
        try:
            for entry in entries:
                if not await hass.config_entries.async_unload(entry.entry_id):
                    raise HomeAssistantError(f"{entry.title} did not unload")
                unloaded.append(entry)
        except HomeAssistantError:
            await _async_restore_entries(unloaded, hass)
            raise

        previous = _forget_code(hass)
        old_flow = config_entries.HANDLERS.get(DOMAIN)
        try:
            await hass.async_add_import_executor_job(_import_code)
            component = sys.modules[_PACKAGE]
            if await component.async_setup(hass, {}) is False:
                raise HomeAssistantError("Setup of the new files failed")
            for entry in entries:
                await hass.config_entries.async_setup(entry.entry_id)
            broken = [
                entry.title
                for entry in entries
                if entry.state is ConfigEntryState.SETUP_ERROR
            ]
            if broken:
                raise HomeAssistantError(f"The new files did not set up {broken}")
        except Exception as err:  # noqa: BLE001
            _restore_code(previous)
            if old_flow is not None:
                config_entries.HANDLERS[DOMAIN] = old_flow
            component = sys.modules.get(_PACKAGE)
            if component is not None:
                with contextlib.suppress(HomeAssistantError, RuntimeError, ValueError):
                    await component.async_setup(hass, {})
            await _async_restore_entries(unloaded, hass)
            raise HomeAssistantError(
                f"The new files failed ({err}). The previous code is running again"
            ) from err
        loaded = sys.modules.get(f"{_PACKAGE}.const")
        version = getattr(loaded, "VERSION", VERSION)
        _refresh_brand_metadata(hass)
        async_invalidate_translations(hass, {DOMAIN})
        _clear_restart_repairs(hass)
        _LOGGER.info("Loaded integration files from disk, version %s", version)
    finally:
        hass.data.pop(_RELOADING, None)
