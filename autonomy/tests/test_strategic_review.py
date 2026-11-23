import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from autonomy import intake, paths, strategic_review as sr


CONTRACT = {'decision_question': 'What next?', 'alternatives': ['A', 'B'], 'revisit_when': 'New data'}
CLAIMS = [{'id': 'c1', 'status': 'supported'}, {'id': 'c2', 'status': 'unverified'}]


def result():
    return {'roadmap_change': False, 'strategic_assessment': {
        'recommendation': 'continue', 'rationale': 'Evidence supports A',
        'alternatives': [{'option': 'A', 'assessment': 'Promising', 'claim_ids': ['c1']},
                         {'option': 'B', 'assessment': 'Uncertain', 'claim_ids': []}],
        'candidate_contributions': [],
        'next_experiment': {'question': 'Does it work?', 'protocol': 'Test',
                            'success_condition': 'Pass', 'stop_condition': 'Fail'},
        'revisit_when': 'After test'}}


class StrategicReviewTests(unittest.TestCase):
    def setUp(self):
        self.spec = {'strategic_review': copy.deepcopy(CONTRACT)}
        self.decision = result()

    def check(self):
        return sr.validate_result(self.spec, CLAIMS, self.decision)

    def test_contract_valid(self):
        self.assertEqual(sr.validate_contract(CONTRACT), CONTRACT)

    def test_contract_invalid_types(self):
        for value in (None, True, [], {}, {'decision_question': 'x'}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                sr.validate_contract(value)

    def test_contract_limits_and_duplicates(self):
        for alternatives in (['A'], ['A', ' A '], ['A'] * 5, ['A', True], ['A', ' '], ['A', 'x' * 501]):
            with self.subTest(alternatives=alternatives), self.assertRaises(ValueError):
                sr.validate_contract(dict(CONTRACT, alternatives=alternatives))
        for field, value in [('decision_question', 'x' * 1501), ('revisit_when', 'x' * 1001)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                sr.validate_contract(dict(CONTRACT, **{field: value}))

    def test_supported_recommendation(self):
        self.assertIsNone(self.check())

    def test_missing_assessment(self):
        del self.decision['strategic_assessment']
        with self.assertRaises(ValueError): self.check()

    def test_empty_assessment(self):
        self.decision['strategic_assessment'] = {}
        with self.assertRaises(ValueError): self.check()

    def test_dangling_reference(self):
        self.decision['strategic_assessment']['alternatives'][0]['claim_ids'] = ['missing']
        with self.assertRaises(ValueError): self.check()

    def test_unverified_reference(self):
        self.decision['strategic_assessment']['alternatives'][0]['claim_ids'] = ['c2']
        with self.assertRaises(ValueError): self.check()

    def test_insufficient_without_evidence(self):
        a = self.decision['strategic_assessment']
        a['recommendation'], a['rationale'] = 'insufficient_evidence', 'No evidence available'
        a['alternatives'][0]['claim_ids'] = []
        self.check()
        a['rationale'] = 'Проверка первоисточника пока не позволяет сделать выбор.'
        self.check()  # No required magic phrase; semantic adequacy belongs to REVIEW.
        a['rationale'] = ' '
        with self.assertRaises(ValueError): self.check()

    def test_other_recommendations_need_reference(self):
        self.decision['strategic_assessment']['alternatives'][0]['claim_ids'] = []
        with self.assertRaises(ValueError): self.check()

    def test_mismatched_and_duplicate_alternatives(self):
        for option in ('C', 'A', ' B '):
            self.decision['strategic_assessment']['alternatives'][1]['option'] = option
            with self.subTest(option=option), self.assertRaises(ValueError): self.check()

    def test_propose_change_flag(self):
        self.decision['strategic_assessment']['recommendation'] = 'propose_change'
        with self.assertRaises(ValueError): self.check()
        self.decision['roadmap_change'] = True
        self.check()

    def test_bad_text_and_lists(self):
        for value in (' ', True, [], 'x' * 2001):
            self.decision['strategic_assessment']['next_experiment']['protocol'] = value
            with self.subTest(value=type(value)), self.assertRaises(ValueError): self.check()

    def test_legacy_noop(self):
        self.assertIsNone(sr.validate_result({}, [], {}))

    def test_intake_validate_legacy_and_kind(self):
        spec = {'id': 'MT-2026-11-15-test', 'instruction': 'test', 'kind': 'research',
                'closes': 'roadmap:этап2-шаг1', 'requirements': ['test'], 'research_queries': ['test']}
        with patch.object(intake, 'scope_step', return_value='scope'):
            legacy = intake.validate(spec)
            self.assertNotIn('strategic_review', legacy)
            self.assertEqual(intake.digest(legacy), intake.digest(intake.validate(spec)))
            self.assertEqual(intake.validate(dict(spec, strategic_review=CONTRACT))['strategic_review'], CONTRACT)
            with self.assertRaises(ValueError):
                intake.validate(dict(spec, kind='question', strategic_review=CONTRACT))
            with self.assertRaises(ValueError):
                intake.validate(dict(spec, strategic_review=None))

    def test_intake_partial_missing_assessment_blocked(self):
        card = {'spec': {'id': 'MT-2026-11-15-test', 'kind': 'research',
                         'strategic_review': CONTRACT}}
        decision = {'completion_status': 'partial', 'roadmap_change': False,
                    'report_change': False, 'reason': 'incomplete', 'owner_actions': []}
        # Keep synthetic files inside the project to exercise actual path checks.
        with tempfile.TemporaryDirectory(dir=paths.PROJECT_ROOT) as directory:
            folder = Path(directory)
            (folder / 'response.md').write_text('ЧАСТИЧНЫЙ РЕЗУЛЬТАТ ' + 'x' * 300, encoding='utf-8')
            (folder / 'claims.json').write_text('[]', encoding='utf-8')
            (folder / 'decision.json').write_text(json.dumps(decision), encoding='utf-8')
            with patch.object(intake, 'load', return_value=card), patch.object(intake, 'output_dir', return_value=folder), \
                 patch.object(intake, 'validate_claims', return_value={'supported_claims': 0}), \
                 patch('autonomy.request_research.policy', return_value={'profile': 'test'}), \
                 patch('autonomy.request_research.check_coverage', return_value={}):
                with self.assertRaisesRegex(ValueError, 'strategic_assessment'):
                    intake.check_response(card['spec']['id'])


if __name__ == '__main__':
    unittest.main()
