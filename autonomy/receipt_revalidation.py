"""Recheck a successful collection stopped only by the supervisor's own log.

No command is replayed, no old PASS is inherited. An explicit operator repair
manifest preserves the failed report/verdict and accounts for changed code.
"""
import argparse
import copy
import json
from pathlib import Path

from . import collection_recovery as cr, evidence, intake, manifest, paths, runner

OPERATOR_FILES = {
    'autonomy/receipt_revalidation.py', 'autonomy/tests/test_receipt_revalidation.py',
    'autonomy/collection_recovery.py', 'autonomy/runner.py', 'autonomy/manifest.py',
    'autonomy/scripts/start_request.ps1',
    'autonomy/request_supervisor.py', 'autonomy/tests/test_request_supervisor.py',
}


def _check_failure(verdict, expected_log):
    failed = [r for r in verdict['checks'] if not r['ok']]
    if failed != [{'check': {'write_scope': True}, 'ok': False, 'detail': expected_log}]:
        raise ValueError('other failed checks must not be waived')


def _repair_baseline(before, after, changed_outside, allowed):
    if set(changed_outside) - allowed:
        raise ValueError('unexplained out-of-scope change: ' + ','.join(set(changed_outside) - allowed))
    result = copy.deepcopy(before)
    changes = {}
    for name in changed_outside:
        changes[name] = {'before': before.get(name), 'after': after.get(name)}
        if name in after:
            result[name] = after[name]
        else:
            result.pop(name, None)
    return result, changes


def prepare(request_id):
    base = cr._safe(intake.root(request_id))
    workspace = base / 'recovery-collection/attempt-001'
    card = intake.load(request_id, require_current=False)
    journal = json.loads((workspace / 'recovery.json').read_text(encoding='utf-8'))
    if (journal['request_sha256'] != card['sha256']
            or journal['source_manifest'] != cr._manifest(base / 'run')
            or journal['current_context_sha256'] != intake.context_hashes(card['spec'])):
        raise ValueError('original run or frozen context changed')
    st = json.loads((workspace / 'STATE.json').read_text(encoding='utf-8'))
    current = st.get('task')
    expected_log = intake.rel(base / '.supervisorstdout.log')
    if (st.get('phase') != 'DONE' or not current or current.get('id') != 'collect-sources'
            or current.get('iter') != 1 or current.get('errors')
            or st.get('request_answer_attempts', 0) != 0
            or st.get('needs_human') != 'обнаружены изменения вне разрешённых путей; требуется проверка владельца'
            or st.get('violations') != [{'task': 'collect-sources', 'kind': 'changed_out_of_scope', 'path': expected_log}]):
        raise ValueError('not the controller-log-only failure')
    verdict_path = cr._safe(paths.PROJECT_ROOT / current['verify_file'])
    verdict_path.relative_to(workspace / 'verdicts')
    if current['verify_fingerprint'] != evidence.fingerprint(current['verify_file']):
        raise ValueError('old verdict changed')
    verdict = json.loads(verdict_path.read_text(encoding='utf-8'))
    _check_failure(verdict, expected_log)
    if any((intake.output_dir(card) / n).exists() for n in ('response.md', 'claims.json', 'decision.json')):
        raise ValueError('answer already exists')
    checkpoint = workspace / 'receipt-revalidation'
    checkpoint.mkdir(exist_ok=False)
    original_snapshot = json.loads((workspace / 'snapshot_before.json').read_text(encoding='utf-8'))
    with cr._bind({'card': card, 'base': workspace, 'current_context_sha256': journal['current_context_sha256']}):
        cfg = runner.load_config()
        task = next(t for t in st['tasks'] if t['id'] == 'collect-sources')
        if not evidence.validate(current['receipt'], task, runner._plan_sha256([task]))[0]:
            raise ValueError('successful receipt no longer valid')
        after = manifest.snapshot(cfg)
        delta = manifest.diff(original_snapshot, after)
        changed_outside = [p for kind in delta.values() for p in kind if not paths.writable(p, cfg)]
        controls = {intake.rel(base / 'supervisor' / n) for n in
                    ('lease.json', 'reclaim.lock', 'lifecycle.json', 'lifecycle.tmp')}
        allowed = OPERATOR_FILES | controls | {expected_log}
        repaired_snapshot, operator_changes = _repair_baseline(original_snapshot, after, changed_outside, allowed)
    # Preserve every failed artefact and explicitly distinguish resolution from
    # deleting a violation. Runtime receives a new critic and a new verification.
    for name in ('STATE.json', 'snapshot_before.json', 'outbox/facts.json', 'outbox/report.md'):
        target = checkpoint / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((workspace / name).read_bytes())
    st['resolved_orchestrator_violations'] = copy.deepcopy(st['violations'])
    st['violations'] = []
    st.update(phase='PLAN', request_replan_pending=True, needs_human=None, resume_after_approval='VERIFY')
    (workspace / 'snapshot_before.json').write_text(json.dumps(repaired_snapshot, ensure_ascii=False), encoding='utf-8')
    (workspace / 'STATE.json').write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding='utf-8')
    (workspace / 'night_plan.approval.json').unlink(missing_ok=True)
    record = {'request_id': request_id, 'request_sha256': card['sha256'],
              'workspace': intake.rel(workspace), 'context_sha256': journal['current_context_sha256'],
              'original_run_manifest': journal['source_manifest'], 'operator_changes': operator_changes,
              'prior_state_sha256': cr._sha(checkpoint / 'STATE.json'),
              'seed_state_sha256': cr._sha(workspace / 'STATE.json'),
              'snapshot_sha256': cr._sha(workspace / 'snapshot_before.json'),
              'receipt_sha256': cr._sha(paths.PROJECT_ROOT / current['receipt']),
              'card': card}
    (checkpoint / 'authorization.json').write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
    return checkpoint


def run(checkpoint):
    checkpoint = cr._safe(Path(checkpoint))
    record = json.loads((checkpoint / 'authorization.json').read_text(encoding='utf-8'))
    request_id = record['request_id']
    card = intake.load(request_id, require_current=False)
    base = intake.root(request_id)
    workspace = base / 'recovery-collection/attempt-001'
    if (checkpoint != workspace / 'receipt-revalidation' or card != record['card']
            or record['original_run_manifest'] != cr._manifest(base / 'run')
            or record['context_sha256'] != intake.context_hashes(card['spec'])
            or record['seed_state_sha256'] != cr._sha(workspace / 'STATE.json')
            or record['snapshot_sha256'] != cr._sha(workspace / 'snapshot_before.json')):
        raise ValueError('revalidation checkpoint changed')
    st = json.loads((workspace / 'STATE.json').read_text(encoding='utf-8'))
    task = next(t for t in st['tasks'] if t['id'] == 'collect-sources')
    from . import request_supervisor
    with request_supervisor.lease(base / 'supervisor'):
        with cr._bind({'card': card, 'base': workspace, 'current_context_sha256': record['context_sha256']}):
            if (record['receipt_sha256'] != cr._sha(paths.PROJECT_ROOT / st['task']['receipt'])
                    or not evidence.validate(st['task']['receipt'], task, runner._plan_sha256([task]))[0]):
                raise ValueError('receipt changed before revalidation')
            with request_supervisor.relay_stop(base / 'supervisor', workspace):
                return request_supervisor.run_loop(request_id, workspace, base / 'supervisor')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('prepare', 'run'))
    parser.add_argument('value')
    args = parser.parse_args()
    if args.command == 'prepare':
        print(prepare(args.value))
        return 0
    return 0 if run(args.value) in ('complete', 'partial') else 1


if __name__ == '__main__':
    raise SystemExit(main())
