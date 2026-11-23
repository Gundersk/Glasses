"""Managed OpenCode V2 adapter for one explicitly authorized primary mentor.

Routes and schemas are pinned to the installed /openapi.json snapshot16.11.2026.
No direct model API, credential file access, auto-permission approval or scheduler.
"""
import argparse
import json
import math
import os
from pathlib import Path
import re
import time
from urllib.parse import urlencode

from autonomy.opencode_provider import _request
from autonomy.providers import ProviderError
from autonomy.request_supervisor import _alive, lease
from .controller import Controller, atomic_json
from .observe import REQUEST_ID, observe_request


def _price_is_zero(cost):
    return (isinstance(cost, list) and bool(cost) and all(isinstance(row, dict)
            and all(type(row.get(k)) in (int, float) and row[k] == 0 for k in ('input', 'output'))
            and isinstance(row.get('cache'), dict)
            and all(type(row['cache'].get(k)) in (int, float) and row['cache'][k] == 0 for k in ('read', 'write'))
            for row in cost))


def _quota(error, now):
    text = str(error.get('message', '')) + ' ' + str(error.get('type', ''))
    text = text.casefold()
    if not any(word in text for word in ('usage_limit', 'usage limit', 'quota', '5-hour', 'weekly limit')):
        return None
    result = {'status': 'quota', 'weekly': 'week' in text}
    delay = error.get('retryAfterMs')
    if type(delay) in (int, float) and math.isfinite(delay) and 0 <= delay <= 7 * 86400 * 1000:
        result['retry_at'] = now + delay / 1000 + 60
    return result


class MentorAdapter:
    def __init__(self, root, runtime, request=_request, clock=time.time, alive=_alive):
        self.root, self.runtime = Path(root).resolve(), Path(runtime).resolve()
        self.request, self.clock, self.alive = request, clock, alive
        self.path = self.runtime / 'adapter.json'
        self.state = json.loads(self.path.read_text(encoding='utf-8')) if self.path.exists() else {}

    def save(self):
        atomic_json(self.path, self.state)

    def _model_guard(self):
        cfg = json.loads((self.root / 'opencode.json').read_text(encoding='utf-8'))
        ref = cfg['agents']['mentor']['model']
        provider, rest = ref.split('/', 1)
        model, _, variant = rest.partition('#')
        frontmatter = (self.root / '.opencode/agents/mentor.md').read_text(encoding='utf-8').split('---', 2)[1]
        import yaml
        if yaml.safe_load(frontmatter).get('model') != ref:
            raise ValueError('mentor model config layers disagree')
        catalog = self.request('GET', '/api/model?' + urlencode({'location[directory]': str(self.root)}))
        entry = next((m for m in catalog['data'] if m.get('providerID') == provider and m.get('id') == model), None)
        if not entry or entry.get('enabled') is not True or not _price_is_zero(entry.get('cost')):
            raise ValueError('unverified or API-priced mentor model')
        return {'providerID': provider, 'id': model, **({'variant': variant} if variant else {})}

    def _worker_guard(self):
        # The shared worker lease closes the check/dispatch race. Once held,
        # terminal STATE is checked again without mistaking our own PID for a worker.
        if (self.runtime / 'STOP').exists():
            raise ValueError('STOP before dispatch')
        ws = self.root / 'autonomy/workspace/requests' / REQUEST_ID / 'recovery-collection/attempt-001'
        state = json.loads((ws / 'STATE.json').read_text(encoding='utf-8'))
        if state.get('phase') not in ('DONE', 'FAILED'):
            raise ValueError('request worker is not terminal')

    def start(self, prompt):
        if self.state:
            raise ValueError('adapter already allocated; do not reset controller')
        model = self._model_guard()
        base = self.root / 'autonomy/workspace/requests' / REQUEST_ID
        with lease(base / 'supervisor'):
            self._worker_guard()
            self.state = {'phase': 'creating', 'model': model, 'prompt': prompt}
            self.save()
            data = self.request('POST', '/api/session', {
                'title': 'authorized mission v8: primary mentor recovery', 'agent': 'mentor',
                'location': {'directory': str(self.root)}, 'model': model,
                'metadata': {'mission': REQUEST_ID, 'controller': 'mission_watchdog_v1'},
            })['data']
            session = data.get('id')
            if (not isinstance(session, str) or not re.fullmatch(r'ses[A-Za-z0-9_-]+', session)
                    or data.get('agent') != 'mentor' or data.get('model') != model or data.get('cost', 0) != 0):
                raise ValueError('created session did not bind configured mentor')
            self.state.update(session_id=session, phase='created')
            self.save()
            return session  # Persisted by Controller BEFORE any model prompt.

    def _post(self, session, prompt):
        self._model_guard()
        info = self.request('GET', f'/api/session/{session}')['data']
        if info.get('model') != self.state['model'] or info.get('agent') != 'mentor':
            raise ValueError('session agent or model changed')
        times = info.get('time', {})
        if times.get('busy', 0) > times.get('idle', 0):
            return {'status': 'busy'}
        if info.get('cost', 0) != 0:
            raise ValueError('unexpected mentor session cost')
        base = self.root / 'autonomy/workspace/requests' / REQUEST_ID
        with lease(base / 'supervisor'):
            self._worker_guard()
            self.state['phase'] = 'dispatching'
            self.save()
            tail = ('\nЭто основная agent=mentor сессия, не субагент дешёвого assistant. '
                    f'В mission-result.json обязательно session_id="{session}". '
                    'Не запускай второй controller/worker; сначала проверь STATUS и DELIVERY.')
            try:
                data = self.request('POST', f'/api/session/{session}/prompt', {
                    'text': prompt + tail, 'delivery': 'queue', 'resume': True,
                    'metadata': {'mission': REQUEST_ID},
                })['data']
            except ProviderError as error:
                if error.kind == 'quota':
                    self.state['phase'] = 'quota'
                    self.save()
                    return {'status': 'quota', 'weekly': bool(getattr(error, 'weekly', False)),
                            **({'retry_at': error.retry_at} if getattr(error, 'retry_at', None) else {})}
                # Unknown transport may have queued a prompt: never replay blindly.
                raise
            created = data.get('time', {}).get('created')
            if data.get('sessionID') != session or type(created) not in (int, float) or not math.isfinite(created):
                raise ValueError('invalid prompt acknowledgement')
            self.state.update(phase='sent', message_id=data.get('id'), posted_created=created)
            self.save()
        return {'status': 'busy'}

    def status(self, session):
        if session != self.state.get('session_id'):
            raise ValueError('unexpected session')
        if self.state['phase'] == 'created':
            return self._post(session, self.state['prompt'])
        if self.state['phase'] not in ('sent', 'quota', 'idle'):
            raise ValueError('uncertain dispatch; no automatic replay')
        info = self.request('GET', f'/api/session/{session}')['data']
        if (info.get('model') != self.state['model'] or info.get('agent') != 'mentor'
                or info.get('cost', 0) != 0):
            raise ValueError('session model, agent or cost changed')
        times = info.get('time', {})
        messages = self.request('GET', f'/api/session/{session}/message?limit=40&order=desc')['data']
        threshold = self.state.get('posted_created')
        if type(threshold) not in (int, float):
            raise ValueError('missing acknowledged prompt fence')
        recent = [m for m in messages if type(m.get('time', {}).get('created')) in (int, float)
                  and m['time']['created'] >= threshold and m.get('type') in ('assistant', 'idle')]
        if times.get('busy', 0) > times.get('idle', 0):
            return {'status': 'busy'}  # Server retries / tools may still be running.
        if not recent:
            return {'status': 'busy'}  # An older idle is not this prompt's completion.
        idle = next((m for m in recent if m.get('type') == 'idle'), None)
        if not idle:
            return {'status': 'busy'}
        if idle.get('outcome') not in ('succeeded', 'failed', 'interrupted'):
            raise ValueError('invalid session idle outcome')
        latest_error = (idle.get('error') or next((m.get('error') for m in recent
                        if isinstance(m.get('error'), dict)), None)) if idle['outcome'] != 'succeeded' else None
        if latest_error:
            quota = _quota(latest_error, self.clock())
            if quota:
                self.state['phase'] = 'quota'; self.save()
                return quota
        self.state['phase'] = 'idle'; self.save()
        result_path = self.runtime / 'mission-result.json'
        if result_path.exists():
            result = json.loads(result_path.read_text(encoding='utf-8'))
            if result.get('session_id') == session and result.get('status') in ('resource_blocked', 'complete'):
                return {'status': 'complete'}  # observe() independently validates outcome.
        return {'status': 'needs_continuation'}

    def resume(self, session, prompt):
        if session != self.state.get('session_id'):
            raise ValueError('cannot resume a different session')
        return self._post(session, prompt)

    def stop(self, session):
        if session != self.state.get('session_id'):
            raise ValueError('cannot interrupt another session')
        self.request('POST', f'/api/session/{session}/interrupt')
        self.state['phase'] = 'stopped'
        self.save()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default=str(Path(__file__).resolve().parents[2]))
    args = parser.parse_args()
    root = Path(args.root).resolve()
    runtime = root / 'experiments/mission_watchdog/runtime'
    runtime.mkdir(parents=True, exist_ok=True)
    with lease(runtime):
        previous = runtime / 'error.json'
        if previous.exists():
            archive = runtime / 'errors'
            archive.mkdir(exist_ok=True)
            (archive / (str(time.time_ns()) + '.json')).write_bytes(previous.read_bytes())
        controller = Controller(runtime / 'controller.json', runtime / 'STOP')
        adapter = MentorAdapter(root, runtime)
        def observe():
            return observe_request(root, _alive, runtime / 'mission-result.json', controller.state.get('session_id'))
        try:
            result = controller.run(adapter, observe)
        except Exception as error:
            (runtime / 'error.json').write_text(json.dumps({'error_class': type(error).__name__,
                'phase': controller.state.get('phase'), 'session_id': controller.state.get('session_id'),
                'adapter_phase': adapter.state.get('phase'),
                'error_kind': error.kind if isinstance(error, ProviderError) else type(error).__name__,
                'errno': getattr(error, 'errno', None), 'winerror': getattr(error, 'winerror', None),
                'outcome': 'unresolved; no blind replay'}), encoding='utf-8')
            return 1
        print(json.dumps(result, ensure_ascii=False))
        return 0 if result.get('reason') == 'accepted complete' else 2


if __name__ == '__main__':
    raise SystemExit(main())
