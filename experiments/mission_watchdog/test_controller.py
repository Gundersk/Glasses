import tempfile
import json
from unittest.mock import patch
import unittest
from pathlib import Path

from controller import Controller, QUOTA_WAIT, MAX_ATTEMPTS


class Clock:
    def __init__(self):
        self.now = 1000.0

    def time(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class Adapter:
    def __init__(self, statuses=None, resumes=None):
        self.calls = []
        self.statuses = list(statuses or [])
        self.resumes = list(resumes or [])

    def start(self, prompt):
        self.calls.append(("start", prompt))
        return "session-1"

    def status(self, session):
        self.calls.append(("status", session))
        return self.statuses.pop(0)

    def resume(self, session, prompt):
        self.calls.append(("resume", session))
        return self.resumes.pop(0)


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.clock = Clock()
        self.c = Controller(self.root / "state.json", self.root / "STOP", self.clock.time, self.clock.sleep)
        self.obs = {"worker_alive": False, "lifecycle": "partial", "facts_sha": "abc"}

    def test_busy_worker(self):
        self.assertEqual(self.c.step({**self.obs, "worker_alive": True})["action"], "wait")

    def test_unknown_worker(self):
        self.assertEqual(self.c.step({"lifecycle": "partial", "facts_sha": "x"})["action"], "wait")

    def test_accepted_complete_only(self):
        self.assertEqual(self.c.step({"lifecycle": "complete", "accepted_complete": True})["reason"], "accepted complete")
        self.assertEqual(self.c.step({"lifecycle": "complete"})["action"], "wait")

    def test_stop_file(self):
        (self.root / "STOP").touch()
        self.assertEqual(self.c.step(self.obs)["reason"], "STOP")

    def test_stop_interrupts_existing_mentor(self):
        class Stoppable(Adapter):
            def stop(self, session): self.calls.append(('stop', session))
        self.c.state.update(phase='inflight', session_id='session-1')
        (self.root / 'STOP').touch()
        adapter = Stoppable()
        self.assertEqual(self.c.run(adapter, lambda: self.obs)['reason'], 'STOP')
        self.assertEqual(adapter.calls, [('stop', 'session-1')])

    def test_partial_once_per_hash(self):
        self.assertEqual(self.c.step(self.obs)["action"], "wake")
        self.c.state["woken"].append("partial:abc")
        self.assertEqual(self.c.step(self.obs)["action"], "wait")
        self.assertEqual(self.c.step({**self.obs, "facts_sha": "def"})["action"], "wake")

    def test_blocked_once_per_cause(self):
        obs = {**self.obs, "lifecycle": "blocked", "facts_sha": "cause1"}
        self.c.state["woken"].append("blocked:cause1")
        self.assertEqual(self.c.step(obs)["action"], "wait")
        self.assertEqual(self.c.step({**obs, "facts_sha": "cause2"})["action"], "wake")

    def test_max_budget(self):
        self.c.state["attempts"] = MAX_ATTEMPTS
        self.assertEqual(self.c.step(self.obs)["reason"], "repair dispatch budget exhausted; unresolved")

    def test_crash_hold(self):
        self.c.state["phase"] = "dispatching"
        self.c._save()
        new = Controller(self.c.path, self.c.stop_file, self.clock.time, self.clock.sleep)
        adapter = Adapter()
        self.assertEqual(new.run(adapter, lambda: self.obs)["action"], "hold")
        self.assertEqual(adapter.calls, [])

    def test_inflight_polls_not_wakes(self):
        self.c.state.update(phase="inflight", session_id="s")
        self.assertEqual(self.c.step(self.obs)["action"], "poll")

    def test_quota_wait_virtual_and_same_session(self):
        adapter = Adapter([{"status": "quota"}, {"status": "complete"}], [{"status": "busy"}])
        def observe():
            if len(adapter.calls) >= 4:
                return {"lifecycle": "complete", "accepted_complete": True}
            return self.obs
        result = self.c.run(adapter, observe)
        self.assertEqual(result["reason"], "accepted complete")
        self.assertGreaterEqual(self.clock.now, 1000 + QUOTA_WAIT)
        self.assertEqual([c[0] for c in adapter.calls], ["start", "status", "resume", "status"])
        self.assertEqual(adapter.calls[2][1], "session-1")
        self.assertEqual(self.c.state["attempts"], 1)

    def test_quota_no_resume_while_worker_alive(self):
        self.c.state.update(phase="quota", retry_at=0, session_id="s")
        self.assertEqual(self.c.step({**self.obs, "worker_alive": True})["action"], "wait")

    def test_quota_known_retry(self):
        self.c.state.update(phase="inflight", session_id="s")
        self.c._result({"status": "quota", "retry_at": 1100})
        self.assertEqual(self.c.state["retry_at"], 1100)
        self.clock.now = 1100
        self.assertEqual(self.c.step(self.obs)["action"], "resume")

    def test_weekly_unknown_reset_not_assumed_five_hours(self):
        self.c.state.update(phase='inflight', session_id='s')
        self.c._result({'status': 'quota', 'weekly': True})
        self.assertGreater(self.c.state['retry_at'], self.c.state['deadline'])
        self.c._result({'status': 'quota', 'weekly': True, 'retry_at': self.clock.now - 1})
        self.assertGreater(self.c.state['retry_at'], self.c.state['deadline'])

    def test_bad_quota_timestamp_rejected(self):
        self.c.state.update(phase='inflight', session_id='s')
        for value in (float('nan'), float('inf'), 'tomorrow', True):
            with self.assertRaises(ValueError): self.c._result({'status': 'quota', 'retry_at': value})

    def test_bad_persisted_timestamp_rejected_after_restart(self):
        for value in (float('nan'), float('inf'), 'tomorrow', True, -1):
            state = dict(self.c.state, phase='quota', session_id='same', retry_at=value)
            self.c.path.write_text(json.dumps(state), encoding='utf-8')
            with self.assertRaises(ValueError):
                Controller(self.c.path, self.c.stop_file, self.clock.time, self.clock.sleep)

    def test_stale_quota_deadline_waits_full_fallback(self):
        self.c.state.update(phase='inflight', session_id='same')
        self.c._result({'status': 'quota', 'retry_at': self.clock.now - 1})
        self.assertEqual(self.c.state['retry_at'], self.clock.now + QUOTA_WAIT)

    def test_step_limit_continues_same_session_with_bound(self):
        adapter = Adapter([{'status': 'needs_continuation'}, {'status': 'complete'}], [{'status': 'busy'}])
        def observe():
            if len(adapter.calls) >= 4:
                return {'lifecycle': 'complete', 'accepted_complete': True}
            return self.obs
        self.c.run(adapter, observe)
        self.assertEqual([c[0] for c in adapter.calls], ['start', 'status', 'resume', 'status'])
        self.assertEqual(adapter.calls[2][1], 'session-1')
        self.assertEqual(self.c.state['attempts'], 2)

    def test_repeated_quota_no_attempt_increment(self):
        self.c.state.update(phase="quota", session_id="s", retry_at=1000, attempts=1)
        adapter = Adapter(resumes=[{"status": "quota", "retry_at": 1010}, {"status": "complete"}])
        def observe():
            return {"lifecycle": "complete", "accepted_complete": True} if len(adapter.calls) == 2 else self.obs
        self.c.run(adapter, observe)
        self.assertEqual(self.c.state["attempts"], 1)
        self.assertEqual([x[0] for x in adapter.calls], ["resume", "resume"])

    def test_deadline(self):
        self.clock.now = self.c.state["deadline"]
        self.assertIn("deadline", self.c.step(self.obs)["reason"])

    def test_no_default_adapter(self):
        with self.assertRaises(ValueError):
            self.c.run(None, lambda: self.obs)

    def test_exception_preserves_dispatching(self):
        class Broken(Adapter):
            def start(self, prompt):
                raise RuntimeError("uncertain")
        with self.assertRaises(RuntimeError):
            self.c.run(Broken(), lambda: self.obs)
        new = Controller(self.c.path, self.c.stop_file, self.clock.time, self.clock.sleep)
        self.assertEqual(new.step(self.obs)['action'], 'hold')

    def test_transient_windows_replace_error_is_retried(self):
        import controller
        original = controller.os.replace
        count = [0]
        def replace(source, target):
            count[0] += 1
            if count[0] == 1: raise PermissionError('simulated share violation')
            return original(source, target)
        with patch.object(controller.os, 'replace', side_effect=replace), patch.object(controller.time, 'sleep'):
            self.c._save()
        self.assertEqual(count[0], 2)
        self.assertEqual(json.loads(self.c.path.read_text())['phase'], 'idle')

    def test_permanent_write_failure_cannot_start_model(self):
        import controller
        adapter = Adapter()
        with patch.object(controller.os, 'replace', side_effect=PermissionError('denied')), patch.object(controller.time, 'sleep'):
            with self.assertRaises(PermissionError): self.c.run(adapter, lambda: self.obs)
        self.assertEqual(adapter.calls, [])
        self.assertEqual(json.loads(self.c.path.read_text())['phase'], 'idle')
        new = Controller(self.c.path, self.c.stop_file, self.clock.time, self.clock.sleep)
        self.assertEqual(new.step(self.obs)["action"], "wake")


if __name__ == "__main__":
    unittest.main()
