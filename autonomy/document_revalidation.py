"""One operator-reviewed document repair, without a fifth model author call."""
import argparse
import copy
import json
from pathlib import Path

from . import collection_recovery as cr, evidence, intake, manifest, paths, runner
from .receipt_revalidation import OPERATOR_FILES, _repair_baseline

FILES = ('response.md', 'claims.json', 'decision.json')
REPAIR_CODE = OPERATOR_FILES | {
    'autonomy/document_repair.py', 'autonomy/document_revalidation.py',
    'autonomy/tests/test_document_repair.py', 'autonomy/tests/test_document_revalidation.py',
    'autonomy/request_research.py',
    'autonomy/tests/test_request_partial.py',
}


def _seed(original):
    """Keep all resource counters. The next phase cannot call the author."""
    st = copy.deepcopy(original)
    if (st.get('phase') != 'DONE' or st.get('task') is not None or st.get('violations')
            or type(st.get('request_answer_attempts')) is not int or st['request_answer_attempts'] != 4):
        raise ValueError('unsupported exhausted document state')
    collector = next(t for t in st['tasks'] if t['id'] == 'collect-sources')
    answer = next(t for t in st['tasks'] if t['id'] == 'answer-mentor')
    if collector['status'] != 'done' or answer['status'] != 'failed' or answer.get('execution') != 'document_only':
        raise ValueError('unsupported task states')
    answer['status'] = 'pending'
    for key in ('receipt', 'verify_file', 'verify_fingerprint'):
        answer.pop(key, None)
    st.update(phase='PLAN', request_replan_pending=True, needs_human=None, resume_after_approval='VERIFY',
              task={'id': 'answer-mentor', 'iter': 4, 'errors': [], 'mentor_note': None,
                    'started_ts': st.get('night_started_ts')})
    st['operator_document_revalidation'] = True
    return st


def prepare(request_id):
    base = cr._safe(intake.root(request_id))
    ws = base / 'recovery-collection/attempt-001'
    card = intake.load(request_id, require_current=False)
    prior = json.loads((ws / 'recovery.json').read_text(encoding='utf-8'))
    if (prior['request_sha256'] != card['sha256']
            or prior['source_manifest'] != cr._manifest(base / 'run')
            or prior['current_context_sha256'] != intake.context_hashes(card['spec'])):
        raise ValueError('original run or frozen context changed')
    original = json.loads((ws / 'STATE.json').read_text(encoding='utf-8'))
    seeded = _seed(original)
    old_answer = next(t for t in original['tasks'] if t['id'] == 'answer-mentor')
    verdict_path = cr._safe(paths.PROJECT_ROOT / old_answer['verify_file'])
    verdict_path.relative_to(ws / 'verdicts')
    if evidence.fingerprint(old_answer['verify_file']) != old_answer['verify_fingerprint']:
        raise ValueError('old verdict changed')
    verdict = json.loads(verdict_path.read_text(encoding='utf-8'))
    failed = [r for r in verdict['checks'] if not r['ok']]
    if (len(failed) != 1 or failed[0]['check'] != {'mentor_response': request_id}
            or not isinstance(failed[0]['detail'], dict)
            or failed[0]['detail'].get('errors') != [{'claim_id': None, 'codes': ['response_structure_invalid']}]):
        raise ValueError('not the reviewed document structure failure')
    folder = ws / 'document-revalidation'
    with cr._bind({'card': card, 'base': ws, 'current_context_sha256': prior['current_context_sha256']}):
        collector = next(t for t in original['tasks'] if t['id'] == 'collect-sources')
        proof = runner._verified_result(collector, collector)
        if not proof or not proof.get('pass'):
            raise ValueError('collection proof no longer valid')
        checked = intake.check_response(request_id)
        if not checked.get('pass'):
            raise ValueError('repaired document did not pass deterministic validation')
        cfg = runner.load_config()
        before = json.loads((ws / 'snapshot_before.json').read_text(encoding='utf-8'))
        after = manifest.snapshot(cfg)
        delta = manifest.diff(before, after)
        outside = [p for group in delta.values() for p in group if not paths.writable(p, cfg)]
        snapshot, changes = _repair_baseline(before, after, outside, REPAIR_CODE)
    folder.mkdir(exist_ok=False)
    for name in ('STATE.json', 'snapshot_before.json', 'outbox/facts.json', 'outbox/report.md'):
        target = folder / 'prior' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ws / name).read_bytes())
    out = intake.output_dir(card)
    output_sha = {n: cr._sha(out / n) for n in FILES}
    record = {'request_id': request_id, 'card': card, 'context_sha256': prior['current_context_sha256'],
              'original_run_manifest': prior['source_manifest'], 'output_sha256': output_sha,
              'operator_code_changes': changes,
              'scope': 'Lossless envelope repair, exact source quote corrections and scoped scientific reviewer fixes; no model author retry.',
              'prior_state_sha256': cr._sha(folder / 'prior/STATE.json'),
              'prior_failed_verdict_sha256': cr._sha(verdict_path), 'deterministic_check': checked}
    (ws / 'STATE.json').write_text(json.dumps(seeded, ensure_ascii=False, indent=2), encoding='utf-8')
    (ws / 'snapshot_before.json').write_text(json.dumps(snapshot, ensure_ascii=False), encoding='utf-8')
    (ws / 'night_plan.approval.json').unlink(missing_ok=True)
    record.update(seed_state_sha256=cr._sha(ws / 'STATE.json'), snapshot_sha256=cr._sha(ws / 'snapshot_before.json'))
    (folder / 'authorization.json').write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
    return folder


def run(folder):
    folder = cr._safe(Path(folder))
    record = json.loads((folder / 'authorization.json').read_text(encoding='utf-8'))
    request_id = record['request_id']
    card = intake.load(request_id, require_current=False)
    base = intake.root(request_id)
    ws = base / 'recovery-collection/attempt-001'
    if (folder != ws / 'document-revalidation' or card != record['card']
            or record['original_run_manifest'] != cr._manifest(base / 'run')
            or record['context_sha256'] != intake.context_hashes(card['spec'])
            or record['seed_state_sha256'] != cr._sha(ws / 'STATE.json')
            or record['snapshot_sha256'] != cr._sha(ws / 'snapshot_before.json')
            or record['output_sha256'] != {n: cr._sha(intake.output_dir(card) / n) for n in FILES}):
        raise ValueError('document checkpoint changed')
    from . import request_supervisor
    with request_supervisor.lease(base / 'supervisor'):
        selection = record.get('critic_selection')
        if selection not in (None, {'critic': ['chatgpt_critic']}):
            raise ValueError('unauthorized critic selection')
        role_token = runner._REQUEST_ROLE_SELECTION.set(selection)
        try:
            with cr._bind({'card': card, 'base': ws, 'current_context_sha256': record['context_sha256']}):
                with request_supervisor.relay_stop(base / 'supervisor', ws):
                    return request_supervisor.run_loop(request_id, ws, base / 'supervisor')
        finally:
            runner._REQUEST_ROLE_SELECTION.reset(role_token)


def clarify(folder):
    """Archive a rejected planning gate and clarify VERIFY-only, not new authorship."""
    folder = cr._safe(Path(folder))
    record = json.loads((folder / 'authorization.json').read_text(encoding='utf-8'))
    card = intake.load(record['request_id'], require_current=False)
    base = intake.root(record['request_id'])
    ws = base / 'recovery-collection/attempt-001'
    if (folder != ws / 'document-revalidation' or card != record['card']
            or record['original_run_manifest'] != cr._manifest(base / 'run')
            or record['context_sha256'] != intake.context_hashes(card['spec'])
            or record['output_sha256'] != {n: cr._sha(intake.output_dir(card) / n) for n in FILES}):
        raise ValueError('cannot clarify changed outputs or context')
    state = json.loads((ws / 'STATE.json').read_text(encoding='utf-8'))
    if (state.get('phase') != 'DONE' or state.get('critique', {}).get('verdict') != 'revise'
            or state.get('resume_after_approval') != 'VERIFY' or state.get('request_answer_attempts') != 4
            or state.get('task', {}).get('id') != 'answer-mentor' or state['task'].get('iter') != 4
            or state.get('violations')):
        raise ValueError('not a rejected VERIFY-only planning gate')
    archive = folder / 'planning-clarification-01'
    archive.mkdir(exist_ok=False)
    for name in ('STATE.json', 'outbox/report.md', 'outbox/critique.md'):
        target = archive / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ws / name).read_bytes())
    (archive / 'previous-authorization.json').write_bytes((folder / 'authorization.json').read_bytes())
    state.update(phase='PLAN', request_replan_pending=True, needs_human=None)
    answer = next(t for t in state['tasks'] if t['id'] == 'answer-mentor')
    answer['hint'] += (' РЕЖИМ ПОВТОРНОЙ ПРИЁМКИ: авторская попытка4/4 уже завершена; '
                       'операторские исправления записаны отдельно. Pending=VERIFY+REVIEW, '
                       'не EXECUTE. Любой FAIL не даёт пятой авторской попытки; итог partial или blocked.')
    with cr._bind({'card': card, 'base': ws, 'current_context_sha256': record['context_sha256']}):
        cfg = runner.load_config()
        before = json.loads((ws / 'snapshot_before.json').read_text(encoding='utf-8'))
        after = manifest.snapshot(cfg)
        delta = manifest.diff(before, after)
        outside = [p for group in delta.values() for p in group if not paths.writable(p, cfg)]
        snapshot, changes = _repair_baseline(before, after, outside, REPAIR_CODE)
    (ws / 'STATE.json').write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    (ws / 'snapshot_before.json').write_text(json.dumps(snapshot, ensure_ascii=False), encoding='utf-8')
    (ws / 'night_plan.approval.json').unlink(missing_ok=True)
    record.update(seed_state_sha256=cr._sha(ws / 'STATE.json'), snapshot_sha256=cr._sha(ws / 'snapshot_before.json'),
                  critic_selection={'critic': ['chatgpt_critic']},
                  critic_selection_reason='Use the existing critic fallback; reserve last Kimi call for final semantic REVIEW; no cap increase.',
                  clarification_code_changes=changes)
    (folder / 'authorization.json').write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
    return folder


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('prepare', 'run', 'clarify'))
    parser.add_argument('value')
    args = parser.parse_args()
    if args.command == 'prepare':
        print(prepare(args.value))
        return 0
    if args.command == 'clarify':
        print(clarify(args.value))
        return 0
    return 0 if run(args.value) in ('complete', 'partial') else 1


if __name__ == '__main__':
    raise SystemExit(main())
