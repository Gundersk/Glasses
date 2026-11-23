"""Offline v7 packet reconstruction; no intake runtime, network or model calls."""
import copy
import hashlib
import json
import shutil
import tempfile
import unittest
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import Mock, patch

from autonomy import intake, paths, runner

ID = 'MT-2026-11-15-literature-review-v7'
ROOT = Path(paths.PROJECT_ROOT)
REQUEST = ROOT / 'autonomy/workspace/requests' / ID


class StopCall(Exception):
    pass


class ContextRecovery(unittest.TestCase):
    def setUp(self):
        if not (REQUEST / 'run/STATE.json').exists():
            self.skipTest('local v7 artifacts not available')
        self.card = intake.load(ID, require_current=False)
        self.cfg = runner.load_config()
        self.cfg['night']['input_chars_per_file'] = 24000
        self.state = json.loads((REQUEST / 'run/STATE.json').read_text(encoding='utf-8'))
        self.task = next(t for t in self.state['tasks'] if t['id'] == 'answer-mentor')
        self.temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        files = set(self.task['inputs']) | {'docs/agent-context.md', 'docs/scope.md', 'docs/local-goals.md'}
        files.update(p.relative_to(ROOT).as_posix() for p in (REQUEST / 'run').glob('research-plan-*.json'))
        for name in files:
            src = ROOT / name
            if src.is_file():
                dst = self.root / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
        self.stack = patch.object(paths, 'PROJECT_ROOT', self.root)
        self.stack.start()
        self.addCleanup(self.stack.stop)
        self.active = patch.object(runner, '_ACTIVE_REQUEST', self.card)
        self.active.start()
        self.addCleanup(self.active.stop)

    def body(self, task=None):
        return runner._request_author_inputs(task or self.task, self.cfg, 0)

    def test_sources_only_in_bundle_including_followup(self):
        body = self.body()
        for i in range(5):
            name = f'sources-{i}.md'
            self.assertNotIn('--- ' + intake.rel(intake.root(ID) / name), body)
            self.assertIn(intake.rel(intake.root(ID) / (name + '.json')), body)

    def test_unknown_source_paths_fail_closed(self):
        for name in ('sources-999.md', 'sources-0.md.json', 'sources-0.json'):
            task = copy.deepcopy(self.task)
            task['inputs'].append('other/' + name)
            with self.assertRaises(ValueError):
                self.body(task)

    def test_duplicate_inputs_single_copy(self):
        task = copy.deepcopy(self.task)
        task['inputs'] += [task['inputs'][0], 'docs/scope.md', task['inputs'][-1]]
        body = self.body(task)
        self.assertEqual(body.count('--- ' + task['inputs'][0] + ' ---'), 1)
        self.assertEqual(body.count('--- docs/scope.md ---'), 1)
        self.assertNotIn('--- docs/agent-context.md ---', body)

    def test_full_url_and_provenance_for_each_page(self):
        from autonomy import author_evidence
        packet = json.loads(author_evidence.author_bundle(self.card, self.task['inputs']))
        for page in packet['sources']:
            source = json.loads((self.root / page['evidence_file']).read_text(encoding='utf-8'))
            original = next(p for p in source['sources'] if p['url'] == page['url'])
            self.assertEqual(page['url'], original['url'])
            self.assertEqual(page['source_sha256'], hashlib.sha256((self.root / page['evidence_file']).read_bytes()).hexdigest())
            for key, value in page['retrieval'].items():
                self.assertEqual(value, original['retrieval'][key][:500])

    def test_required_inputs_complete(self):
        body = self.body()
        for name in (intake.rel(intake.root(ID) / 'request.json'),
                     intake.rel(intake.root(ID) / 'context.md'), 'docs/scope.md'):
            self.assertIn((self.root / name).read_bytes().decode('utf-8'), body)

    def test_v7_complete_payload_fit_and_feedback(self):
        st = copy.deepcopy(self.state)
        st['phase'] = 'EXECUTE'
        st['task']['validation_feedback'] = {'tail': 'FULL_DIAGNOSTIC_TAIL'}
        rt = Mock()
        rt.call.side_effect = StopCall
        workspace = self.root / 'sandbox-run'
        with patch.object(paths, 'WORKSPACE', workspace), \
             patch.object(runner, '_require_approval', return_value=True), \
             patch.object(runner, '_current_task', return_value=self.task), \
             patch.object(runner, '_verified_result', return_value={'pass': True}), \
             patch.object(runner.request_limits, 'remaining', return_value=100), \
             patch.object(runner.request_limits, 'account', return_value=nullcontext()), \
             patch.object(runner.state_mod, 'save'), patch.object(runner.events, 'emit'):
            try:
                runner.phase_execute(self.cfg, st, Mock(), rt)
            except StopCall:
                pass
            else:
                self.fail(f"model mock not reached: {st.get('context_failure')} {st.get('needs_human')}")
        messages = rt.call.call_args.args[2]
        text = messages[1]['content']
        self.assertIn('FULL_DIAGNOSTIC_TAIL', text)
        self.assertIn('СТРУКТУРИРОВАННЫЙ HANDOFF', text)
        agent = (self.root / 'docs/agent-context.md').read_bytes().decode('utf-8')
        self.assertEqual(text.count(agent), 1)
        manifest = json.loads((self.root / st['last_context_manifest']).read_text(encoding='utf-8'))
        self.assertEqual(manifest['characters'], sum(len(m['content']) for m in messages))
        self.assertLessEqual(manifest['characters'], 220000)
        self.assertEqual(st['context_pack_repairs'], 1)
        journal = json.loads((self.root / st['context_pack_repair_journal']).read_text(encoding='utf-8'))
        self.assertEqual(journal['author_attempts_before'], 0)
        self.assertEqual(st['request_answer_attempts'], 1)  # Only the one mock call.
        self.assertTrue(all(r['omitted_characters'] == 0 for r in manifest['files']
                            if r.get('required') and r.get('selection_mode') != 'per_page_excerpts'
                            and not r.get('omitted_history')))
        print('V7_REPLAY', json.dumps({'characters': manifest['characters'],
              'system': len(messages[0]['content']), 'user': len(text)}, ensure_ascii=False))

    def test_repair_is_bounded_and_does_not_reset_counters(self):
        from autonomy import packing_recovery, context_packets
        st = copy.deepcopy(self.state)
        st.update(request_answer_attempts=1, budget_used_usd=.2)
        before = copy.deepcopy(st)
        with patch.object(paths, 'WORKSPACE', self.root / 'repair'):
            fixed = packing_recovery.prepare(self.cfg, st, context_packets.Capture())
            self.assertEqual(fixed['night']['context_max_chars'], self.cfg['night']['context_max_chars'])
            self.assertEqual(fixed['night']['recovery_optional_chars'], 8000)
            self.assertIsNone(packing_recovery.prepare(self.cfg, st, context_packets.Capture()))
        for key, value in before.items():
            self.assertEqual(st[key], value, key)

    def test_journal_error_is_fail_closed(self):
        from autonomy import packing_recovery, context_packets
        with patch.object(paths, 'WORKSPACE', self.root / 'repair'), \
             patch.object(Path, 'open', side_effect=OSError('fixture')):
            with self.assertRaises(context_packets.ContextError):
                packing_recovery.prepare(self.cfg, self.state, context_packets.Capture())


if __name__ == '__main__':
    unittest.main()
