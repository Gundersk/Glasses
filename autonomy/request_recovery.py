"""Offline preparation only. This module never runs a request or repairs code."""
import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

from . import evidence, intake, paths, request_research, runner


class RecoveryError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _safe(path):
    root = paths.PROJECT_ROOT.resolve()
    path = Path(path).absolute()
    try:
        rel = path.relative_to(root)
    except ValueError:
        raise RecoveryError('unsafe_path') from None
    p = root
    for part in rel.parts:
        p = p / part
        if p.is_symlink() or p.resolve() != p:
            raise RecoveryError('unsafe_path')
    return path


def _hash(fp):
    h = hashlib.sha256()
    with _safe(fp).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def _manifest(run):
    result = {}
    for fp in sorted(run.rglob('*')):
        _safe(fp)
        rel = fp.relative_to(run)
        if 'cache' in rel.parts:
            continue
        if fp.is_file():
            result[rel.as_posix()] = _hash(fp)
        elif not fp.is_dir():
            raise RecoveryError('unsafe_path')
    return result


def _json(fp):
    return json.loads(_safe(fp).read_text(encoding='utf-8'))


def _source(request_id):
    base = _safe(intake.root(request_id))
    run = _safe(base / 'run')
    for name in ('request.json', 'context.md'):
        _safe(base / name)
    card = intake.load(request_id, require_current=False)
    if intake.scope_step(card['spec']['closes']) != card.get('scope_quote'):
        raise RecoveryError('scope_changed')
    st = _json(run / 'STATE.json')
    facts = _json(run / 'outbox/facts.json')
    _safe(run / 'outbox/report.md')
    if (not (run / 'outbox/report.md').is_file() or not isinstance(st, dict)
            or st.get('phase') != 'DONE' or st.get('context_failure') != 'packet_too_large'
            or not st.get('needs_human') or facts.get('request_outcome') != 'blocked'
            or facts.get('request_id') != request_id or facts.get('request_sha256') != card['sha256']):
        raise RecoveryError('unsupported_source_state')
    if st.get('request_answer_attempts', 0) != 0 or type(st.get('request_answer_attempts', 0)) is not int:
        raise RecoveryError('unsupported_author_attempt')
    current = st.get('task')
    if not isinstance(current, dict) or current.get('id') != 'answer-mentor' or type(current.get('iter')) is not int or current['iter'] != 0:
        raise RecoveryError('unsupported_current_task')
    out = _safe(intake.output_dir(card))
    if any(_safe(out / name).exists() for name in ('response.md', 'claims.json', 'decision.json')):
        raise RecoveryError('response_exists')
    tasks = st.get('tasks')
    if not isinstance(tasks, list) or not tasks or any(not isinstance(t, dict) for t in tasks):
        raise RecoveryError('invalid_tasks')
    ids = [t.get('id') for t in tasks]
    if any(not isinstance(i, str) for i in ids) or len(set(ids)) != len(ids):
        raise RecoveryError('invalid_tasks')
    pending = [t for t in tasks if t.get('status') == 'pending']
    if len(pending) != 1 or pending[0].get('id') != 'answer-mentor' or any(t.get('status') not in ('done', 'pending') for t in tasks):
        raise RecoveryError('unsupported_tasks')
    if any(t.get('request_sha256') != card['sha256'] for t in tasks):
        raise RecoveryError('invalid_tasks')
    deps = pending[0].get('depends_on')
    done = [t for t in tasks if t.get('status') == 'done']
    if not isinstance(deps, list) or len(set(deps)) != len(deps) or set(deps) != {t['id'] for t in done} or not done:
        raise RecoveryError('invalid_dependencies')
    # Verify every completed dependency, using the ORIGINAL workspace required by
    # evidence.validate. This is read-only and restores global state even on error.
    old_workspace, old_card = paths.WORKSPACE, runner._ACTIVE_REQUEST
    try:
        paths.WORKSPACE, runner._ACTIVE_REQUEST = run, card
        for task in done:
            for key, directory in (('verify_file', 'verdicts'), ('receipt', 'evidence')):
                value = task.get(key)
                if not isinstance(value, str):
                    raise RecoveryError('invalid_dependency_proof')
                fp = _safe(paths.PROJECT_ROOT / value)
                if not fp.is_relative_to(run / directory):
                    raise RecoveryError('invalid_dependency_proof')
            for rel in task.get('inputs', []) + evidence.outputs(task):
                if not isinstance(rel, str):
                    raise RecoveryError('unsafe_path')
                _safe(paths.PROJECT_ROOT / rel)
            verdict = runner._verified_result(task, task)
            if not isinstance(verdict, dict) or verdict.get('pass') is not True:
                raise RecoveryError('invalid_dependency_proof')
    finally:
        paths.WORKSPACE, runner._ACTIVE_REQUEST = old_workspace, old_card
    if request_research.pending_update(card).exists():
        raise RecoveryError('pending_research_update')
    for fp in request_research.plan_files(card):
        _safe(fp)
    plan = request_research.read_plan(card) if request_research.policy(card) else {'sha256': None}
    manifest = _manifest(run)
    for name in ('STATE.json', 'outbox/facts.json', 'outbox/report.md', 'goals.yaml', 'night_plan.yaml', 'snapshot_before.json'):
        if name not in manifest:
            raise RecoveryError('missing_source_file')
    return base, run, card, st, plan, manifest


def _attempts(base):
    recovery = _safe(base / 'recovery')
    if not recovery.exists():
        return []
    if not recovery.is_dir():
        raise RecoveryError('invalid_recovery_directory')
    result = []
    for p in recovery.iterdir():
        _safe(p)
        if not re.fullmatch(r'attempt-\d{3}', p.name) or not p.is_dir():
            raise RecoveryError('invalid_recovery_directory')
        result.append(p)
    if any(p.name not in ('attempt-001', 'attempt-002') for p in result):
        raise RecoveryError('invalid_recovery_directory')
    return sorted(result)


def inspect_resume(request_id, recovery_path):
    """Validate an inert prepared workspace, its origin and unchanged counters."""
    try:
        base, run, card, st, plan, manifest = _source(request_id)
        attempts = _attempts(base)
        attempt = _safe(recovery_path)
        if attempt != base / 'recovery' / 'attempt-001' or attempts != [attempt]:
            raise RecoveryError('invalid_recovery_path')
        data = _json(attempt / 'repair.json')
        if (data.get('version') != 1 or data.get('recipe_version') != 1
                or data.get('status') != 'prepared' or data.get('allowed_type') != 'context_packaging'
                or data.get('request_id') != request_id or data.get('request_sha256') != card['sha256']
                or data.get('source_manifest') != manifest or data.get('research_plan_sha256') != plan['sha256']
                or data.get('context_failure') != 'packet_too_large'
                or data.get('launch_authorized') is not False or data.get('critic_required') is not True):
            raise RecoveryError('invalid_repair_journal')
        current_context = intake.context_hashes(card['spec'])
        if data.get('current_context_sha256') != current_context:
            raise RecoveryError('current_context_changed')
        expected = copy.deepcopy(st)
        expected.update(phase='PLAN', request_replan_pending=True, needs_human=None)
        expected.pop('context_failure')
        if _json(attempt / 'STATE.json') != expected:
            raise RecoveryError('recovery_state_changed')
        names = ['goals.yaml', 'night_plan.yaml', 'snapshot_before.json']
        names += sorted(n for n in manifest if re.fullmatch(r'research-plan-\d{2}\.json', n))
        prepared = data.get('prepared_files')
        if not isinstance(prepared, dict) or set(prepared) != set(names + ['STATE.json']):
            raise RecoveryError('invalid_repair_journal')
        for name in names + ['STATE.json']:
            if _hash(attempt / name) != prepared[name] or (name != 'STATE.json' and prepared[name] != manifest[name]):
                raise RecoveryError('prepared_workspace_changed')
        if _safe(attempt / 'night_plan.approval.json').exists():
            raise RecoveryError('unexpected_approval')
        if {p.name for p in attempt.iterdir()} != set(names + ['STATE.json', 'repair.json']):
            raise RecoveryError('unexpected_workspace_entry')
        return {'eligible': True, 'request_id': request_id, 'attempts_used': len(attempts),
                'attempts_remaining': 0, 'source_manifest': manifest, 'recipe_version': 1,
                'research_plan_sha256': plan['sha256'], 'request_sha256': card['sha256'],
                'current_context_sha256': current_context, 'source_run': str(run),
                'launch_authorized': False, 'critic_required': True}
    except RecoveryError:
        raise
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        raise RecoveryError('invalid_source') from None


def prepare_resume(request_id):
    """Create a bounded, inert workspace; repeat is idempotent for same source."""
    try:
        base, run, card, st, plan, manifest = _source(request_id)
        current_context = intake.context_hashes(card['spec'])
        attempts = _attempts(base)
        if len(attempts) == 1 and attempts[0].name == 'attempt-001' and (attempts[0] / 'repair.json').is_file():
            inspect_resume(request_id, attempts[0])
            return attempts[0]
        # Only one attempt is implemented until an attempt-to-attempt state chain
        # can retain cumulative budget and all counters. Failed directories count.
        if attempts:
            raise RecoveryError('attempt_limit')
        recovery = _safe(base / 'recovery')
        recovery.mkdir(exist_ok=True)
        # Atomic allocation: a failed or interrupted allocation consumes a slot.
        number = 1
        attempt = _safe(recovery / f'attempt-{number:03d}')
        attempt.mkdir(exist_ok=False)
        resumed = copy.deepcopy(st)
        resumed['phase'] = 'PLAN'
        resumed['request_replan_pending'] = True
        resumed['needs_human'] = None
        failure = resumed.pop('context_failure')
        files = ['goals.yaml', 'night_plan.yaml', 'snapshot_before.json']
        files += sorted(name for name in manifest if re.fullmatch(r'research-plan-\d{2}\.json', name))
        for name in files:
            data = _safe(run / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != manifest[name]:
                raise RecoveryError('source_changed')
            with (attempt / name).open('xb') as f:
                f.write(data)
        with (attempt / 'STATE.json').open('x', encoding='utf-8') as f:
            json.dump(resumed, f, ensure_ascii=False, indent=2, allow_nan=False)
        prepared = {name: _hash(attempt / name) for name in files + ['STATE.json']}
        if _manifest(run) != manifest:
            raise RecoveryError('source_changed')
        if intake.context_hashes(card['spec']) != current_context or intake.scope_step(card['spec']['closes']) != card['scope_quote']:
            raise RecoveryError('current_context_changed')
        journal = {'version': 1, 'recipe_version': 1, 'status': 'prepared', 'allowed_type': 'context_packaging',
                   'request_id': request_id, 'request_sha256': card['sha256'],
                   'context_failure': failure, 'research_plan_sha256': plan['sha256'],
                   'current_context_sha256': current_context,
                   'source_manifest': manifest, 'prepared_files': prepared,
                   'launch_authorized': False, 'critic_required': True}
        with (attempt / 'repair.json').open('x', encoding='utf-8') as f:
            json.dump(journal, f, ensure_ascii=False, indent=2)
        return attempt
    except RecoveryError:
        raise
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        raise RecoveryError('prepare_failed') from None


def main(argv=None):
    parser = argparse.ArgumentParser(description='Offline request recovery preparation; no launch')
    parser.add_argument('command', choices=('prepare', 'check'))
    parser.add_argument('request_id')
    parser.add_argument('recovery_path', nargs='?')
    args = parser.parse_args(argv)
    try:
        if (args.command == 'check') != bool(args.recovery_path):
            raise RecoveryError('invalid_arguments')
        result = prepare_resume(args.request_id) if args.command == 'prepare' else inspect_resume(args.request_id, args.recovery_path)
        print(json.dumps(str(result) if isinstance(result, Path) else result, ensure_ascii=False))
        return 0
    except RecoveryError as exc:
        print(json.dumps({'error': exc.code}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
