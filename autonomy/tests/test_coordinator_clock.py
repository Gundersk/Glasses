import unittest
from autonomy import coordinator_clock, state


class ClockTests(unittest.TestCase):
    def test_fresh_state_is_zero(self):
        self.assertEqual(coordinator_clock.used(state.default_state()), 0)

    def test_legacy_elapsed_is_not_reset(self):
        self.assertEqual(coordinator_clock.used({'night_started_ts': 100, 'updated': 362}), 262)

    def test_explicit_cumulative_wins_over_downtime(self):
        self.assertEqual(coordinator_clock.used({'request_coordinator_seconds': 15,
                                                'night_started_ts': 1, 'updated': 10000}), 15)

    def test_invalid_clock_is_rejected(self):
        for value in (True, -1, float('nan'), float('inf'), '0'):
            with self.assertRaises(ValueError):
                coordinator_clock.used({'request_coordinator_seconds': value})

    def test_backwards_legacy_clock_is_rejected(self):
        with self.assertRaises(ValueError):
            coordinator_clock.used({'night_started_ts': 100, 'updated': 99})
