"""HTTP client for a MELAG instrument web server."""

import asyncio
import logging
import re

from aiohttp import ClientError, ClientSession, ClientTimeout

from .const import VERSION
from .parser import MelagSnapshot, decode_html, parse_device

_LOGGER = logging.getLogger(__name__)

_USER_AGENT = f"HomeAssistant-melag/{VERSION}"
_TIMEOUT = ClientTimeout(total=10)


class CannotConnect(Exception):
    """The instrument web server did not respond."""


def normalize_host_port(host: str, port: int) -> tuple[str, int]:
    """Accept a bare IP, a hostname, or a pasted browser URL."""
    raw = host.strip()
    raw = re.sub(r"^https?://", "", raw, flags=re.IGNORECASE).strip("/")
    raw = raw.split("/")[0]
    if raw.count(":") == 1:
        left, right = raw.rsplit(":", 1)
        if right.isdigit():
            return left, int(right)
    return raw, port


class MelagClient:
    """Read the HTML pages of one instrument."""

    def __init__(self, session: ClientSession, host: str, port: int) -> None:
        """Create a client for an already normalized host and port."""
        self._session = session
        self.host = host
        self.port = port

    async def async_fetch(self) -> MelagSnapshot:
        """Fetch and parse the live pages."""
        index_html = await self._get("/")
        standby_html, status_html = await asyncio.gather(
            self._get("/standby.htm"),
            self._get("/status.htm"),
        )
        inout_html: str | None = None
        if "MELAtherm" in index_html or "melatherm" in index_html.casefold():
            try:
                inout_html = await self._get("/inout.htm")
            except CannotConnect:
                _LOGGER.debug("MELAtherm at %s has no inout page", self.host)
        return parse_device(index_html, standby_html, status_html, inout_html)

    async def _get(self, path: str) -> str:
        """Download one HTML page."""
        url = f"http://{self.host}:{self.port}{path}"
        try:
            async with self._session.get(
                url,
                timeout=_TIMEOUT,
                headers={
                    "User-Agent": _USER_AGENT,
                    "Accept": "text/html, */*;q=0.8",
                },
            ) as response:
                if response.status != 200:
                    raise CannotConnect(f"{url} returned HTTP {response.status}")
                payload = await response.read()
        except (ClientError, TimeoutError) as err:
            raise CannotConnect(f"Cannot reach {self.host}") from err
        return decode_html(payload)
