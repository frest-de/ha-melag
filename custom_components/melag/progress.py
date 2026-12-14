"""Program progress from the instrument clock or a shrinking remaining time."""

from .const import STATE_FINISHED, STATE_RUNNING


def progress_from_times(elapsed: int | None, remaining: int | None) -> int | None:
    """Return percent when the page shows both elapsed and remaining minutes."""
    if elapsed is None or remaining is None:
        return None
    total = elapsed + remaining
    if total <= 0:
        return None
    return round(100 * elapsed / total)


class CycleProgress:
    """Remember the longest countdown seen during the current run.

    The instruments do not report a percentage. A percent is published only
    after the remaining time has decreased, using the highest remaining value
    of that run as the duration. A program that is already running when Home
    Assistant starts stays without a percent until the countdown moves.
    """

    def __init__(self) -> None:
        """Start with no observed cycle."""
        self._total: int | None = None

    def update(self, state: str, remaining: int | None) -> int | None:
        """Return the percent of the current run, or None when it is unknown."""
        if state == STATE_FINISHED:
            self._total = None
            return 100
        if state != STATE_RUNNING:
            self._total = None
            return None
        if remaining is None:
            return None
        if self._total is None or remaining > self._total:
            self._total = remaining
            return None
        if remaining == self._total or self._total <= 0:
            return None
        return round(100 * (self._total - remaining) / self._total)
