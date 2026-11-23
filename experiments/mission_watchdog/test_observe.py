import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from experiments.mission_watchdog.observe import REQUEST_ID, observe_request


class ObserveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.base = self.root / 'autonomy/workspace/requests' / REQUEST_ID
        self.ws = self.base / 'recovery-collection/attempt-001'
        (self.ws / 'outbox').mkdir(parents=True)
        (self.ws / 'verdicts').mkdir()
        (self.base / 'supervisor').mkdir()
        self.card = {'spec': {'id': REQUEST_ID, 'research_policy': {'answer_attempts': 4}}}
        self.card['sha256'] = hashlib.sha256(json.dumps(self.card, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        self.authorized_sha = self.card['sha256']
        self.put(self.base / 'request.json', self.card)
        self.state = {'phase': 'DONE', 'request_answer_attempts': 4, 'tasks': [
            {'id': 'answer-mentor', 'status': 'partial', 'verify_file': str((self.ws / 'verdicts/ok.json').relative_to(self.root)).replace('\\', '/')}]}
        artifacts = []
        for name in ('response.md', 'claims.json', 'decision.json'):
            p = self.root / f'reports/mentor/{REQUEST_ID}' / name
            p.parent.mkdir(parents=True, exist_ok=True); p.write_text('accepted', encoding='utf-8')
            artifacts.append({'path': p.relative_to(self.root).as_posix(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
        self.put(self.ws / 'verdicts/ok.json', {'pass': True, 'task_sha256': 'task-sha', 'artifacts': artifacts})
        self.state['tasks'][0]['verify_fingerprint'] = {'sha256': hashlib.sha256((self.ws / 'verdicts/ok.json').read_bytes()).hexdigest()}
        self.save('partial')

    def observe(self, alive=lambda _: False, mission_result=None, session_id=None):
        return observe_request(self.root, alive, mission_result, session_id, self.authorized_sha)

    def pass_event(self):
        v = json.loads((self.ws / 'verdicts/ok.json').read_text(encoding='utf-8'))
        task = self.state['tasks'][0]
        return {'task_id': 'answer-mentor', 'type': 'semantic_review', 'verdict': 'PASS',
                'verify_pass': True, 'verify_file': task['verify_file'], 'verify_sha256': task['verify_fingerprint']['sha256'],
                'task_sha256': v['task_sha256'], 'artifact_sha256': {p['path']: p['sha256'] for p in v['artifacts']}}

    @staticmethod
    def put(path, value): path.write_text(json.dumps(value), encoding='utf-8')

    def save(self, outcome):
        self.put(self.ws / 'STATE.json', self.state)
        self.put(self.ws / 'outbox/facts.json', {'request_id': REQUEST_ID, 'request_sha256': self.card['sha256'], 'request_outcome': outcome})
        sha = hashlib.sha256((self.ws / 'outbox/facts.json').read_bytes()).hexdigest()
        self.put(self.base / 'supervisor/lifecycle.json', {'outcome': outcome, 'outcome_hash': sha})

    def test_partial_is_never_complete(self):
        got = self.observe()
        self.assertEqual(got['lifecycle'], 'partial'); self.assertFalse(got['accepted_complete'])

    def test_model_complete_does_not_override_partial(self):
        p = self.root / 'result.json'; self.put(p, {'session_id': 's', 'status': 'complete'})
        got = self.observe(mission_result=p, session_id='s')
        self.assertFalse(got['accepted_complete']); self.assertIn('without accepted', got['hard_stop'])

    def test_complete_requires_semantic_pass(self):
        self.state['tasks'][0]['status'] = 'done'; self.save('complete')
        (self.ws / 'events.jsonl').write_text('', encoding='utf-8')
        self.assertIn('hard_stop', self.observe())
        (self.ws / 'events.jsonl').write_text(json.dumps(self.pass_event()), encoding='utf-8')
        self.assertTrue(self.observe()['accepted_complete'])

    def test_unknown_pid_is_not_dead(self):
        self.put(self.base / 'supervisor/lease.json', {'pid': 123})
        self.assertIsNone(self.observe(alive=lambda _: None)['worker_alive'])

    def test_changed_card_with_recomputed_digest_not_authorized(self):
        self.card['spec']['research_policy']['answer_attempts'] = 40
        payload = {k: v for k, v in self.card.items() if k != 'sha256'}
        self.card['sha256'] = hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        self.put(self.base / 'request.json', self.card); self.save('partial')
        self.assertIn('hard_stop', self.observe())

    def test_historical_pass_cannot_accept_new_revision(self):
        self.state['tasks'][0]['status'] = 'done'; self.save('complete')
        (self.ws / 'events.jsonl').write_text(json.dumps(self.pass_event()), encoding='utf-8')
        vp = self.ws / 'verdicts/ok.json'; v = json.loads(vp.read_text())
        p = self.root / v['artifacts'][0]['path']; p.write_text('new revision')
        v['artifacts'][0]['sha256'] = hashlib.sha256(p.read_bytes()).hexdigest()
        self.put(vp, v)
        self.state['tasks'][0]['verify_fingerprint']['sha256'] = hashlib.sha256(vp.read_bytes()).hexdigest()
        self.save('complete')
        self.assertIn('hard_stop', self.observe())

    def test_latest_negative_review_overrides_old_pass(self):
        self.state['tasks'][0]['status'] = 'done'; self.save('complete')
        event = self.pass_event(); negative = dict(event, verdict='FAIL')
        (self.ws / 'events.jsonl').write_text(json.dumps(event) + '\n' + json.dumps(negative), encoding='utf-8')
        self.assertIn('hard_stop', self.observe())

    def test_modified_artifact_prevents_wake(self):
        (self.root / f'reports/mentor/{REQUEST_ID}/claims.json').write_text('changed')
        self.assertIn('hard_stop', self.observe())

    def test_live_worker_prevents_dispatch(self):
        self.put(self.base / 'supervisor/lease.json', {'pid': 123})
        self.assertIs(self.observe(alive=lambda _: True)['worker_alive'], True)

    def test_resource_stop_not_fake_completion(self):
        p = self.root / 'result.json'; self.put(p, {'session_id': 's', 'status': 'resource_blocked'})
        got = self.observe(mission_result=p, session_id='s')
        self.assertFalse(got['accepted_complete']); self.assertIn('cap exhausted', got['hard_stop'])


if __name__ == '__main__': unittest.main()
