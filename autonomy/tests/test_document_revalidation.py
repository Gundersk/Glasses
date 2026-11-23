import copy
import unittest
from unittest.mock import patch
from autonomy.document_revalidation import _seed


class DocumentRevalidationTests(unittest.TestCase):
    def test_critic_selection_only_narrows_and_reserves_verifier_chain(self):
        from autonomy import runner, intake
        card = {'spec': {'id': 'MT-2026-11-16-routing', 'budget_usd': .5}}
        token = runner._REQUEST_ROLE_SELECTION.set({'critic': ['chatgpt_critic']})
        try:
            with patch.object(runner, '_ACTIVE_REQUEST', card), patch.object(intake, 'rel', return_value='synthetic'):
                cfg = runner.load_config()
            self.assertEqual(cfg['roles']['critic'], ['chatgpt_critic'])
            self.assertIn('kimi_pro', cfg['roles']['verifier'])
            self.assertEqual(cfg['night']['max_calls_per_provider']['kimi_pro'], 8)
        finally:
            runner._REQUEST_ROLE_SELECTION.reset(token)

    def test_unknown_provider_cannot_be_added_by_selection(self):
        from autonomy import runner, intake
        token = runner._REQUEST_ROLE_SELECTION.set({'critic': ['unconfigured_provider']})
        try:
            card = {'spec': {'id': 'MT-2026-11-16-routing', 'budget_usd': .5}}
            with patch.object(runner, '_ACTIVE_REQUEST', card), patch.object(intake, 'rel', return_value='synthetic'):
                with self.assertRaises(ValueError): runner.load_config()
        finally:
            runner._REQUEST_ROLE_SELECTION.reset(token)

    def fixture(self):
        return {'phase': 'DONE', 'task': None, 'violations': [], 'request_answer_attempts': 4,
                'request_sources_attempted': 13, 'budget_used_usd': .049, 'request_coordinator_seconds': 845,
                'subscription_run_id': 'same', 'attempts_by_provider': {'kimi_pro': 6, 'deepseek1017': 4},
                'tasks': [{'id': 'collect-sources', 'status': 'done'},
                          {'id': 'answer-mentor', 'status': 'failed', 'execution': 'document_only',
                           'verify_file': 'old', 'verify_fingerprint': 'old'}]}

    def test_counters_are_preserved_not_reset(self):
        original = self.fixture(); frozen = copy.deepcopy(original)
        result = _seed(original)
        for k in ('request_answer_attempts', 'request_sources_attempted', 'budget_used_usd',
                  'request_coordinator_seconds', 'subscription_run_id', 'attempts_by_provider'):
            self.assertEqual(original[k], result[k])
        self.assertEqual(result['task']['iter'], 4)
        self.assertEqual(result['resume_after_approval'], 'VERIFY')
        self.assertEqual(original, frozen)

    def test_wrong_phase_inflight_task_or_violation_rejected(self):
        for key, value in (('phase', 'EXECUTE'), ('task', {'id': 'answer-mentor'}),
                           ('violations', [{'path': 'other'}]), ('request_answer_attempts', 3)):
            state = self.fixture(); state[key] = value
            with self.assertRaises(ValueError): _seed(state)

    def test_non_document_or_unaccepted_collection_rejected(self):
        state = self.fixture(); state['tasks'][0]['status'] = 'pending'
        with self.assertRaises(ValueError): _seed(state)
        state = self.fixture(); state['tasks'][1]['execution'] = 'approved_commands'
        with self.assertRaises(ValueError): _seed(state)


if __name__ == '__main__':
    unittest.main()
