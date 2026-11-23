"""Profile envelopes across intake, clocks, author evidence and validation; offline."""
import json
import unittest
from unittest.mock import patch
from autonomy import intake, runner, request_limits, request_research, author_evidence
from autonomy.tests.test_intake import IntakeTests


class ProfileIntegration(unittest.TestCase):
    setUp = IntakeTests.setUp
    submit = IntakeTests.submit

    def profile(self, name='literature'):
        self.spec['research_policy'] = {'profile': name, 'topics': ['methods']}

    def test_twelve_seeds_accepted_for_literature_not_legacy(self):
        self.profile()
        self.spec['research_queries'] = ['query number ' + str(i) for i in range(12)]
        self.assertEqual(len(intake.validate(self.spec)['research_queries']), 12)
        del self.spec['research_policy']['profile']
        with self.assertRaises(ValueError):
            intake.validate(self.spec)

    def test_clock_builder_and_coordinator_use_same_profile(self):
        self.profile()
        card = self.submit()
        self.assertEqual(request_limits.lane_caps(card), {'sources': 2700., 'answer': 900.})
        tasks = intake.build_plan(card)
        self.assertEqual(tasks[0]['time_limit_minutes'], 45)
        self.assertEqual(tasks[0]['time_budget']['allowed_seconds'], 2700)
        with intake.runtime(card['spec']['id']):
            cfg = runner.load_config()
        self.assertEqual(cfg['night']['phase_timeout_minutes'], 120)
        self.assertEqual(cfg['night']['budget_usd_per_night'], .5)
        self.assertEqual(cfg['night']['max_calls_per_provider']['kimi_pro'], 8)
        self.assertEqual(cfg['research_policy']['profile'], 'literature')

    def test_shared_sources_clock_is_not_reset_per_followup(self):
        self.profile()
        card = self.submit()
        st = {'request_work_seconds': {'sources': 1000, 'answer': 20}}
        self.assertEqual(request_limits.remaining(card, st, 'sources'), 1700)
        self.assertEqual(st['request_work_seconds']['sources'], 1000)

    def test_author_accepts_more_than_eighteen_saved_pages(self):
        self.profile()
        card = self.submit()
        queries = ['query number ' + str(i) for i in range(21)]
        names = []
        for i in range(21):
            p = intake.root(self.spec['id']) / f'sources-{i}.md.json'
            p.write_text(json.dumps({'sources': [{'url': f'https://example.org/{i}',
                                                  'content': 'primary source text ' * 30}]}), encoding='utf-8')
            names.append(intake.rel(p))
        with patch.object(request_research, 'read_plan', return_value={'queries': queries}):
            bundle = json.loads(author_evidence.author_bundle(card, names))
        self.assertEqual(len(bundle['sources']), 21)
        self.assertTrue(all(x['source_sha256'] and x['url'] for x in bundle['sources']))

    def test_profile_claims_cap_is_used_end_to_end(self):
        self.profile()
        card = self.submit()
        out = intake.output_dir(card)
        out.mkdir(parents=True)
        claims = [{'id': f'C{i}', 'claim': 'Explicitly unverified.', 'status': 'unverified'} for i in range(31)]
        text = 'ЧАСТИЧНЫЙ РЕЗУЛЬТАТ\n' + ' '.join(c['id'] for c in claims) + '\n' + 'Unverified material. ' * 30
        decision = {'roadmap_change': False, 'report_change': False, 'reason': 'gaps',
                    'owner_actions': [], 'completion_status': 'partial', 'limitations': ['No evidence'],
                    'coverage': [{'topic': 'methods', 'claim_ids': [], 'gap': 'No evidence'}]}
        for name, value in [('response.md', text), ('claims.json', json.dumps(claims)),
                            ('decision.json', json.dumps(decision))]:
            (out / name).write_text(value, encoding='utf-8')
        result = intake.check_response(card['spec']['id'])
        self.assertTrue(result['pass'])  # Literal checks only; never semantic acceptance.

    def test_money_does_not_expand_with_profile(self):
        self.profile()
        self.spec['budget_usd'] = 1.01
        with self.assertRaises(ValueError):
            intake.validate(self.spec)

    def test_twelve_seed_collection_passes_real_read_plan(self):
        from autonomy import source_outcomes
        self.profile()
        self.spec['research_queries'] = ['query number ' + str(i) for i in range(12)]
        card = self.submit()
        for i in range(12):
            p = intake.root(card['spec']['id']) / f'sources-{i}.md.json'
            p.write_text(json.dumps({'sources': [{'url': f'https://example.org/{i}',
                                                  'content': 'A primary source.'}]}), encoding='utf-8')
        result = source_outcomes.validate_collection(card)
        self.assertTrue(result['pass'])
        self.assertEqual(result['read_pages'], 12)

    def test_four_followup_builds_keep_old_proofs_and_only_new_commands(self):
        import copy
        self.profile()
        card = self.submit()
        completed = [intake.build_plan(card)[0]]
        completed[0].update(status='done', receipt='original-receipt',
                            verify_file='original-verdict', verify_fingerprint={'sha256': 'original'})
        ids = {completed[0]['id']}
        for i in range(4):
            before = copy.deepcopy(completed)
            request_research.propose(card, {'queries': [f'new focused query {i}'], 'reason': 'gap'},
                                     'fixture-model', 'followup')
            built = request_research.rebuild(card, completed)
            self.assertEqual(built[:-2], before)
            collector, answer = built[-2:]
            self.assertNotIn(collector['id'], ids)
            ids.add(collector['id'])
            self.assertEqual(len(collector['commands']), 1)
            self.assertIn(f'new focused query {i}', collector['commands'][0])
            self.assertEqual(answer['depends_on'], [t['id'] for t in completed] + [collector['id']])
            collector.update(status='done', receipt=f'receipt-{i}', verify_file=f'verdict-{i}',
                             verify_fingerprint={'sha256': f'proof-{i}'})
            completed.append(collector)
        self.assertEqual(request_research.read_plan(card)['followup_rounds'], 4)
