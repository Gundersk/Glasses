"""Strategic gates, offline; schema tests do not establish model judgement quality."""
import copy
import unittest
from unittest.mock import patch
from autonomy import critic
from autonomy.tests.test_critic_search import FakeRouter, Log


def answer(status='decision_useful'):
    return {'verdict': 'approve', 'strategic_value': {
        'status': status, 'decision_link': 'Choose ready system or measured evaluation.',
        'alternative_check': 'Compare verified capabilities, not assume novelty.',
        'test_or_decision': 'Choose minimal falsifiable experiment or evidence gap.',
        'revisit_condition': 'Verified duplicate or negative experiment.'}}


class CriticStrategyTests(unittest.TestCase):
    def test_legacy_approve_unchanged(self):
        self.assertEqual(critic.normalize({'verdict': 'approve'})['verdict'], 'approve')

    def test_missing_strategy_rejected(self):
        self.assertIsNone(critic.normalize({'verdict': 'approve'}, require_strategy=True))

    def test_filled_useful_plan_passes(self):
        self.assertEqual(critic.normalize(answer(), require_strategy=True)['verdict'], 'approve')

    def test_unclear_and_misaligned_need_revision_with_feedback(self):
        for status in ('unclear', 'misaligned'):
            out = critic.normalize(answer(status), require_strategy=True)
            self.assertEqual(out['verdict'], 'revise')
            self.assertEqual(out['objections'][-1]['severity'], 'high')

    def test_empty_wrong_type_and_unbounded_fields_fail(self):
        for value in (' ', [], 1, 'x' * 2001):
            data = copy.deepcopy(answer())
            data['strategic_value']['test_or_decision'] = value
            self.assertIsNone(critic.normalize(data, require_strategy=True))

    def test_unknown_status_fails(self):
        self.assertIsNone(critic.normalize(answer('good'), require_strategy=True))

    def test_strategy_does_not_replace_feasibility(self):
        self.assertIsNone(critic.normalize(answer(), require_strategy=True, require_feasibility=True))

    def test_runner_forwards_contract_without_profile(self):
        from autonomy import runner, intake
        contract = {'decision_question': 'Which result?', 'alternatives': ['ready', 'evaluate'],
                    'revisit_when': 'negative test'}
        card = {'spec': {'id': 'MT-2026-11-15-synthetic-strategy', 'budget_usd': .5,
                         'strategic_review': contract}}
        with patch.object(runner, '_ACTIVE_REQUEST', card), patch.object(intake, 'rel', return_value='synthetic'):
            cfg = runner.load_config()
        self.assertEqual(cfg['strategic_review'], contract)
        self.assertIsNone(cfg['research_policy'])

    def test_missing_strategy_retries_then_blocks(self):
        cfg = {'strategic_review': {'decision_question': 'Which result?',
               'alternatives': ['ready', 'evaluate'], 'revisit_when': 'negative test'},
               'role_limits': {}}
        rt = FakeRouter(['{"verdict":"approve"}', '{"verdict":"approve"}'])
        out = critic.review(rt, {}, cfg, Log(), tasks=[], materials='synthetic')
        self.assertEqual(out['verdict'], 'block')


if __name__ == '__main__':
    unittest.main()
