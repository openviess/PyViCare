import unittest
from typing import Any

from PyViCare.PyViCareErrorHistory import active_errors, chronological
from PyViCare.PyViCareEvent import ViCareEvent
from tests.helper import readJson


def error_event(error_code: str, active: bool, timestamp: str | None,
                device_id: str = '0', created_at: str | None = None) -> ViCareEvent:
    raw: dict[str, Any] = {
        'eventType': 'device-error',
        'body': {'errorCode': error_code, 'deviceId': device_id, 'active': active},
    }
    if timestamp is not None:
        raw['eventTimestamp'] = timestamp
    if created_at is not None:
        raw['createdAt'] = created_at
    return ViCareEvent(raw)


def codes(events: list[ViCareEvent]) -> list[tuple[str | None, bool]]:
    return [(event.error_code, event.active) for event in events]


RAISE = error_event('F.380', True, '2026-11-26T01:17:32.000Z')
CLEAR = error_event('F.380', False, '2026-11-26T15:29:59.000Z')


class ChronologicalTest(unittest.TestCase):

    def test_oldest_first(self):
        # the API returns the newest first
        self.assertEqual(codes(chronological([CLEAR, RAISE])), [('F.380', True), ('F.380', False)])

    def test_equal_times_keep_the_order_they_happened_in(self):
        raised = error_event('F.380', True, '2026-11-26T01:17:32.000Z')
        cleared = error_event('F.380', False, '2026-11-26T01:17:32.000Z')
        self.assertEqual(codes(chronological([cleared, raised])), [('F.380', True), ('F.380', False)])

    def test_created_at_stands_in_for_a_missing_timestamp(self):
        late = error_event('F.357', True, None, created_at='2026-11-27T00:00:00.000Z')
        self.assertEqual(codes(chronological([late, RAISE])), [('F.380', True), ('F.357', True)])


class ActiveErrorsTest(unittest.TestCase):

    def test_recorded_page(self):
        page = readJson('response/events/device-error.json')
        events = [ViCareEvent(entry) for entry in page['data']]
        # the newest f4 is the clear
        self.assertEqual(active_errors(events, '0'), [])

    def test_newest_event_decides(self):
        self.assertEqual(codes(active_errors([RAISE], '0')), [('F.380', True)])
        self.assertEqual(active_errors([CLEAR, RAISE], '0'), [])
        raised_again = error_event('F.380', True, '2026-11-27T08:00:00.000Z')
        self.assertEqual(codes(active_errors([raised_again, CLEAR, RAISE], '0')), [('F.380', True)])

    def test_raise_and_clear_of_the_same_second(self):
        raised = error_event('F.380', True, '2026-11-26T01:17:32.000Z')
        cleared = error_event('F.380', False, '2026-11-26T01:17:32.000Z')
        self.assertEqual(active_errors([cleared, raised], '0'), [])

    def test_oldest_first(self):
        standing = error_event('F.357', True, '2026-11-27T08:00:00.000Z')
        self.assertEqual(codes(active_errors([standing, RAISE], '0')), [('F.380', True), ('F.357', True)])

    def test_only_the_device(self):
        other_device = error_event('F.4', True, '2026-11-27T09:00:00.000Z', device_id='1')
        self.assertEqual(codes(active_errors([other_device, RAISE], '0')), [('F.380', True)])
        self.assertEqual(codes(active_errors([other_device, RAISE], '1')), [('F.4', True)])

    def test_a_clear_without_its_raise(self):
        # the raise dropped off the end of the page
        self.assertEqual(active_errors([CLEAR], '0'), [])

    def test_events_without_a_code_are_ignored(self):
        nameless = ViCareEvent({'eventType': 'device-error', 'body': {'deviceId': '0', 'active': True}})
        self.assertEqual(active_errors([nameless], '0'), [])
