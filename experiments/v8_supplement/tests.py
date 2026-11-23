"""Offline checks only: no provider, search or project runtime writes."""
import copy
import unittest
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from experiments.v8_supplement.run import main, validate_reply, build_author_prompt, build_review_prompt


class LiteralTests(unittest.TestCase):
    def setUp(self):
        self.claim = {"id": "N01", "claim": "A", "status": "supported", "source_url": "https://example.org/a", "quote": "one two", "evidence_file": "sources-12.md.json"}
        self.reply = {"response": "N01 https://example.org/a", "claims": [self.claim], "decision": {"completion_status": "partial", "reason": "missing evidence", "gaps": ["gap"], "recommendation": "investigate"}}
        self.evidence = {"sources-12.md.json": {"sources": [{"url": "https://example.org/a", "content": "one\n  two three"}]}}

    def check_bad(self):
        with self.assertRaises(ValueError):
            validate_reply(self.reply, self.evidence)

    def test_good(self):
        self.assertEqual(validate_reply(self.reply, self.evidence)["supported_claims"], 1)

    def test_unknown_status(self):
        self.claim["status"] = "unknown"; self.check_bad()

    def test_bad_quote(self):
        self.claim["quote"] = "not present"; self.check_bad()

    def test_bad_file(self):
        self.claim["evidence_file"] = "../secret"; self.check_bad()

    def test_missing_id(self):
        self.reply["response"] = "https://example.org/a"; self.check_bad()

    def test_missing_url(self):
        self.reply["response"] = "N01"; self.check_bad()

    def test_duplicate_id(self):
        self.reply["claims"].append(copy.deepcopy(self.claim)); self.check_bad()

    def test_wrong_page(self):
        self.evidence["sources-12.md.json"]["sources"][0]["url"] = "https://example.org/b"; self.check_bad()

    def test_bad_evidence(self):
        self.evidence["sources-12.md.json"] = {"sources": [None]}; self.check_bad()

    def test_unverified(self):
        self.claim["status"] = "unverified"
        self.assertEqual(validate_reply(self.reply, self.evidence)["supported_claims"], 0)

    def test_bad_decision(self):
        self.reply["decision"]["completion_status"] = "done"; self.check_bad()

    def test_cli_fail_closed(self):
        with patch('experiments.v8_supplement.run.execute', side_effect=ValueError('invalid')):
            with self.assertRaises(ValueError): main(['nonexistent.json'])

    def test_complete_with_explicit_gap_rejected(self):
        self.reply['decision']['completion_status'] = 'complete'
        self.check_bad()

    def test_partial_requires_gaps_and_consistent_review(self):
        from experiments.v8_supplement.run import accept_review
        self.reply['decision']['gaps'] = []
        self.check_bad()
        self.reply['decision'].update(completion_status='complete', gaps=[])
        self.assertIsNone(accept_review(self.reply, {'verdict': 'PARTIAL'}))
        self.assertEqual(accept_review(self.reply, {'verdict': 'PASS'}), 'complete')

    def test_amendment_counts_fifth_and_sixth_without_reset(self):
        from experiments.v8_supplement.run import reserve_author
        state = {'request_answer_attempts': 4, 'budget_used_usd': .049, 'subscription_run_id': 'same'}
        reserve_author(state); self.assertEqual(state['request_answer_attempts'], 5)
        reserve_author(state); self.assertEqual(state['request_answer_attempts'], 6)
        with self.assertRaises(ValueError): reserve_author(state)
        self.assertEqual(state['budget_used_usd'], .049); self.assertEqual(state['subscription_run_id'], 'same')

    def test_packets_include_brief_and_instruction(self):
        pages = [{"evidence_file": "sources-12.md.json", "url": "https://example.org/a", "content": "one two " + "x" * 3000}]
        author, visible = build_author_prompt("whole brief", "exact instruction", "summary", pages)
        self.assertIn("whole brief", author)
        self.assertIn('"omitted_chars":', author)
        review = build_review_prompt("whole brief", "exact instruction", self.reply, visible)
        self.assertIn("whole brief", review)
        self.assertIn("exact instruction", review)

    def test_author_oversize_fails(self):
        with self.assertRaises(ValueError):
            build_author_prompt("brief", "instruction", "summary", [], limit=1)

    def test_author_cannot_quote_unseen_suffix(self):
        pages = [{"evidence_file": "sources-12.md.json", "url": "https://example.org/a", "content": "x" * 2500 + "one two"}]
        _, visible = build_author_prompt("brief", "instruction", "summary", pages)
        with self.assertRaises(ValueError):
            validate_reply(self.reply, visible)

    def test_review_oversize_fails(self):
        with self.assertRaises(ValueError):
            build_review_prompt("brief", "instruction", self.reply, self.evidence, limit=1)


class PipelineTests(unittest.TestCase):
    def test_mocked_collection_author_review_preserves_old_state(self):
        self.pipeline()

    def test_stop_between_author_and_reviewer_prevents_review_call(self):
        self.pipeline(stop_after_author=True)

    def pipeline(self, stop_after_author=False):
        from autonomy import intake, paths, research, router
        from experiments.v8_supplement.run import execute, PIN
        import yaml
        real_root = paths.PROJECT_ROOT
        real_config = yaml.safe_load((real_root / 'autonomy/config.yaml').read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve(); rid = 'MT-2026-11-15-literature-review-v8'
            base = root / 'autonomy/workspace/requests' / rid
            prior = base / 'recovery-collection/attempt-001'
            (prior / 'outbox').mkdir(parents=True); (base / 'run').mkdir()
            original = {'phase': 'DONE', 'request_answer_attempts': 4, 'request_sources_attempted': 13,
                        'request_coordinator_seconds': 1023, 'subscription_run_id': 'same',
                        'budget_used_usd': .049, 'attempts_by_provider': {'kimi_pro': 8, 'chatgpt_critic': 1},
                        'calls_by_provider': {'kimi_pro': 8}, 'request_work_seconds': {'sources': 128, 'answer': 159}}
            (prior / 'STATE.json').write_text(json.dumps(original), encoding='utf-8')
            (prior / 'outbox/facts.json').write_text('{"request_outcome":"partial"}')
            docs = root / 'docs/audits/2026-11-16'; docs.mkdir(parents=True)
            (docs / 'v8-accepted-partial.json').write_text('{"artifacts_sha256":{}}')
            amendment = root / 'docs/audits/2026-11-17'; amendment.mkdir()
            (amendment / 'v8-continuation-amendment.md').write_text('explicit amendment')
            brief = root / 'experiments/v8_supplement'; brief.mkdir(parents=True)
            (brief / 'brief.md').write_text('four questions and strategic choice')
            (root / 'autonomy/config.yaml').write_text(yaml.safe_dump(real_config), encoding='utf-8')
            for name in ('experiments/v8_supplement/run.py', 'autonomy/router.py', 'autonomy/providers.py',
                         'autonomy/research.py', 'autonomy/request_limits.py'):
                p = root / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes((real_root / name).read_bytes())
            qp = root / 'queries.json'; qp.write_text(json.dumps({'queries': [f'query {i}' for i in range(8)], 'reason': 'gaps'}))
            card = {'sha256': PIN, 'spec': {'id': rid, 'instruction': 'exact instruction', 'time_limit_minutes': 30,
                    'research_policy': {'profile': 'literature', 'max_queries': 30, 'pages_per_query': 2}}}
            def collect(command, **kwargs):
                note = root / command[command.index('--out') + 1]; index = int(note.stem.split('-')[1]); note.write_text('source')
                Path(str(note) + '.json').write_text(json.dumps({'sources': [{'url': f'https://paper.org/{index}', 'content': f'Exact evidence number {index}.'}]}))
                return SimpleNamespace(returncode=0, stdout=b'fixture', stderr=b'')
            class FakeRouter:
                def __init__(self, cfg, log, wait_hook):
                    self.cfg = cfg
                    assert cfg['roles']['verifier'] == ['chatgpt_critic']
                    assert cfg['night']['max_calls_per_provider']['kimi_pro'] == 8
                    assert cfg['role_limits']['verifier']['max_tokens'] == 24000
                def call(self, role, state, messages, **kwargs):
                    if role == 'executor':
                        if stop_after_author:
                            (base / 'supplement-run/STOP').touch()
                        claims = [{'id': f'N{i}', 'claim': f'number{i}', 'status': 'supported',
                                   'source_url': f'https://paper.org/{i}', 'quote': f'Exact evidence number {i}.',
                                   'evidence_file': f'autonomy/workspace/requests/{rid}/sources-{i}.md.json'} for i in range(12, 16)]
                        text = ' '.join(f'N{i} https://paper.org/{i}' for i in range(12, 16))
                        state.setdefault('last_model_by_role', {})['executor'] = 'author-model'
                        return SimpleNamespace(text=json.dumps({'response': text, 'claims': claims, 'decision': {
                            'completion_status': 'complete', 'gaps': [], 'reason': 'bounded', 'recommendation': 'measure'}}), model='author-model')
                    state['attempts_by_provider']['chatgpt_critic'] += 1
                    return SimpleNamespace(text=json.dumps({'verdict': 'PASS', 'reason': 'mock review', 'fixes': []}), model='different-reviewer')
            old = (prior / 'STATE.json').read_bytes()
            with patch.object(paths, 'PROJECT_ROOT', root), patch.object(intake, 'load', return_value=card), \
                 patch('experiments.v8_supplement.run.subprocess.run', side_effect=collect), patch.object(router, 'Router', FakeRouter):
                if stop_after_author:
                    with self.assertRaisesRegex(ValueError, 'STOP'): execute(qp)
                else:
                    self.assertEqual(execute(qp), 0)
            self.assertEqual((prior / 'STATE.json').read_bytes(), old)
            state = json.loads((base / 'supplement-run/STATE.json').read_text(encoding='utf-8'))
            self.assertEqual(state['request_sources_attempted'], 21)
            self.assertEqual(state['request_answer_attempts'], 5)
            self.assertEqual(state['attempts_by_provider']['kimi_pro'], 8)
            self.assertEqual(state['subscription_run_id'], 'same')
            result = json.loads((root / f'reports/mentor/{rid}/supplement/acceptance.json').read_text(encoding='utf-8'))
            self.assertEqual(result['outcome'], 'unreviewed' if stop_after_author else 'complete')
            self.assertEqual(state['attempts_by_provider']['chatgpt_critic'], 1 if stop_after_author else 2)
            self.assertTrue(json.loads((base / 'supplement-run/preservation.json').read_text())['original_run_and_accepted_sources_unchanged'])


if __name__ == "__main__":
    unittest.main()
