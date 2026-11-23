"""Offline fixtures only: no request runner, models or network."""
import copy
import contextlib
import io
import json
import unittest
from unittest.mock import patch

from autonomy import goals, intake, paths, request_recovery as recovery, runner
from autonomy.tests.test_intake import IntakeTests


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        IntakeTests.setUp(self)
        card = intake.submit(self.spec)
        del card
        self.card = intake.load(self.spec['id'])
        self.base = intake.root(self.spec['id'])
        self.run = self.base / 'run'
        (self.run / 'outbox').mkdir(parents=True)
        (self.run / 'verdicts').mkdir()
        (self.run / 'evidence').mkdir()
        (self.run / 'verdicts/v.json').write_text('{}')
        (self.run / 'evidence/r.json').write_text('{}')
        tasks = intake.build_plan(self.card)
        tasks[0].update(status='done', verify_file=intake.rel(self.run / 'verdicts/v.json'),
                        receipt=intake.rel(self.run / 'evidence/r.json'))
        self.st = {'phase': 'DONE', 'context_failure': 'packet_too_large', 'needs_human': 'blocked',
                   'task': {'id': 'answer-mentor', 'iter': 0}, 'tasks': tasks,
                   'request_answer_attempts': 0, 'budget_used_usd': .25,
                   'request_work_seconds': {'sources': 42}, 'subscription_run_id': 'old',
                   'provider_failures': {'x': 2}, 'disabled': ['x']}
        self.save_state()
        self.write('outbox/facts.json', {'request_id': self.spec['id'],
                   'request_sha256': self.card['sha256'], 'request_outcome': 'blocked'})
        for name in ('outbox/report.md', 'goals.yaml', 'night_plan.yaml', 'snapshot_before.json'):
            (self.run / name).write_text('fixture')
        self.real_verifier = runner._verified_result
        p = patch.object(runner, '_verified_result', return_value={'pass': True})
        self.verified = p.start()
        self.addCleanup(p.stop)

    def write(self, name, obj):
        (self.run / name).write_text(json.dumps(obj), encoding='utf-8')

    def save_state(self):
        self.write('STATE.json', self.st)

    def prepare(self):
        return recovery.prepare_resume(self.spec['id'])

    def test_prepare_preserves_all_counters_and_original(self):
        before = recovery._manifest(self.run)
        dest = self.prepare()
        expected = copy.deepcopy(self.st)
        expected.update(phase='PLAN', request_replan_pending=True, needs_human=None)
        del expected['context_failure']
        self.assertEqual(json.loads((dest / 'STATE.json').read_text(encoding='utf-8')), expected)
        self.assertEqual(before, recovery._manifest(self.run))
        self.assertFalse((dest / 'night_plan.approval.json').exists())
        self.assertTrue(recovery.inspect_resume(self.spec['id'], dest)['critic_required'])

    def test_idempotent(self):
        dest = self.prepare()
        self.assertEqual(dest, self.prepare())
        self.assertEqual(len(list(dest.parent.iterdir())), 1)

    def test_failed_attempt_consumes_only_supported_slot(self):
        (self.base / 'recovery/attempt-001').mkdir(parents=True)
        with self.assertRaisesRegex(recovery.RecoveryError, 'attempt_limit'):
            self.prepare()

    def test_invalid_proof_fails(self):
        self.verified.return_value = None
        with self.assertRaisesRegex(recovery.RecoveryError, 'invalid_dependency_proof'):
            self.prepare()

    def test_nonpass_proof_fails(self):
        self.verified.return_value = {'pass': False}
        with self.assertRaisesRegex(recovery.RecoveryError, 'invalid_dependency_proof'):
            self.prepare()

    def test_real_verifier_rejects_fabricated_receipt(self):
        with patch.object(runner, '_verified_result', self.real_verifier):
            with self.assertRaisesRegex(recovery.RecoveryError, 'invalid_dependency_proof'):
                self.prepare()

    def test_unsupported_failure(self):
        self.st['context_failure'] = 'other'
        self.save_state()
        with self.assertRaisesRegex(recovery.RecoveryError, 'unsupported_source_state'):
            self.prepare()

    def test_attempt_spent(self):
        self.st['request_answer_attempts'] = 1
        self.save_state()
        with self.assertRaisesRegex(recovery.RecoveryError, 'unsupported_author_attempt'):
            self.prepare()

    def test_missing_dependency(self):
        self.st['tasks'][-1]['depends_on'] = []
        self.save_state()
        with self.assertRaisesRegex(recovery.RecoveryError, 'invalid_dependencies'):
            self.prepare()

    def test_changed_card(self):
        (self.base / 'context.md').write_text('changed')
        with self.assertRaises(recovery.RecoveryError):
            self.prepare()

    def test_response_blocks(self):
        folder = intake.output_dir(self.card)
        folder.mkdir(parents=True)
        (folder / 'response.md').write_text('partial')
        with self.assertRaisesRegex(recovery.RecoveryError, 'response_exists'):
            self.prepare()

    def test_changed_counter_blocks_inspect(self):
        dest = self.prepare()
        state = json.loads((dest / 'STATE.json').read_text(encoding='utf-8'))
        state['budget_used_usd'] = 0
        (dest / 'STATE.json').write_text(json.dumps(state), encoding='utf-8')
        with self.assertRaisesRegex(recovery.RecoveryError, 'recovery_state_changed'):
            recovery.inspect_resume(self.spec['id'], dest)

    def test_source_change_blocks_inspect(self):
        dest = self.prepare()
        (self.run / 'outbox/report.md').write_text('changed')
        with self.assertRaisesRegex(recovery.RecoveryError, 'invalid_repair_journal'):
            recovery.inspect_resume(self.spec['id'], dest)

    def test_wrong_path_rejected(self):
        self.prepare()
        with self.assertRaisesRegex(recovery.RecoveryError, 'invalid_recovery_path'):
            recovery.inspect_resume(self.spec['id'], self.run)

    def test_old_approval_rejected(self):
        dest = self.prepare()
        (dest / 'night_plan.approval.json').write_text('{}')
        with self.assertRaisesRegex(recovery.RecoveryError, 'unexpected_approval'):
            recovery.inspect_resume(self.spec['id'], dest)

    def test_no_runner_invoked(self):
        with patch.object(runner, 'tick', side_effect=AssertionError('forbidden')):
            self.prepare()

    def change_local_goals(self, text='repair goal'):
        (self.root / 'docs/local-goals.md').write_text(text, encoding='utf-8')

    def test_overlay_scoped_runtime_preserves_state_and_globals(self):
        self.change_local_goals()
        with self.assertRaises(ValueError):
            intake.load(self.spec['id'])
        before = recovery._manifest(self.run)
        card_bytes = (self.base / 'request.json').read_bytes()
        dest = self.prepare()
        journal = json.loads((dest / 'repair.json').read_text(encoding='utf-8'))
        self.assertEqual(journal['current_context_sha256'], intake.context_hashes(self.card['spec']))
        original = (paths.WORKSPACE, paths.STATE_FILE, runner.PLAN_FILE, runner.SNAP_FILE,
                    runner.APPROVAL_FILE, runner._ACTIVE_REQUEST, goals.GOALS_FILE,
                    getattr(runner, '_RECOVERY_SOURCE_WORKSPACE', None))
        saved = (dest / 'STATE.json').read_bytes(), (dest / 'goals.yaml').read_bytes()
        with patch.object(goals, 'save', side_effect=AssertionError('no goals init')), \
             patch.object(paths, 'ensure_dirs', side_effect=AssertionError('no dirs init')):
            with self.assertRaisesRegex(RuntimeError, 'synthetic'):
                with intake.runtime(self.spec['id'], recovery=dest) as card:
                    self.assertEqual(card, self.card)
                    self.assertEqual(intake.load(self.spec['id']), self.card)
                    self.assertEqual(paths.WORKSPACE, dest)
                    self.assertEqual(paths.STATE_FILE, dest / 'STATE.json')
                    self.assertEqual(goals.GOALS_FILE, dest / 'goals.yaml')
                    self.assertEqual(runner.PLAN_FILE, dest / 'night_plan.yaml')
                    self.assertEqual(runner._RECOVERY_SOURCE_WORKSPACE, self.run)
                    self.assertEqual((dest / 'STATE.json').read_bytes(), saved[0])
                    self.assertEqual((dest / 'goals.yaml').read_bytes(), saved[1])
                    raise RuntimeError('synthetic')
        self.assertEqual(original, (paths.WORKSPACE, paths.STATE_FILE, runner.PLAN_FILE, runner.SNAP_FILE,
                                    runner.APPROVAL_FILE, runner._ACTIVE_REQUEST, goals.GOALS_FILE,
                                    runner._RECOVERY_SOURCE_WORKSPACE))
        self.assertEqual(before, recovery._manifest(self.run))
        self.assertEqual(card_bytes, (self.base / 'request.json').read_bytes())
        with self.assertRaises(ValueError):
            intake.load(self.spec['id'])

    def test_drift_after_prepare_blocks_inspect_and_runtime(self):
        self.change_local_goals()
        dest = self.prepare()
        self.change_local_goals('changed again')
        with self.assertRaisesRegex(recovery.RecoveryError, 'current_context_changed'):
            recovery.inspect_resume(self.spec['id'], dest)
        with self.assertRaisesRegex(recovery.RecoveryError, 'current_context_changed'):
            with intake.runtime(self.spec['id'], recovery=dest):
                self.fail('must not enter')

    def test_drift_after_runtime_entry_blocks_load(self):
        self.change_local_goals()
        dest = self.prepare()
        with intake.runtime(self.spec['id'], recovery=dest):
            self.change_local_goals('changed while active')
            with self.assertRaises(ValueError):
                intake.load(self.spec['id'])

    def test_scope_quote_change_blocks_prepare(self):
        scope = self.root / 'docs/scope.md'
        scope.write_text(scope.read_text(encoding='utf-8').replace('Сравнить готовые решения', 'Иное содержание'), encoding='utf-8')
        with self.assertRaisesRegex(recovery.RecoveryError, 'scope_changed'):
            self.prepare()

    def test_scope_quote_change_blocks_inspect(self):
        dest = self.prepare()
        scope = self.root / 'docs/scope.md'
        scope.write_text(scope.read_text(encoding='utf-8').replace('Сравнить готовые решения', 'Иное содержание'), encoding='utf-8')
        with self.assertRaisesRegex(recovery.RecoveryError, 'scope_changed'):
            recovery.inspect_resume(self.spec['id'], dest)

    def test_overlay_does_not_authorize_another_id(self):
        self.change_local_goals()
        dest = self.prepare()
        second_spec = dict(self.spec, id='MT-2026-11-13-other')
        intake.submit(second_spec)
        self.change_local_goals('both changed')
        # Restore only the first overlay; second card must remain stale.
        self.change_local_goals()
        # Change second card's registered context without touching the first overlay.
        card_file = intake.root(second_spec['id']) / 'request.json'
        other = json.loads(card_file.read_text(encoding='utf-8'))
        other['context_sha256']['docs/local-goals.md'] = '0' * 64
        other['sha256'] = intake.digest({k: v for k, v in other.items() if k != 'sha256'})
        card_file.write_text(json.dumps(other, ensure_ascii=False), encoding='utf-8')
        (card_file.parent / 'context.md').write_text(intake.render_context(other), encoding='utf-8')
        with intake.runtime(self.spec['id'], recovery=dest):
            with self.assertRaises(ValueError):
                intake.load(second_spec['id'])

    def test_resume_cli_refuses_launch(self):
        dest = self.prepare()
        output = io.StringIO()
        with patch.object(runner, 'tick', side_effect=AssertionError('no launch')), contextlib.redirect_stdout(output):
            self.assertEqual(intake.main(['resume', self.spec['id'], str(dest)]), 1)
        self.assertIn('launch_not_integrated', output.getvalue())

    def test_normal_runtime_still_rejects_repeat(self):
        with self.assertRaisesRegex(ValueError, 'повторный запуск'):
            with intake.runtime(self.spec['id']):
                self.fail('must not run')


if __name__ == '__main__':
    unittest.main()
