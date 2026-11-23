"""One bounded resume of a stopped typed collection; no implicit execution."""
import contextlib
import copy
import hashlib
import json
import os
from pathlib import Path
import yaml

from . import evidence, intake, paths, request_research, runner

FAILURE = 'unclassified primary failure; paid alternative not called'


def _safe(fp):
    p = Path(fp).absolute()
    if not p.is_relative_to(paths.PROJECT_ROOT.resolve()):
        raise ValueError('unsafe recovery path')
    current = paths.PROJECT_ROOT.resolve()
    for part in p.relative_to(current).parts:
        current /= part
        if current.is_symlink() or current.resolve() != current:
            raise ValueError('unsafe recovery path')
    return p


def _sha(fp):
    return hashlib.sha256(_safe(fp).read_bytes()).hexdigest()


def _manifest(run):
    return {p.relative_to(run).as_posix(): _sha(p) for p in sorted(run.rglob('*'))
            if p.is_file()}


def prepare(request_id):
    """Freeze a precise failure and seed a fresh workspace; never execute it."""
    card = intake.load(request_id, require_current=False)
    base = _safe(intake.root(request_id))
    run = _safe(base / 'run')
    st = json.loads((run / 'STATE.json').read_text(encoding='utf-8'))
    if (st.get('phase') != 'DONE' or st.get('task') is not None
            or st.get('needs_human') != 'ответ не создаётся: сбор источников не принят'
            or st.get('request_answer_attempts', 0) != 0
            or intake.scope_step(card['spec']['closes']) != card['scope_quote']):
        raise ValueError('unsupported collection failure')
    collect = next(t for t in st['tasks'] if t['id'] == 'collect-sources')
    answer = next(t for t in st['tasks'] if t['id'] == 'answer-mentor')
    if collect.get('status') != 'failed' or answer.get('status') != 'pending':
        raise ValueError('unsupported task states')
    if any((intake.output_dir(card) / n).exists() for n in ('response.md', 'claims.json', 'decision.json')):
        raise ValueError('response already exists')
    if (any(p.name.startswith('sources-') and p.name.split('-', 1)[1].split('.', 1)[0].isdigit()
            and int(p.name.split('-', 1)[1].split('.', 1)[0]) >= 2 for p in base.iterdir())
            or request_research.pending_update(card).exists()):
        raise ValueError('unexpected subsequent collection or plan update')
    commands = collect.get('commands', [])
    plan_doc = yaml.safe_load((run / 'night_plan.yaml').read_text(encoding='utf-8'))
    approval = json.loads(_safe(run / 'night_plan.approval.json').read_text(encoding='utf-8'))
    if (not isinstance(plan_doc, list) or len(st['tasks']) != 2
            or runner._plan_sha256(plan_doc) != runner._plan_sha256(st['tasks'])
            or approval.get('version') != runner.APPROVAL_VERSION or approval.get('mock') is not False
            or approval.get('raw_ok') is not True or approval.get('verdict') != 'approve'
            or approval.get('sha256') != runner._plan_sha256(plan_doc)
            or len(commands) < 2 or st.get('request_sources_attempted') != 2
            or not any(c.get('research_collection') == request_id for c in collect['acceptance'])):
        raise ValueError('unsupported command failure or counters')
    matches = []
    for candidate in (run / 'evidence').glob('*/receipt.json'):
        rec = json.loads(_safe(candidate).read_text(encoding='utf-8'))
        items = rec.get('commands', [])
        if (rec.get('version') == 2 and rec.get('task_id') == collect['id']
                and rec.get('mock') is False and rec.get('plan_sha256') == runner._plan_sha256([collect])
                and rec.get('execution') == 'approved_commands' and len(items) == 2
                and [c.get('returncode') for c in items] == [0, 1]
                and all(c.get('status') == 'completed' and c.get('command_sha256') == evidence.command_sha256(commands[i])
                        for i, c in enumerate(items))):
            matches.append((candidate, rec))
    if len(matches) != 1:
        raise ValueError('partial receipt not unique')
    receipt_path, rec = matches[0]
    for i, command in enumerate(rec['commands']):
        for key in ('stdout', 'stderr'):
            item = command[key]
            expected = _safe(receipt_path.parent / f'command-{i:03d}.{key}.txt')
            recorded = item.get('path')
            if (not isinstance(recorded, str) or _safe(paths.PROJECT_ROOT / recorded) != expected
                    or item != evidence.fingerprint(recorded)):
                raise ValueError('command log fingerprint mismatch')
    source_names = [intake.rel(base / name) for name in ('sources-0.md', 'sources-0.md.json')]
    after = rec.get('outputs_after', [])
    before = rec.get('outputs_before', [])
    if (sorted(p['path'] for p in after) != evidence.outputs(collect)
            or sorted(p['path'] for p in before) != evidence.outputs(collect)):
        raise ValueError('partial receipt output schema mismatch')
    for name in source_names:
        _safe(paths.PROJECT_ROOT / name)
        saved = next(p for p in after if p['path'] == name)
        previous = next(p for p in before if p['path'] == name)
        if saved.get('status') != 'file' or saved != evidence.fingerprint(name) or saved == previous:
            raise ValueError('source fingerprint mismatch')
    stderr = receipt_path.parent / 'command-001.stderr.txt'
    if FAILURE not in stderr.read_text(encoding='utf-8'):
        raise ValueError('failure signature not in immutable stderr')
    trace = base / 'sources-1.md.retrieval.jsonl'
    events = [json.loads(line) for line in trace.read_text(encoding='utf-8').splitlines()]
    reads = [e for e in events if e.get('provider') == 'tinyfish' and e.get('operation') == 'read'
             and e.get('outcome') == 'incomplete']
    if (not reads or any(e.get('provider') == 'valyu' and e.get('outcome') == 'started' for e in events)
            or not reads[-1].get('error_codes')
            or any(c != 'page_not_found' for c in reads[-1]['error_codes'])):
        raise ValueError('only page_not_found without paid attempt is recoverable')
    plan = request_research.read_plan(card)
    first = json.loads((base / 'sources-0.md.json').read_text(encoding='utf-8'))
    if first.get('query') != plan['queries'][0] or not first.get('sources'):
        raise ValueError('successful first source does not match plan')
    from .source_outcomes import inspect_document
    if inspect_document(first)['read_pages'] < 1:
        raise ValueError('successful first source has no pages')
    folder = _safe(base / 'recovery-collection' / 'attempt-001')
    if folder.parent.exists():
        raise ValueError('collection recovery attempt already allocated')
    journal_path = folder / 'recovery.json'
    original_manifest = _manifest(run)
    original_context = intake.context_hashes(card['spec'])
    files = {'goals.yaml': run / 'goals.yaml', 'snapshot_before.json': run / 'snapshot_before.json',
             'night_plan.yaml': run / 'night_plan.yaml', 'STATE.json': run / 'STATE.json'}
    for planfile in request_research.plan_files(card):
        files[planfile.name] = planfile
    external = {p.relative_to(base).as_posix(): _sha(p) for p in
                (base / 'sources-0.md', base / 'sources-0.md.json',
                 base / 'sources-0.md.retrieval.jsonl', trace)}
    folder.mkdir(parents=True, exist_ok=False)
    try:
        for name, source in files.items():
            (folder / name).write_bytes(_safe(source).read_bytes())
        resumed = copy.deepcopy(st)
        resumed.update(phase='PLAN', request_replan_pending=True, needs_human=None, task=None,
                       collection_recovery=True)
        resumed['tasks'] = copy.deepcopy(st['tasks'])
        for task in resumed['tasks']:
            task['status'] = 'pending'
        target = next(t for t in resumed['tasks'] if t['id'] == 'collect-sources')
        target.pop('receipt', None)
        target['commands'] = target['commands'][1:]
        target['inputs'] = list(dict.fromkeys(target['inputs'] + source_names))
        target['acceptance'] = [c for c in target['acceptance'] if c.get('file_exists') not in source_names]
        (folder / 'STATE.json').write_text(json.dumps(resumed, ensure_ascii=False, indent=2), encoding='utf-8')
        (folder / 'night_plan.yaml').write_text(yaml.safe_dump(resumed['tasks'], allow_unicode=True, sort_keys=False), encoding='utf-8')
        journal = {'version': 1, 'allowed_type': 'collection_failure_v1', 'request_id': request_id,
                   'request_sha256': card['sha256'], 'source_run': intake.rel(run),
                   'source_manifest': original_manifest, 'external_sources': external,
                   'current_context_sha256': original_context, 'research_plan_sha256': plan['sha256'],
                   'completed_commands': 1, 'launch_authorized': False,
                   'prepared_files': {name: _sha(folder / name) for name in list(files) + ['STATE.json']},
                   'original_receipt': str(receipt_path.relative_to(paths.PROJECT_ROOT)).replace('\\', '/')}
        journal_path.write_text(json.dumps(journal, ensure_ascii=False, indent=2), encoding='utf-8')
        return folder
    except Exception:
        # Allocation is consumed even when preparation fails: never silently
        # allocate another budget/receipt namespace.
        raise


def time_now():
    import time
    return time.time()


def inspect(request_id, folder):
    folder = _safe(folder)
    base = _safe(intake.root(request_id))
    run = _safe(base / 'run')
    card = intake.load(request_id, require_current=False)
    journal = json.loads((folder / 'recovery.json').read_text(encoding='utf-8'))
    expected = base / 'recovery-collection' / 'attempt-001'
    if (folder != expected or journal.get('version') != 1
            or journal.get('allowed_type') != 'collection_failure_v1'
            or journal.get('request_id') != request_id
            or journal.get('request_sha256') != card['sha256']
            or journal.get('source_run') != intake.rel(run)
            or journal.get('source_manifest') != _manifest(run)
            or journal.get('launch_authorized') is not False
            or journal.get('completed_commands') != 1
            or journal.get('research_plan_sha256') != request_research.read_plan(card)['sha256']
            or journal.get('current_context_sha256') != intake.context_hashes(card['spec'])):
        raise ValueError('recovery origin, plan or context changed')
    if intake.scope_step(card['spec']['closes']) != card['scope_quote']:
        raise ValueError('scope changed')
    if set(journal['external_sources']) != {'sources-0.md', 'sources-0.md.json',
                                            'sources-0.md.retrieval.jsonl', 'sources-1.md.retrieval.jsonl'}:
        raise ValueError('invalid external source manifest')
    receipt = journal.get('original_receipt')
    if not isinstance(receipt, str) or Path(receipt).is_absolute():
        raise ValueError('invalid original receipt path')
    receipt_path = _safe(paths.PROJECT_ROOT / receipt)
    if (receipt_path.parent.parent != run / 'evidence' or receipt_path.name != 'receipt.json'
            or receipt_path.relative_to(run).as_posix() not in journal['source_manifest']):
        raise ValueError('invalid original receipt path')
    for name, sha in journal['external_sources'].items():
        if _sha(base / name) != sha:
            raise ValueError('saved source changed')
    names = {'goals.yaml', 'snapshot_before.json', 'night_plan.yaml', 'STATE.json'}
    names.update(p.name for p in request_research.plan_files(card))
    if set(journal['prepared_files']) != names:
        raise ValueError('invalid prepared file manifest')
    expected_files = names | {'recovery.json'}
    if {p.name for p in folder.iterdir()} != expected_files:
        raise ValueError('unexpected recovery entry')
    for name in names:
        if _sha(folder / name) != journal['prepared_files'][name]:
            raise ValueError('prepared state changed')
    st = json.loads((folder / 'STATE.json').read_text(encoding='utf-8'))
    original = json.loads((run / 'STATE.json').read_text(encoding='utf-8'))
    expected_state = copy.deepcopy(original)
    expected_state.update(phase='PLAN', request_replan_pending=True, needs_human=None, task=None,
                          collection_recovery=True)
    for task in expected_state['tasks']:
        task['status'] = 'pending'
    target = next(t for t in expected_state['tasks'] if t['id'] == 'collect-sources')
    target.pop('receipt', None)
    target['commands'] = target['commands'][1:]
    source_names = [intake.rel(base / name) for name in ('sources-0.md', 'sources-0.md.json')]
    target['inputs'] = list(dict.fromkeys(target['inputs'] + source_names))
    target['acceptance'] = [c for c in target['acceptance'] if c.get('file_exists') not in source_names]
    if (st != expected_state or yaml.safe_load((folder / 'night_plan.yaml').read_text(encoding='utf-8')) != st['tasks']
            or st.get('phase') != 'PLAN' or st.get('task') is not None
            or any(t.get('status') != 'pending' for t in st['tasks'])
            or (folder / 'night_plan.approval.json').exists()):
        raise ValueError('invalid recovery task state')
    return {'card': card, 'base': folder, 'source_run': str(run),
            'current_context_sha256': journal['current_context_sha256'],
            'recover_collector_hint': ('Source 0 is an unchanged input, not scientifically accepted; '
                                       'no network rerun of command 0. Remaining commands require '
                                       'fresh outputs and receipts and normal scientific review.')}


@contextlib.contextmanager
def runtime(request_id, folder):
    metadata = inspect(request_id, folder)
    with _bind(metadata) as card:
        yield card


@contextlib.contextmanager
def _bind(metadata):
    card = metadata['card']
    request_id = card['spec']['id']
    base = metadata['base']
    old = {key: getattr(paths, key) for key in ('WORKSPACE', 'STATE_FILE', 'NIGHT_LOG', 'CACHE_DIR', 'RUNS_DIR', 'TASKS_DIR', 'OUTBOX_DIR')}
    old_runner = (runner.PLAN_FILE, runner.SNAP_FILE, runner.APPROVAL_FILE, runner._ACTIVE_REQUEST,
                  getattr(runner, '_RECOVERY_SOURCE_WORKSPACE', None))
    old_goals = __import__('autonomy.goals', fromlist=['GOALS_FILE']).GOALS_FILE
    token = intake._RECOVERY_CONTEXT.set((request_id, card['sha256'], dict(metadata['current_context_sha256'])))
    goals = __import__('autonomy.goals', fromlist=['GOALS_FILE'])
    old_cache = os.environ.get('GLASSES_ACTIVE_REQUEST_CACHE')
    storage_token = request_research._STORAGE.set((request_id, base))
    try:
        intake.load(request_id)
        changes = {'WORKSPACE': base, 'STATE_FILE': base / 'STATE.json', 'NIGHT_LOG': base / 'NIGHT_LOG.md',
                   'CACHE_DIR': base / 'cache', 'RUNS_DIR': base / 'runs', 'TASKS_DIR': base / 'tasks',
                   'OUTBOX_DIR': base / 'outbox'}
        for key, value in changes.items():
            setattr(paths, key, value)
        paths.ensure_dirs()
        goals.GOALS_FILE = base / 'goals.yaml'
        runner.PLAN_FILE, runner.SNAP_FILE = base / 'night_plan.yaml', base / 'snapshot_before.json'
        runner.APPROVAL_FILE = base / 'night_plan.approval.json'
        runner._ACTIVE_REQUEST, runner._RECOVERY_SOURCE_WORKSPACE = card, None
        os.environ['GLASSES_ACTIVE_REQUEST_CACHE'] = str(base / 'cache' / 'web')
        yield card
    finally:
        for key, value in old.items():
            setattr(paths, key, value)
        (runner.PLAN_FILE, runner.SNAP_FILE, runner.APPROVAL_FILE, runner._ACTIVE_REQUEST,
         runner._RECOVERY_SOURCE_WORKSPACE) = old_runner
        goals.GOALS_FILE = old_goals
        if old_cache is None:
            os.environ.pop('GLASSES_ACTIVE_REQUEST_CACHE', None)
        else:
            os.environ['GLASSES_ACTIVE_REQUEST_CACHE'] = old_cache
        intake._RECOVERY_CONTEXT.reset(token)
        request_research._STORAGE.reset(storage_token)
