"""Offline policy and append-only plan tests."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from autonomy import intake, request_research as rr, task_profiles as tp


class ProfileTests(unittest.TestCase):
    def policy(self, **kw):
        return rr.validate_policy(dict(topics=['one'], **kw), ['seed'])

    def test_legacy_exact(self):
        self.assertEqual(self.policy(), {'topics': ['one'], 'max_queries': 6,
            'pages_per_query': 2, 'max_plan_revisions': 1, 'max_followup_rounds': 1,
            'answer_attempts': 2, 'min_sources': 3, 'min_domains': 2})

    def test_legacy_hash_stable(self):
        p = self.policy()
        self.assertEqual(intake.digest(p), intake.digest(copy.deepcopy(p)))
        self.assertNotIn('profile', p)
        self.assertNotIn('sources_time_limit_minutes', p)

    def test_invalid_names(self):
        for name in ('unknown', '', None, True, []):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.policy(profile=name)

    def test_defaults(self):
        for name, queries, revisions, followups, answers, seconds, minutes in (
            ('focused', 8, 2, 2, 2, 900, 30), ('comparison', 16, 2, 3, 3, 1500, 60),
            ('literature', 30, 3, 4, 4, 2700, 120)):
            p = self.policy(profile=name)
            self.assertEqual((p['max_queries'], p['pages_per_query'], p['max_plan_revisions'],
                              p['max_followup_rounds'], p['answer_attempts']),
                             (queries, 2, revisions, followups, answers))
            self.assertEqual(tp.caps(p), {'max_queries': queries, 'max_pages': queries * 2,
                             'max_claims': 120, 'sources_seconds': seconds,
                             'coordinator_minutes': minutes})

    def test_legacy_caps(self):
        self.assertEqual(tp.caps(self.policy()), {'max_queries': 6, 'max_pages': 12,
            'max_claims': 30, 'sources_seconds': 600, 'coordinator_minutes': 50})

    def test_explicit_express(self):
        p = self.policy(profile='express')
        self.assertEqual(p['max_followup_rounds'], 1)
        self.assertEqual(tp.caps(p)['max_claims'], 120)

    def test_smaller_query_budget(self):
        self.assertEqual(self.policy(profile='literature', max_queries=2)['max_queries'], 2)

    def test_query_ceilings(self):
        for name, high in [('focused', 8), ('comparison', 16), ('literature', 30)]:
            self.assertEqual(self.policy(profile=name, max_queries=high)['max_queries'], high)
            with self.assertRaises(ValueError):
                self.policy(profile=name, max_queries=high + 1)

    def test_count_limits(self):
        for key, high in [('pages_per_query', 3), ('max_plan_revisions', 3),
                          ('max_followup_rounds', 4), ('answer_attempts', 4)]:
            self.policy(profile='focused', **{key: high})
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.policy(profile='focused', **{key: high + 1})

    def test_bool_and_nonfinite(self):
        for key in ('max_queries', 'pages_per_query', 'max_plan_revisions',
                    'max_followup_rounds', 'answer_attempts', 'sources_time_limit_minutes',
                    'coordinator_time_limit_minutes'):
            for bad in (True, float('inf'), float('nan'), 1.0):
                with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                    self.policy(profile='literature', **{key: bad})

    def test_time_caps(self):
        for key, ceiling in [('sources_time_limit_minutes', 15), ('coordinator_time_limit_minutes', 30)]:
            self.policy(profile='focused', **{key: 1})
            for bad in (0, -1, ceiling + 1):
                with self.assertRaises(ValueError):
                    self.policy(profile='focused', **{key: bad})
            with self.assertRaises(ValueError):
                self.policy(**{key: 1})

    def test_no_money_or_quota_fields(self):
        for p in tp.PROFILES.values():
            self.assertFalse(any('budget' in k or 'quota' in k or 'usd' in k for k in p))

    def test_review_query_cap(self):
        data = {'verdict': 'SEARCH', 'reason': 'gap', 'research_queries': [f'q{i}' for i in range(8)]}
        with self.assertRaises(ValueError):
            rr.review_output(data, True)
        rr.review_output(data, True, self.policy(profile='focused'))

    def test_four_followups_and_rejection(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(intake, 'root', return_value=Path(directory)):
            card = {'sha256': 'synthetic', 'spec': {'id': 'test', 'research_queries': ['seed'],
                    'research_policy': self.policy(profile='literature')}}
            for i in range(4):
                rr.propose(card, {'queries': [f'query {i}'], 'reason': 'gap'}, 'mock', 'followup')
            self.assertEqual(rr.read_plan(card)['followup_rounds'], 4)
            with self.assertRaises(ValueError):
                rr.propose(card, {'queries': ['excess'], 'reason': 'gap'}, 'mock', 'followup')
            self.assertEqual(len(rr.plan_files(card)), 4)


if __name__ == '__main__':
    unittest.main()
