"""Read-only request provenance checks; model declarations are not acceptance."""
import hashlib
import json
from pathlib import Path

REQUEST_ID = 'MT-2026-11-15-literature-review-v8'
EXPECTED_REQUEST_SHA = 'b908bfbc5c16149cf35589e86baac28981570548b7f34344717a5aab183d2811'


def _json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def _inside(root, name):
    candidate = (root / name).absolute()
    if not candidate.is_relative_to(root) or candidate.resolve() != candidate:
        raise ValueError('unsafe observed path')
    return candidate


def observe_request(root, alive, mission_result=None, session_id=None, expected_request_sha=EXPECTED_REQUEST_SHA):
    root = Path(root).resolve()
    base = root / 'autonomy/workspace/requests' / REQUEST_ID
    lease = base / 'supervisor/lease.json'
    if lease.exists():
        try:
            pid = _json(lease)['pid']
            if type(pid) is not int or pid <= 0:
                return {'worker_alive': None}
            status = alive(pid)
            if status is True:
                return {'worker_alive': True}
            if status is not False:
                return {'worker_alive': None}
        except (OSError, ValueError, TypeError, KeyError):
            return {'worker_alive': None}
    try:
        ws = base / 'recovery-collection/attempt-001'
        card = _json(base / 'request.json')
        payload = {k: v for k, v in card.items() if k != 'sha256'}
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        if digest != card['sha256'] or digest != expected_request_sha or card['spec']['id'] != REQUEST_ID:
            raise ValueError('changed request')
        state = _json(ws / 'STATE.json')
        if state.get('phase') not in ('DONE', 'FAILED'):
            return {'worker_alive': None}  # No lease is not proof of safe replay.
        raw = (ws / 'outbox/facts.json').read_bytes()
        facts = json.loads(raw)
        sha = hashlib.sha256(raw).hexdigest()
        lifecycle = _json(base / 'supervisor/lifecycle.json')
        outcome = facts['request_outcome']
        if (facts.get('request_id') != REQUEST_ID or facts.get('request_sha256') != card['sha256']
                or outcome not in ('complete', 'partial', 'blocked')
                or lifecycle.get('outcome') != outcome or lifecycle.get('outcome_hash') != sha):
            raise ValueError('unbound lifecycle')
        accepted = False
        if outcome in ('complete', 'partial'):
            answer = next(t for t in state['tasks'] if t['id'] == 'answer-mentor')
            expected = 'done' if outcome == 'complete' else 'partial'
            if answer.get('status') != expected:
                raise ValueError('answer status mismatch')
            vp = _inside(root, answer['verify_file'])
            vp.relative_to(ws / 'verdicts')
            verdict = _json(vp)
            if answer.get('verify_fingerprint', {}).get('sha256') != hashlib.sha256(vp.read_bytes()).hexdigest():
                raise ValueError('current verdict fingerprint mismatch')
            expected_paths = {f'reports/mentor/{REQUEST_ID}/{n}' for n in ('response.md', 'claims.json', 'decision.json')}
            if verdict.get('pass') is not True or {p['path'] for p in verdict['artifacts']} != expected_paths:
                raise ValueError('missing deterministic proof')
            for artifact in verdict['artifacts']:
                if artifact.get('sha256') != hashlib.sha256(_inside(root, artifact['path']).read_bytes()).hexdigest():
                    raise ValueError('accepted artifact changed')
            if outcome == 'complete':
                events = [e for line in (ws / 'events.jsonl').read_text(encoding='utf-8').splitlines()
                          if (e := json.loads(line)).get('task_id') == 'answer-mentor'
                          and e.get('type') == 'semantic_review']
                latest = events[-1] if events else {}
                accepted = (latest.get('verdict') == 'PASS' and latest.get('verify_pass') is True
                            and latest.get('verify_file') == answer['verify_file']
                            and latest.get('verify_sha256') == answer['verify_fingerprint']['sha256']
                            and latest.get('task_sha256') == verdict.get('task_sha256')
                            and latest.get('artifact_sha256') == {p['path']: p['sha256'] for p in verdict['artifacts']})
                if not accepted:
                    raise ValueError('missing semantic PASS')
        observation = {'worker_alive': False, 'lifecycle': outcome, 'facts_sha': sha, 'accepted_complete': accepted}
        if mission_result and Path(mission_result).is_file():
            try:
                result = _json(Path(mission_result))
            except (OSError, ValueError):
                return observation  # A primary tool may still be writing this file.
            if result.get('session_id') == session_id and session_id:
                if result.get('status') == 'complete' and not accepted:
                    observation['hard_stop'] = 'model declared COMPLETE without accepted request proof; unresolved'
                elif result.get('status') == 'resource_blocked':
                    used = state.get('request_answer_attempts', 0)
                    cap = card['spec'].get('research_policy', {}).get('answer_attempts')
                    if type(cap) is int and used >= cap:
                        observation['hard_stop'] = 'author cap exhausted; accepted partial retained, full mission unresolved'
        return observation
    except (OSError, ValueError, TypeError, KeyError, StopIteration):
        return {'worker_alive': None, 'hard_stop': 'unverifiable request outcome; no automatic model launch'}
