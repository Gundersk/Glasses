import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from autonomy import request_supervisor as s


class SupervisorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.ws = self.root / 'recovery'
        self.sup = self.root / 'supervisor'
        self.ws.mkdir()
        self.sup.mkdir()
        self.id = 'MT-2026-11-16-test'
        self.state = {'phase': 'PLAN', 'task': None, 'tasks': [],
                      'budget_used_usd': 0.4, 'request_coordinator_seconds': 90}
        self.save()

    def save(self):
        (self.ws / 'STATE.json').write_text(json.dumps(self.state), encoding='utf-8')

    def load(self):
        return json.loads((self.sup / 'lifecycle.json').read_text(encoding='utf-8'))

    def outcome(self, outcome, status):
        self.state.update(phase='DONE', tasks=[{'id': 'answer-mentor', 'status': status}])
        self.save()
        out = self.ws / 'outbox'
        out.mkdir(exist_ok=True)
        (out / 'facts.json').write_text(json.dumps({'request_id': self.id, 'request_outcome': outcome}), encoding='utf-8')
        (out / 'report.md').write_text('report', encoding='utf-8')

    def run_loop(self, tick, **kwargs):
        return s.run_loop(self.id, self.ws, self.sup, tick=tick, **kwargs)

    def test_terminal_complete_no_tick(self):
        self.outcome('complete', 'done')
        self.assertEqual(self.run_loop(lambda: self.fail('tick')), 'complete')
        self.assertEqual(len(self.load()['outcome_hash']), 64)

    def test_terminal_blocked_no_tick(self):
        self.outcome('blocked', 'failed')
        self.assertEqual(self.run_loop(lambda: self.fail('tick')), 'blocked')
        self.assertEqual(self.load()['status'], 'finished')

    def test_terminal_partial_distinct(self):
        self.outcome('partial', 'partial')
        self.assertEqual(self.run_loop(lambda: self.fail('tick')), 'partial')

    def test_unaccepted_complete_is_blocked(self):
        self.outcome('complete', 'failed')
        self.assertEqual(self.run_loop(lambda: self.fail('tick')), 'blocked')

    def test_incomplete_retries_without_reset(self):
        calls = []
        def tick():
            current = json.loads((self.ws / 'STATE.json').read_text(encoding='utf-8'))
            calls.append((current['budget_used_usd'], current['request_coordinator_seconds']))
            if len(calls) == 2:
                self.outcome('complete', 'done')
        self.assertEqual(self.run_loop(tick), 'complete')
        self.assertEqual(calls, [(0.4, 90), (0.4, 90)])

    def test_five_hour_quota_no_tick_before_deadline(self):
        self.state['subscription_blocked'] = {'reason': 'quota', 'until': 18000}
        self.save()
        now = [0]
        calls = []
        def sleep(seconds):
            self.assertFalse(calls)
            now[0] += seconds
        def tick():
            calls.append(now[0])
            self.outcome('complete', 'done')
        self.assertEqual(self.run_loop(tick, clock=lambda: now[0], sleep=sleep), 'complete')
        self.assertEqual(calls, [18000])

    def test_max_three_ticks(self):
        calls = []
        self.assertEqual(self.run_loop(lambda: calls.append(1)), 'blocked')
        self.assertEqual(len(calls), 3)

    def test_stop_prevents_tick(self):
        (self.sup / 'STOP').touch()
        self.assertEqual(self.run_loop(lambda: self.fail('tick')), 'blocked')
        self.assertEqual(self.load()['status'], 'stopped')

    def test_lease_duplicate(self):
        with s.lease(self.sup):
            with self.assertRaises(RuntimeError):
                with s.lease(self.sup):
                    pass

    def test_exception_sanitized_and_no_retry(self):
        calls = []
        def tick():
            calls.append(1)
            raise ValueError('secret')
        self.assertEqual(self.run_loop(tick), 'blocked')
        self.assertEqual(calls, [1])
        self.assertEqual(self.load()['errors'], ['ValueError'])
        self.assertNotIn('secret', (self.sup / 'lifecycle.json').read_text())

    def test_interrupted_wait_is_not_replayed(self):
        self.state['subscription_wait'] = {'reason': 'quota', 'until': 18000}
        self.save()
        self.assertEqual(self.run_loop(lambda: self.fail('tick')), 'blocked')

    def test_inflight_state_not_retried(self):
        calls = []
        def tick():
            calls.append(1)
            self.state.update(phase='EXECUTE', task={'id': 'answer-mentor'})
            self.save()
        self.assertEqual(self.run_loop(tick), 'blocked')
        self.assertEqual(calls, [1])

    def test_stale_lease_removed_only_for_dead_pid(self):
        (self.sup / 'lease.json').write_text('{"pid": 123}', encoding='utf-8')
        with patch.object(s, '_alive', return_value=False):
            with s.lease(self.sup):
                self.assertEqual(json.loads((self.sup / 'lease.json').read_text())['pid'], s.os.getpid())

    def test_invalid_recovery_cannot_create_lease(self):
        with patch.object(s.intake, 'root', return_value=self.ws.parent), \
             patch.object(s.collection_recovery, 'inspect', side_effect=ValueError('invalid')), \
             patch.object(s, 'lease') as acquire:
            with self.assertRaises(ValueError):
                s.supervise('MT-2026-11-16-test', self.ws)
            acquire.assert_not_called()


if __name__ == '__main__':
    unittest.main()
