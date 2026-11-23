import copy
import tempfile
import unittest
from pathlib import Path
import threading
from unittest.mock import patch
from autonomy import receipt_revalidation as rr, manifest, paths


class ReceiptRevalidationTests(unittest.TestCase):
    def test_stop_during_wait_reaches_runner_workspace(self):
        from autonomy import request_supervisor
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            supervisor, workspace = root / 'supervisor', root / 'workspace'
            supervisor.mkdir(); workspace.mkdir()
            waiting, stopped = threading.Event(), threading.Event()
            calls = []
            def simulated_quota_wait():
                waiting.set()
                while not stopped.wait(.02):
                    if (workspace / 'STOP').exists():
                        return
                calls.append('unsafe retry')
            with request_supervisor.relay_stop(supervisor, workspace):
                worker = threading.Thread(target=simulated_quota_wait)
                worker.start()
                self.assertTrue(waiting.wait(1))
                (supervisor / 'STOP').touch()
                worker.join(2)
                self.assertFalse(worker.is_alive())
                self.assertTrue((workspace / 'STOP').exists())
                stopped.set()
            self.assertEqual(calls, [])

    def test_exact_controller_log_failure_only(self):
        rr._check_failure({'checks': [{'check': {'file_exists': 'source'}, 'ok': True},
            {'check': {'write_scope': True}, 'ok': False, 'detail': 'expected'}]}, 'expected')

    def test_other_failure_or_other_file_never_waived(self):
        for row in ({'check': {'write_scope': True}, 'ok': False, 'detail': 'secret-file'},
                    {'check': {'execution_receipt': True}, 'ok': False, 'detail': 'expected'}):
            with self.assertRaises(ValueError): rr._check_failure({'checks': [row]}, 'expected')

    def test_additional_bad_check_is_not_masked(self):
        bad = {'check': {'write_scope': True}, 'ok': False, 'detail': 'expected'}
        with self.assertRaises(ValueError): rr._check_failure({'checks': [bad, bad]}, 'expected')

    def test_baseline_keeps_output_freshness_and_records_operator_changes(self):
        before = {'source.json': ['old', 1, 1], 'controller': ['old', 1, 1]}
        after = {'source.json': ['new', 2, 2], 'controller': ['new', 2, 2]}
        frozen = copy.deepcopy(before)
        result, log = rr._repair_baseline(before, after, ['controller'], {'controller'})
        self.assertEqual(result['source.json'], before['source.json'])
        self.assertEqual(result['controller'], after['controller'])
        self.assertEqual(log['controller']['before'], ['old', 1, 1])
        self.assertEqual(before, frozen)

    def test_unknown_operator_file_rejected(self):
        with self.assertRaises(ValueError): rr._repair_baseline({}, {'secret': ['x']}, ['secret'], set())

    def test_exact_controller_files_only_excluded(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            supervisor = root / 'autonomy/workspace/requests/MT-2026-11-16-test/supervisor'
            supervisor.mkdir(parents=True)
            (supervisor / 'lifecycle.json').write_text('{}')
            (supervisor / 'unexpected.json').write_text('{}')
            with patch.object(paths, 'PROJECT_ROOT', root):
                got = manifest.snapshot({'sandbox': {'allowed_write_paths': ['autonomy/**']}})
            self.assertFalse(any(p.endswith('/lifecycle.json') for p in got))
            self.assertTrue(any(p.endswith('/unexpected.json') for p in got))


if __name__ == '__main__':
    unittest.main()
