"""Client tests with a fake HTTP session and synthetic pages."""

import asyncio
import importlib.util
from pathlib import Path
import sys
from typing import Any, Self
import unittest

from test_parser import FIXTURES, parser


class _ClientError(Exception):
    """Stand-in for aiohttp.ClientError."""


def _load_api():
    """Load the client with a minimal aiohttp stand-in."""
    aiohttp = type(sys)("aiohttp")
    aiohttp.ClientError = _ClientError
    aiohttp.ClientSession = object
    aiohttp.ClientTimeout = lambda **kwargs: kwargs
    sys.modules["aiohttp"] = aiohttp
    component = Path(__file__).resolve().parents[1] / "custom_components" / "melag"
    spec = importlib.util.spec_from_file_location(
        "custom_components.melag.api", component / "api.py"
    )
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    module.__package__ = "custom_components.melag"
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


api = _load_api()


class _Response:
    """Async context manager that returns one page."""

    def __init__(self, session: Any, body: bytes) -> None:
        self._session = session
        self._body = body
        self.status = 200

    async def __aenter__(self) -> Self:
        self._session.active += 1
        self._session.peak = max(self._session.peak, self._session.active)
        await asyncio.sleep(0.01)
        return self

    async def __aexit__(self, *_args: object) -> None:
        self._session.active -= 1

    async def read(self) -> bytes:
        return self._body


class _Session:
    """Serve fixture files and fail on request for chosen paths."""

    def __init__(self, pages: dict[str, str | bytes]) -> None:
        self.pages = pages
        self.failing: dict[str, Exception] = {}
        self.calls: list[str] = []
        self.active = 0
        self.peak = 0

    def get(self, url: str, **_kwargs: object) -> _Response:
        path = "/" + url.split("/", 3)[3]
        self.calls.append(path)
        if path in self.failing:
            raise self.failing[path]
        page = self.pages[path]
        body = page if isinstance(page, bytes) else (FIXTURES / page).read_bytes()
        return _Response(self, body)


def _vacuklav_session() -> _Session:
    return _Session(
        {
            "/": "vacuklav_index.html",
            "/standby.htm": "vacuklav_standby.html",
            "/status.htm": "vacuklav_status.html",
        }
    )


class ClientTest(unittest.IsolatedAsyncioTestCase):
    """Caching, stale pages and connection limits."""

    def setUp(self) -> None:
        """Start every test at the same clock time."""
        self.now = 1000.0
        api.RETRY_DELAY = 0

    def _client(self, session: _Session):
        return api.MelagClient(session, "melag.invalid", 80, clock=lambda: self.now)

    async def test_start_page_is_cached(self) -> None:
        """The start page is read once, the live pages on every poll."""
        session = _vacuklav_session()
        client = self._client(session)
        await client.async_fetch()
        await client.async_fetch()
        self.assertEqual(session.calls.count("/"), 1)
        self.assertEqual(session.calls.count("/standby.htm"), 2)
        self.now += api.INDEX_REFRESH_SECONDS + 1
        await client.async_fetch()
        self.assertEqual(session.calls.count("/"), 2)

    async def test_status_failure_reuses_recent_copy(self) -> None:
        """A single failed status page keeps the last values for a while."""
        session = _vacuklav_session()
        client = self._client(session)
        first = await client.async_fetch()
        session.failing["/status.htm"] = TimeoutError()
        self.now += 60
        second = await client.async_fetch()
        self.assertEqual(second.serial, first.serial)
        self.assertEqual(second.values["batch_total"], 10)
        self.now += api.STALE_PAGE_SECONDS
        with self.assertRaises(api.CannotConnect):
            await client.async_fetch()

    async def test_status_is_required_on_first_read(self) -> None:
        """Without a good copy the serial would be missing, so the read fails."""
        session = _vacuklav_session()
        session.failing["/status.htm"] = TimeoutError()
        with self.assertRaises(api.CannotConnect):
            await self._client(session).async_fetch()

    async def test_program_page_failure_is_an_error(self) -> None:
        """The program page carries the state and is never replaced."""
        session = _vacuklav_session()
        client = self._client(session)
        await client.async_fetch()
        session.failing["/standby.htm"] = TimeoutError()
        with self.assertRaises(api.CannotConnect):
            await client.async_fetch()

    async def test_dropped_connection_is_retried_once(self) -> None:
        """A reset connection gets one more try, a timeout does not."""
        session = _vacuklav_session()
        client = self._client(session)
        await client.async_fetch()
        session.calls.clear()
        session.failing["/standby.htm"] = _ClientError()
        with self.assertRaises(api.CannotConnect):
            await client.async_fetch()
        self.assertEqual(session.calls.count("/standby.htm"), 2)
        session.calls.clear()
        session.failing["/standby.htm"] = TimeoutError()
        with self.assertRaises(api.CannotConnect):
            await client.async_fetch()
        self.assertEqual(session.calls.count("/standby.htm"), 1)

    async def test_melatherm_reads_inout_with_two_connections(self) -> None:
        """Three MELAtherm pages are read with at most two open requests."""
        session = _Session(
            {
                "/": "melatherm_index.html",
                "/standby.htm": "melatherm_standby.html",
                "/status.htm": "melatherm_status.html",
                "/inout.htm": "melatherm_inout.html",
            }
        )
        data = await self._client(session).async_fetch()
        self.assertEqual(data.device_type, parser.DEVICE_MELATHERM)
        self.assertIn("/inout.htm", session.calls)
        self.assertLessEqual(session.peak, api.MAX_PARALLEL_REQUESTS)
        self.assertEqual(session.peak, 2)

    async def test_missing_inout_page_is_optional(self) -> None:
        """A MELAtherm without an in/out page still updates."""
        session = _Session(
            {
                "/": "melatherm_index.html",
                "/standby.htm": "melatherm_standby.html",
                "/status.htm": "melatherm_status.html",
            }
        )
        session.failing["/inout.htm"] = TimeoutError()
        data = await self._client(session).async_fetch()
        self.assertEqual(data.state, parser.STATE_WARNING)

    async def test_unrelated_start_page_is_refused(self) -> None:
        """A router page is not cached as a MELAG start page."""
        session = _vacuklav_session()
        session.pages["/"] = b"<html><title>Router</title></html>"
        client = self._client(session)
        with self.assertRaises(parser.NotMelagDevice):
            await client.async_fetch()
        self.assertEqual(session.calls, ["/"])


if __name__ == "__main__":
    unittest.main()
