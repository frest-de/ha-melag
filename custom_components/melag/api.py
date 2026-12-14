"""HTTP client for a MELAG instrument web server."""

import asyncio
from collections.abc import Callable
import logging
import re
import time

from aiohttp import ClientError, ClientSession, ClientTimeout

from .const import (
    CONNECT_TIMEOUT,
    DEVICE_MELATHERM,
    INDEX_REFRESH_SECONDS,
    MAX_PARALLEL_REQUESTS,
    REQUEST_TIMEOUT,
    RETRY_DELAY,
    STALE_PAGE_SECONDS,
    VERSION,
)
from .parser import (
    MelagSnapshot,
    NotMelagDevice,
    decode_html,
    detect_device,
    parse_device,
)

_LOGGER = logging.getLogger(__name__)

_USER_AGENT = f"HomeAssistant-melag/{VERSION}"
_TIMEOUT = ClientTimeout(total=REQUEST_TIMEOUT, connect=CONNECT_TIMEOUT)
_HEADERS = {"User-Agent": _USER_AGENT, "Accept": "text/html, */*;q=0.8"}

PAGE_INDEX = "/"
PAGE_STANDBY = "/standby.htm"
PAGE_STATUS = "/status.htm"
PAGE_INOUT = "/inout.htm"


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
    """Read the HTML pages of one instrument.

    The program page is read on every poll. The start page only carries the
    model and is reused for an hour. The status and in/out pages may be
    replaced by their last good copy for a few minutes when a single request
    fails, so one dropped connection does not make the device unavailable.
    """

    def __init__(
        self,
        session: ClientSession,
        host: str,
        port: int,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Create a client for an already normalized host and port."""
        self._session = session
        self._clock = clock
        self._slots = asyncio.Semaphore(MAX_PARALLEL_REQUESTS)
        self._pages: dict[str, tuple[float, str]] = {}
        self.host = host
        self.port = port

    async def async_fetch(self) -> MelagSnapshot:
        """Fetch and parse the live pages."""
        index_html = await self._index()
        pages = [PAGE_STANDBY, PAGE_STATUS]
        if detect_device(index_html) == DEVICE_MELATHERM:
            pages.append(PAGE_INOUT)
        results = await asyncio.gather(
            *(self._get(path) for path in pages), return_exceptions=True
        )
        for result in results:
            if isinstance(result, BaseException) and not isinstance(
                result, CannotConnect
            ):
                raise result
        fetched = dict(zip(pages, results, strict=True))

        standby = fetched[PAGE_STANDBY]
        if isinstance(standby, CannotConnect):
            raise standby
        status_html = self._fresh_or_stale(PAGE_STATUS, fetched[PAGE_STATUS])
        if status_html is None:
            raise fetched[PAGE_STATUS]
        inout_html = (
            self._fresh_or_stale(PAGE_INOUT, fetched[PAGE_INOUT])
            if PAGE_INOUT in fetched
            else None
        )
        return parse_device(index_html, standby, status_html, inout_html)

    async def _index(self) -> str:
        """Return the start page, read again only once an hour."""
        cached = self._pages.get(PAGE_INDEX)
        now = self._clock()
        if cached and now - cached[0] < INDEX_REFRESH_SECONDS:
            return cached[1]
        try:
            html = await self._get(PAGE_INDEX)
        except CannotConnect:
            if cached is None:
                raise
            _LOGGER.debug("Start page of %s failed, reusing the last copy", self.host)
            return cached[1]
        if detect_device(html) is None:
            raise NotMelagDevice("Response is not a MELAG web interface")
        self._pages[PAGE_INDEX] = (now, html)
        return html

    def _fresh_or_stale(self, path: str, result: str | BaseException) -> str | None:
        """Store a good page, or return its recent copy after a failure."""
        now = self._clock()
        if isinstance(result, str):
            self._pages[path] = (now, result)
            return result
        cached = self._pages.get(path)
        if cached and now - cached[0] < STALE_PAGE_SECONDS:
            _LOGGER.debug(
                "%s of %s failed (%s), reusing the copy from %.0f s ago",
                path,
                self.host,
                result,
                now - cached[0],
            )
            return cached[1]
        if path == PAGE_INOUT:
            _LOGGER.debug("%s has no readable in/out page", self.host)
        return None

    async def _get(self, path: str) -> str:
        """Download one page, retrying once after a dropped connection."""
        try:
            return await self._get_once(path)
        except CannotConnect as err:
            if isinstance(err.__cause__, TimeoutError) or err.__cause__ is None:
                raise
        await asyncio.sleep(RETRY_DELAY)
        return await self._get_once(path)

    async def _get_once(self, path: str) -> str:
        """Download one HTML page."""
        url = f"http://{self.host}:{self.port}{path}"
        async with self._slots:
            try:
                async with self._session.get(
                    url, timeout=_TIMEOUT, headers=_HEADERS
                ) as response:
                    if response.status != 200:
                        raise CannotConnect(f"{url} returned HTTP {response.status}")
                    payload = await response.read()
            except TimeoutError as err:
                raise CannotConnect(f"Timeout reading {self.host}") from err
            except ClientError as err:
                raise CannotConnect(f"Cannot reach {self.host}") from err
        return decode_html(payload)
