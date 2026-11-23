"""Pure offline wrapper recovery tests: no local run, model or network needed."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from autonomy import author_evidence, context_packets, intake, packing_recovery, paths, request_research, runner


class PackingRecoveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.workspace = self.root / 'workspace'
        for obj, name, value in ((paths, 'PROJECT_ROOT', self.root),
                                 (paths, 'WORKSPACE', self.workspace),
                                 (runner, '_ACTIVE_REQUEST', {'spec': {
                                     'id': 'MT-2026-11-15-fixture', 'kind': 'research',
                                     'research_queries': ['fixture']}})):
            p = patch.object(obj, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.cfg = {'night': {'context_audit_enabled': True, 'context_max_chars': 220000,
                              'input_chars_per_file': 24000}, 'sandbox': {}}
        self.st = {'phase': 'EXECUTE', 'task': {'id': 'answer-mentor', 'iter': 0},
                   'request_answer_attempts': 1, 'request_sources_attempted': 4,
                   'budget_used_usd': 0.25}
        base = intake.root('MT-2026-11-15-fixture')
        self.inputs = []
        self.required = {}
        for name, content in [('request.json', 'REQ' * 4000), ('context.md', 'CTX' * 4000)]:
            path = base / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8')
            self.inputs.append(intake.rel(path))
            self.required[intake.rel(path)] = content
        scope = self.root / 'docs/scope.md'
        scope.parent.mkdir(parents=True, exist_ok=True)
        scope.write_text('SCOPE' * 2500, encoding='utf-8')
        self.required['docs/scope.md'] = scope.read_text(encoding='utf-8')
        self.inputs.append('docs/scope.md')
        for i in range(10):
            name = f'optional-{i}.md'
            (self.root / name).write_text('SECRET_RAW_MARKER_' + 'x' * 25000, encoding='utf-8')
            self.inputs.append(name)
        self.inputs += [intake.rel(base / 'sources-0.md'), intake.rel(base / 'sources-0.md.json')]
        self.bundle = json.dumps({'sources': [], 'unavailable_sources': [],
                                  'fixture': 'EVIDENCE_EXACT_URL_https://example.test/paper'})
        self.calls, self.payloads, self.captures = [], [], []
        self.rt = Mock()
        self.rt.call.return_value = 'model-mock-result'
        for obj, name, kwargs in (
            (request_research, 'policy', {'return_value': None}),
            (author_evidence, 'author_bundle', {'return_value': self.bundle}),
            (context_packets, 'handoff', {'return_value': {'fixture': 'handoff'}}),
            (context_packets, 'save_manifest', {'return_value': None}),
        ):
            p = patch.object(obj, name, **kwargs)
            p.start()
            self.addCleanup(p.stop)

    def phase(self, *, always_overflow=False, error=None, explode=False):
        def phase_execute(cfg, st, log, rt):
            self.calls.append(copy.deepcopy(cfg))
            self.captures.append(runner._CONTEXT_CAPTURE.get())
            body = runner._request_author_inputs({'inputs': self.inputs}, cfg, 0)
            self.payloads.append(body)
            if error:
                raise context_packets.ContextError(error)
            if always_overflow:
                raise context_packets.ContextError('packet_too_large')
            messages = [{'role': 'user', 'content': body}]
            rt.preflight(st, messages)
            if explode:
                raise RuntimeError('synthetic exception')
            return rt.call('executor', st, messages)
        return runner._audited_context(phase_execute)

    def test_known_overflow_retries_once_and_calls_mock(self):
        self.assertEqual(self.phase()(self.cfg, self.st, Mock(), self.rt), 'model-mock-result')
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(self.st['context_pack_repairs'], 1)
        self.rt.call.assert_called_once()
        self.assertGreater(len(self.payloads[0]), 220000)
        self.assertLess(len(self.payloads[1]), 220000)

    def test_second_overflow_reports_without_call_or_quota_change(self):
        before = {k: self.st[k] for k in ('request_answer_attempts', 'request_sources_attempted', 'budget_used_usd')}
        self.phase(always_overflow=True)(self.cfg, self.st, Mock(), self.rt)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(self.st['phase'], 'REPORT')
        self.assertEqual(self.st['context_failure'], 'packet_too_large')
        self.rt.call.assert_not_called()
        self.assertEqual(before, {k: self.st[k] for k in before})

    def test_unknown_context_error_does_not_repair(self):
        with patch.object(packing_recovery, 'prepare', wraps=packing_recovery.prepare) as prepare:
            self.phase(error='path_denied')(self.cfg, self.st, Mock(), self.rt)
        prepare.assert_not_called()
        self.assertEqual(self.st['context_failure'], 'path_denied')
        self.assertEqual(self.st['phase'], 'REPORT')
        self.rt.call.assert_not_called()

    def test_journal_failure_is_reported_by_wrapper(self):
        before = self.st['request_answer_attempts']
        with patch.object(packing_recovery.json, 'dump', side_effect=OSError('journal error')):
            self.phase(always_overflow=True)(self.cfg, self.st, Mock(), self.rt)
        self.assertEqual(self.st['context_failure'], 'repair_journal_failed')
        self.assertEqual(self.st['phase'], 'REPORT')
        self.assertEqual(self.st['request_answer_attempts'], before)
        self.assertNotIn('context_pack_repairs', self.st)
        self.rt.call.assert_not_called()

    def test_contextvar_restored_after_recursive_retry_and_success(self):
        sentinel = context_packets.Capture()
        token = runner._CONTEXT_CAPTURE.set(sentinel)
        try:
            self.phase()(self.cfg, self.st, Mock(), self.rt)
            self.assertIs(runner._CONTEXT_CAPTURE.get(), sentinel)
            self.assertEqual(len(self.captures), 2)
            self.assertIsNot(self.captures[0], self.captures[1])
            self.assertIsNot(self.captures[0], sentinel)
        finally:
            runner._CONTEXT_CAPTURE.reset(token)

    def test_contextvar_restored_after_recursive_retry_exception(self):
        sentinel = context_packets.Capture()
        token = runner._CONTEXT_CAPTURE.set(sentinel)
        try:
            with self.assertRaises(RuntimeError):
                self.phase(explode=True)(self.cfg, self.st, Mock(), self.rt)
            self.assertEqual(len(self.captures), 2)
            self.assertIs(runner._CONTEXT_CAPTURE.get(), sentinel)
        finally:
            runner._CONTEXT_CAPTURE.reset(token)

    def test_bundle_and_required_data_identical_across_retry(self):
        self.phase()(self.cfg, self.st, Mock(), self.rt)
        for body in self.payloads:
            self.assertEqual(body.count(self.bundle), 1)
            for content in self.required.values():
                self.assertIn(content, body)
        sent = self.rt.call.call_args.args[2][0]['content']
        self.assertIn(self.bundle, sent)
        for content in self.required.values():
            self.assertIn(content, sent)

    def test_journal_contains_no_raw_input_or_secret_marker(self):
        self.phase()(self.cfg, self.st, Mock(), self.rt)
        journal = (self.root / self.st['context_pack_repair_journal']).read_text(encoding='utf-8')
        self.assertNotIn('SECRET_RAW_MARKER_', journal)
        self.assertNotIn(self.bundle, journal)
        for content in self.required.values():
            self.assertNotIn(content, journal)
        self.assertTrue(json.loads(journal)['files_before'])

    def test_repair_is_idempotent_and_journal_single(self):
        self.phase(always_overflow=True)(self.cfg, self.st, Mock(), self.rt)
        self.assertIsNone(packing_recovery.prepare(self.cfg, self.st, context_packets.Capture()))
        self.assertEqual(len(list(self.workspace.glob('packing-repair-*.json'))), 1)
        self.assertEqual(len(self.calls), 2)

    def test_retry_uses_config_copy_without_raising_cap(self):
        original = copy.deepcopy(self.cfg)
        self.phase()(self.cfg, self.st, Mock(), self.rt)
        self.assertEqual(self.cfg, original)
        self.assertEqual(self.calls[1]['night']['input_chars_per_file'], 24000)
        self.assertEqual(self.calls[1]['night']['recovery_optional_chars'], 8000)
        self.assertEqual(self.calls[1]['night']['context_max_chars'], 220000)


if __name__ == '__main__':
    unittest.main()
