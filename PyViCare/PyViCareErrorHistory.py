"""Device errors derived from the event history.

The event history returns device errors as raise and clear events, newest
first. ``active_errors()`` reads from one page which errors of a device stand.
"""

from collections.abc import Iterable
from datetime import UTC, datetime

from PyViCare.PyViCareEvent import ViCareEvent

_NO_TIME = datetime.min.replace(tzinfo=UTC)


def _time(event: ViCareEvent) -> datetime:
    return event.event_timestamp or event.created_at or _NO_TIME


def chronological(events: Iterable[ViCareEvent]) -> list[ViCareEvent]:
    """Order events oldest first.

    The API returns them newest first. Events of the same time keep the order
    they happened in, so a raise and the clear of the same second stay in
    that order. ``createdAt`` stands in for a missing ``eventTimestamp``.
    """
    # sorted() is stable: oldest arrival first among events of the same time
    oldest_arrival_first = list(events)
    oldest_arrival_first.reverse()
    return sorted(oldest_arrival_first, key=_time)


def active_errors(events: Iterable[ViCareEvent], device_id: str) -> list[ViCareEvent]:
    """Return the raises of the device's errors that stand, oldest first.

    Pass a page of ``device-error`` events as the API returns it. An error
    stands while its newest event on the page is a raise. Once its raise drops
    off the end of the page the error no longer counts, because its clear may
    have dropped off with it.
    """
    newest: dict[str, ViCareEvent] = {}
    for event in chronological(events):
        if event.device_id == device_id and event.error_code:
            newest[event.error_code] = event
    return sorted((event for event in newest.values() if event.active), key=_time)
