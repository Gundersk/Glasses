import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

from autonomy import collection_recovery as recovery, evidence, intake, paths, runner


class CollectionRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.base = self.root / 'request'
        self.run = self.base / 'run'
        self.run.mkdir(parents=True)
        self.id = 'MT-2026-11-16-test'
        self.card = {'sha256': 'card', 'scope_quote': 'scope', 'spec': {'id': self.id, 'closes': 'x'}}
        for target, value in ((paths, 'PROJECT_ROOT'), (intake, 'root')):
            replacement = self.root if target is paths else lambda _: self.base
            p = patch.object(target, value, replacement)
            p.start(); self.addCleanup(p.stop)
        for name, value in [('load', lambda *a, **k: self.card), ('scope_step', lambda _: 'scope'),
                            ('context_hashes', lambda _: {'context': 'hash'}),
                            ('output_dir', lambda _: self.root / 'output')]:
            p = patch.object(intake, name, value); p.start(); self.addCleanup(p.stop)
        for name, value in [('read_plan', lambda _: {'queries': ['q0', 'q1'], 'sha256': 'plan'}),
                            ('plan_files', lambda _: []), ('pending_update', lambda _: self.base / 'none')]:
            p = patch.object(recovery.request_research, name, value); p.start(); self.addCleanup(p.stop)
        p = patch('autonomy.source_outcomes.inspect_document', return_value={'read_pages': 1})
        p.start(); self.addCleanup(p.stop)
        self.names = [intake.rel(self.base / n) for n in ('sources-0.md', 'sources-0.md.json')]
        notes = self.names + [intake.rel(self.base / n) for n in ('sources-1.md', 'sources-1.md.json')]
        self.collect = {'id': 'collect-sources', 'status': 'failed', 'commands': ['cmd0', 'cmd1'],
                        'inputs': [], 'execution': 'approved_commands',
                        'acceptance': [{'file_exists': n} for n in notes] + [{'research_collection': self.id}]}
        self.state = {'phase': 'DONE', 'task': None, 'needs_human': 'ответ не создаётся: сбор источников не принят',
                      'tasks': [self.collect, {'id': 'answer-mentor', 'status': 'pending'}],
                      'request_sources_attempted': 2, 'request_coordinator_seconds': 90,
                      'budget_used_usd': .1, 'subscription_run_id': 'same'}
        self.write_json(self.run / 'STATE.json', self.state)
        (self.run / 'night_plan.yaml').write_text(yaml.safe_dump(self.state['tasks']), encoding='utf8')
        self.write_json(self.run / 'night_plan.approval.json', {'version': runner.APPROVAL_VERSION,
                        'mock': False, 'raw_ok': True, 'verdict': 'approve',
                        'sha256': runner._plan_sha256(self.state['tasks'])})
        for name in ('goals.yaml', 'snapshot_before.json'):
            (self.run / name).write_text('{}', encoding='utf8')
        before = [evidence.fingerprint(n) for n in sorted(notes)]
        (self.base / 'sources-0.md').write_text('source', encoding='utf8')
        self.write_json(self.base / 'sources-0.md.json', {'query': 'q0', 'sources': [{}]})
        (self.base / 'sources-0.md.retrieval.jsonl').write_text('', encoding='utf8')
        self.write_json(self.base / 'sources-1.md.retrieval.jsonl', {'provider': 'tinyfish', 'operation': 'read',
                        'outcome': 'incomplete', 'error_codes': ['page_not_found']})
        folder = self.run / 'evidence' / 'one'; folder.mkdir(parents=True)
        items = []
        for i in range(2):
            item = {'command_sha256': evidence.command_sha256(f'cmd{i}'), 'returncode': i, 'status': 'completed'}
            for key in ('stdout', 'stderr'):
                fp = folder / f'command-{i:03d}.{key}.txt'
                fp.write_text(recovery.FAILURE if (i, key) == (1, 'stderr') else '', encoding='utf8')
                item[key] = evidence.fingerprint(intake.rel(fp))
            items.append(item)
        self.receipt = folder / 'receipt.json'
        self.write_json(self.receipt, {'version': 2, 'task_id': 'collect-sources', 'mock': False,
                       'execution': 'approved_commands', 'plan_sha256': runner._plan_sha256([self.collect]),
                       'commands': items, 'outputs_before': before,
                       'outputs_after': [evidence.fingerprint(n) for n in sorted(notes)]})

    @staticmethod
    def write_json(fp, obj):
        fp.write_text(json.dumps(obj), encoding='utf8')

    def prepare(self):
        return recovery.prepare(self.id)

    def test_success_and_original_unchanged(self):
        before = recovery._manifest(self.run)
        folder = self.prepare()
        self.assertEqual(before, recovery._manifest(self.run))
        state = json.loads((folder / 'STATE.json').read_text(encoding='utf8'))
        task = state['tasks'][0]
        self.assertEqual(task['commands'], ['cmd1'])
        self.assertTrue(set(self.names).issubset(task['inputs']))
        self.assertFalse(set(self.names) & set(evidence.outputs(task)))
        self.assertIn({'research_collection': self.id}, task['acceptance'])
        self.assertEqual(state['request_coordinator_seconds'], 90)
        self.assertEqual(state['subscription_run_id'], 'same')
        self.assertIsNone(state['task'])
        self.assertIs(state['collection_recovery'], True)
        self.assertIn('not scientifically accepted', recovery.inspect(self.id, folder)['recover_collector_hint'])

    def test_repeat_prepare_refused(self):
        self.prepare()
        with self.assertRaises(ValueError): self.prepare()

    def test_runtime_binds_only_own_cache_and_restores_environment(self):
        from autonomy import research
        folder = self.prepare()
        with patch.dict(os.environ, {'GLASSES_ACTIVE_REQUEST_CACHE': 'old-value'}), patch.object(paths, 'ensure_dirs'):
            with recovery.runtime(self.id, folder):
                self.assertEqual(research._request_cache_dir(self.base / 'sources-1.md'), folder / 'cache/web')
            self.assertEqual(os.environ['GLASSES_ACTIVE_REQUEST_CACHE'], 'old-value')

    @unittest.skipUnless(os.name == 'nt', 'Windows receipt path format')
    def test_windows_receipt_paths_are_accepted_without_rewriting_origin(self):
        rec = json.loads(self.receipt.read_text(encoding='utf8'))
        for command in rec['commands']:
            for key in ('stdout', 'stderr'):
                recorded = command[key]['path'].replace('/', '\\')
                command[key] = evidence.fingerprint(recorded)
        self.write_json(self.receipt, rec)
        before = recovery._manifest(self.run)
        recovery.inspect(self.id, self.prepare())
        self.assertEqual(recovery._manifest(self.run), before)

    def test_child_cache_write_does_not_modify_original_run(self):
        folder = self.prepare()
        original = recovery._manifest(self.run)
        script = ('from pathlib import Path; from autonomy.research import _request_cache_dir; '
                  'import sys; p=_request_cache_dir(Path(sys.argv[1])); '
                  'p.mkdir(parents=True); (p/"fixture.json").write_text("cache")')
        with patch.dict(os.environ, {'GLASSES_ACTIVE_REQUEST_CACHE': str(folder / 'cache/web')}):
            subprocess.run([sys.executable, '-c', script, str(self.base / 'sources-1.md')], check=True,
                           capture_output=True, timeout=10)
        self.assertEqual(recovery._manifest(self.run), original)

    def test_cache_override_rejects_original_and_outside_cache(self):
        from autonomy import research
        for candidate in (self.run / 'cache/web', self.root / 'outside'):
            with patch.dict(os.environ, {'GLASSES_ACTIVE_REQUEST_CACHE': str(candidate)}):
                with self.assertRaises(ValueError):
                    research._request_cache_dir(self.base / 'sources-1.md')

    def test_changed_source_rejected_before_prepare(self):
        (self.base / 'sources-0.md').write_text('changed', encoding='utf8')
        with self.assertRaises(ValueError): self.prepare()

    def test_changed_source_rejected_after_prepare(self):
        folder = self.prepare()
        (self.base / 'sources-0.md').write_text('changed', encoding='utf8')
        with self.assertRaises(ValueError): recovery.inspect(self.id, folder)

    def test_changed_state_rejected(self):
        folder = self.prepare()
        fp = folder / 'STATE.json'; state = json.loads(fp.read_text(encoding='utf8'))
        state['request_coordinator_seconds'] = 0; self.write_json(fp, state)
        with self.assertRaises(ValueError): recovery.inspect(self.id, folder)

    def test_changed_original_counter_rejected(self):
        folder = self.prepare()
        self.state['request_sources_attempted'] = 0
        self.write_json(self.run / 'STATE.json', self.state)
        with self.assertRaises(ValueError): recovery.inspect(self.id, folder)

    def test_changed_log_rejected(self):
        (self.receipt.parent / 'command-000.stdout.txt').write_text('changed', encoding='utf8')
        with self.assertRaises(ValueError): self.prepare()

    def test_invalid_schema_rejected(self):
        rec = json.loads(self.receipt.read_text(encoding='utf8')); rec['outputs_after'] = []
        self.write_json(self.receipt, rec)
        with self.assertRaises(ValueError): self.prepare()

    def test_approval_rejected(self):
        folder = self.prepare(); (folder / 'night_plan.approval.json').write_text('{}', encoding='utf8')
        with self.assertRaises(ValueError): recovery.inspect(self.id, folder)

    def test_duplicate_receipt_rejected(self):
        folder = self.run / 'evidence' / 'two'; folder.mkdir()
        (folder / 'receipt.json').write_bytes(self.receipt.read_bytes())
        with self.assertRaises(ValueError): self.prepare()

    def test_cli_prepare_never_ticks(self):
        with patch.object(runner, 'tick', side_effect=AssertionError('tick called')):
            self.assertEqual(intake.main(['recover-collection', self.id, '--prepare']), 0)

    def test_cli_existing_uses_runtime(self):
        self.prepare()
        with patch.object(runner, 'tick', return_value=17) as tick:
            self.assertEqual(intake.main(['recover-collection', self.id]), 17)
            tick.assert_called_once_with()

    def test_absolute_receipt_in_journal_rejected(self):
        folder = self.prepare()
        fp = folder / 'recovery.json'; journal = json.loads(fp.read_text(encoding='utf8'))
        journal['original_receipt'] = str(self.receipt)
        self.write_json(fp, journal)
        with self.assertRaises(ValueError): recovery.inspect(self.id, folder)

    def test_recovery_parent_symlink_rejected(self):
        outside = self.root / 'elsewhere'; outside.mkdir()
        try:
            (self.base / 'recovery-collection').symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest('symlink unavailable')
        with self.assertRaises(ValueError): self.prepare()
        self.assertFalse((outside / 'attempt-001').exists())


class ResearchStorageTests(unittest.TestCase):
    def test_followup_writes_only_isolated_chain(self):
        from autonomy import request_research as rr
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory).resolve()
            card = {'sha256': 'card', 'spec': {'id': 'MT-2026-11-16-storage', 'research_queries': ['seed'],
                    'research_policy': rr.validate_policy({'profile': 'literature', 'topics': ['topic']}, ['seed'])}}
            with patch.object(intake, 'root', return_value=base), patch.object(paths, 'PROJECT_ROOT', base):
                rr.propose(card, {'queries': ['revised seed'], 'reason': 'scope'}, 'fixture', 'plan')
                original = recovery._manifest(base / 'run')
                folder = base / 'recovery-collection/attempt-001'
                folder.mkdir(parents=True)
                for p in rr.plan_files(card):
                    (folder / p.name).write_bytes(p.read_bytes())
                token = rr._STORAGE.set((card['spec']['id'], folder))
                try:
                    rr.propose(card, {'queries': ['followup'], 'reason': 'gap'}, 'fixture', 'followup')
                    rr.begin_update(card)
                    self.assertTrue((folder / 'research-update.pending.json').exists())
                    self.assertEqual(rr.read_plan(card)['followup_rounds'], 1)
                    self.assertEqual(rr.plan_files(card)[0].name, 'research-plan-01.json')
                finally:
                    rr._STORAGE.reset(token)
                self.assertEqual(recovery._manifest(base / 'run'), original)


if __name__ == '__main__':
    unittest.main()
