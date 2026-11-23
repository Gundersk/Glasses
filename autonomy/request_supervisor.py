"""Manually launched, single-request supervisor; not a crash-resume mechanism."""
import argparse
import contextlib
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import threading
import time

from . import collection_recovery, intake, runner


def _alive(pid):
    if pid <= 0:
        return True
    if os.name == 'nt':
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel.OpenProcess.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
        kernel.OpenProcess.restype = ctypes.c_void_p
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        handle = kernel.OpenProcess(0x1000, False, pid)
        if not handle:
            return ctypes.get_last_error() != 87  # unknown/access denied is live
        kernel.CloseHandle(handle)
        return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:
        return True
    return True


@contextlib.contextmanager
def lease(folder):
    folder.mkdir(parents=True, exist_ok=True)
    lock = folder / 'lease.json'
    reclaim = folder / 'reclaim.lock'
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            break
        except FileExistsError:
            try:
                rfd = os.open(reclaim, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            except FileExistsError:
                raise RuntimeError('lease busy') from None
            try:
                os.close(rfd)
                try:
                    pid = json.loads(lock.read_text(encoding='utf-8'))['pid']
                except (OSError, ValueError, KeyError, TypeError):
                    raise RuntimeError('unverifiable lease') from None
                if not isinstance(pid, int) or _alive(pid):
                    raise RuntimeError('lease busy')
                lock.unlink()
            finally:
                reclaim.unlink(missing_ok=True)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            json.dump({'pid': os.getpid()}, stream)
        yield
    finally:
        lock.unlink(missing_ok=True)


def _write(folder, **data):
    data['pid'] = os.getpid()
    target = folder / 'lifecycle.json'
    temp = folder / 'lifecycle.tmp'
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    os.replace(temp, target)


def wait_until(until, stopped, clock=time.time, sleep=time.sleep):
    while clock() < until:
        if stopped():
            return False
        sleep(min(15, max(0, until - clock())))
    return not stopped()


def _outcome(workspace, request_id, state):
    facts_file = workspace / 'outbox' / 'facts.json'
    report = workspace / 'outbox' / 'report.md'
    try:
        raw = facts_file.read_bytes()
        facts = json.loads(raw)
        result = facts['request_outcome']
        answer = next(t for t in state['tasks'] if t['id'] == 'answer-mentor')
        if (facts.get('request_id') != request_id or result not in ('complete', 'partial', 'blocked')
                or not report.is_file() or state['phase'] != 'DONE'):
            raise ValueError('invalid outcome')
        if result == 'complete' and answer.get('status') != 'done':
            raise ValueError('answer not accepted')
        if result == 'partial' and answer.get('status') != 'partial':
            raise ValueError('partial not accepted')
        return result, hashlib.sha256(raw).hexdigest(), str(report)
    except (OSError, ValueError, KeyError, TypeError, StopIteration):
        return 'blocked', None, None


def run_loop(request_id, workspace, supervisor, tick=runner.tick, clock=time.time, sleep=time.sleep):
    workspace, supervisor = Path(workspace), Path(supervisor)
    def stopped():
        return (supervisor / 'STOP').exists() or (workspace / 'STOP').exists()
    errors = []
    for attempt in range(3):
        state = json.loads((workspace / 'STATE.json').read_text(encoding='utf-8'))
        phase = state.get('phase')
        if phase in ('DONE', 'FAILED'):
            outcome, digest, report = _outcome(workspace, request_id, state)
            _write(supervisor, status='finished', phase=phase, outcome=outcome,
                   outcome_hash=digest, report_path=report, errors=errors)
            return outcome
        if stopped():
            _write(supervisor, status='stopped', phase=phase, outcome='blocked', errors=errors)
            return 'blocked'
        # These phases / active tasks may contain side effects not safely replayable.
        if (attempt and (phase in ('VERIFY', 'REVIEW', 'MANAGER', 'REPAIR')
                         or state.get('task') is not None
                         or any(t.get('status') in ('running', 'executing')
                                for t in state.get('tasks', [])))):
            _write(supervisor, status='blocked', phase=phase, outcome='blocked', errors=errors)
            return 'blocked'
        # A persisted wait belongs to an interrupted model call: never replay it.
        if state.get('subscription_wait'):
            _write(supervisor, status='blocked', phase=phase, outcome='blocked', errors=errors)
            return 'blocked'
        quota = state.get('subscription_blocked')
        if quota and (not isinstance(quota, dict) or quota.get('reason') != 'quota'):
            _write(supervisor, status='blocked', phase=phase, outcome='blocked', errors=errors)
            return 'blocked'
        if isinstance(quota, dict) and quota.get('reason') == 'quota':
            until = quota.get('until')
            if until is None and not quota.get('weekly'):
                until = clock() + 5 * 3600
            if not isinstance(until, (int, float)) or not math.isfinite(until):
                _write(supervisor, status='blocked', phase=phase, outcome='blocked', errors=errors)
                return 'blocked'
            if not wait_until(until, stopped, clock, sleep):
                _write(supervisor, status='stopped', phase=phase, outcome='blocked', errors=errors)
                return 'blocked'
        _write(supervisor, status='running', phase=phase, outcome=None, errors=errors)
        try:
            result = tick()
            if result not in (None, 0):
                _write(supervisor, status='blocked', phase=phase, outcome='blocked', errors=errors)
                return 'blocked'
        except Exception as exc:
            errors.append(type(exc).__name__)
            # A raised tick may have started a command/model call; no replay is safe.
            _write(supervisor, status='blocked', phase=phase, outcome='blocked', errors=errors)
            return 'blocked'
    state = json.loads((workspace / 'STATE.json').read_text(encoding='utf-8'))
    if state.get('phase') in ('DONE', 'FAILED'):
        outcome, digest, report = _outcome(workspace, request_id, state)
        _write(supervisor, status='finished', phase=state['phase'], outcome=outcome,
               outcome_hash=digest, report_path=report, errors=errors)
        return outcome
    _write(supervisor, status='blocked', phase=state.get('phase'), outcome='blocked', errors=errors)
    return 'blocked'


@contextlib.contextmanager
def relay_stop(supervisor, workspace):
    supervisor, workspace = Path(supervisor), Path(workspace)
    quit_event = threading.Event()
    def watch():
        while not quit_event.wait(.1):
            if (supervisor / 'STOP').exists():
                (workspace / 'STOP').touch()
                return
    thread = threading.Thread(target=watch, daemon=True)
    thread.start()
    try:
        yield
    finally:
        quit_event.set()
        thread.join()


def supervise(request_id, recovery):
    base = intake.root(request_id)
    collection_recovery.inspect(request_id, Path(recovery))
    supervisor = base / 'supervisor'
    with lease(supervisor):
        try:
            # runtime performs the immutable inspection before creating workspace files.
            with collection_recovery.runtime(request_id, Path(recovery)):
                with relay_stop(supervisor, recovery):
                    return run_loop(request_id, recovery, supervisor)
        except Exception as exc:
            _write(supervisor, status='blocked', phase=None, outcome='blocked',
                   errors=[type(exc).__name__])
            return 'blocked'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('id')
    parser.add_argument('--recovery', required=True)
    args = parser.parse_args()
    try:
        return 0 if supervise(args.id, args.recovery) in ('complete', 'partial') else 1
    except Exception as exc:
        print(type(exc).__name__)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
