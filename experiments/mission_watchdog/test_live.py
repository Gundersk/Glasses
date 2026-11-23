import json
from pathlib import Path
import tempfile
import unittest

from autonomy.providers import ProviderError
from experiments.mission_watchdog.live import MentorAdapter, _price_is_zero
from experiments.mission_watchdog.observe import REQUEST_ID


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve(); self.runtime = self.root / 'runtime'
        (self.root / '.opencode/agents').mkdir(parents=True)
        (self.root / 'opencode.json').write_text(json.dumps({'agents': {'mentor': {'model': 'subscription/model#high'}}}))
        (self.root / '.opencode/agents/mentor.md').write_text('---\nmodel: subscription/model#high\n---\nMentor')
        ws = self.root / 'autonomy/workspace/requests' / REQUEST_ID / 'recovery-collection/attempt-001'
        ws.mkdir(parents=True); (ws / 'STATE.json').write_text('{"phase":"DONE"}')
        self.calls = []; self.sid = 'ses_test123'
        self.model = {'providerID': 'subscription', 'id': 'model', 'variant': 'high'}
        self.info = {'id': self.sid, 'agent': 'mentor', 'model': self.model, 'cost': 0, 'time': {'created': 1}}
        self.messages = []; self.price = [{'input': 0, 'output': 0, 'cache': {'read': 0, 'write': 0}}]; self.post_error = None
        self.a = MentorAdapter(self.root, self.runtime, self.request, clock=lambda: 1000)

    def request(self, method, route, payload=None, **_):
        self.calls.append((method, route, payload))
        if route.startswith('/api/model?'):
            return {'data': [{'providerID': 'subscription', 'id': 'model', 'enabled': True, 'cost': self.price}]}
        if route == '/api/session' or route == '/api/session/' + self.sid:
            return {'data': self.info}
        if route.endswith('/prompt'):
            if self.post_error: raise self.post_error
            return {'data': {'id': 'msg1', 'sessionID': self.sid, 'time': {'created': 100}}}
        if '/message?' in route: return {'data': self.messages}
        if route.endswith('/interrupt'): return {}
        raise AssertionError(route)

    def start_and_post(self):
        self.a.start('authorized mission')
        self.assertEqual(self.a.status(self.sid), {'status': 'busy'})

    def idle(self, outcome='succeeded', error=None):
        self.info['time'].update(busy=101, idle=120)
        self.messages = [{'type': 'idle', 'time': {'created': 120}, 'outcome': outcome,
                          **({'error': error} if error else {})}]

    def test_start_creates_only_until_controller_has_session(self):
        self.assertEqual(self.a.start('mission'), self.sid)
        self.assertFalse(any(route.endswith('/prompt') for _, route, _ in self.calls))
        self.assertEqual(self.a.state['phase'], 'created')
        payload = next(p for method, route, p in self.calls if method == 'POST' and route == '/api/session')
        self.assertEqual(payload['agent'], 'mentor'); self.assertNotIn('permissions', payload)

    def test_first_status_queues_real_primary_prompt(self):
        self.start_and_post()
        payload = next(p for method, route, p in self.calls if route.endswith('/prompt'))
        self.assertTrue(payload['resume']); self.assertEqual(payload['delivery'], 'queue')
        self.assertIn(self.sid, payload['text'])

    def test_api_pricing_not_allowed(self):
        self.price = [{'input': 1, 'output': 0, 'cache': {'read': 0, 'write': 0}}]
        with self.assertRaises(ValueError): self.a.start('mission')
        self.assertFalse(any(method == 'POST' for method, _, _ in self.calls))

    def test_zero_pricing_metadata_supported(self):
        self.assertTrue(_price_is_zero([{'input': 0, 'output': 0, 'cache': {'read': 0, 'write': 0}}]))
        self.assertFalse(_price_is_zero([{'input': True, 'output': 0, 'cache': {'read': 0, 'write': 0}}]))

    def test_unknown_pricing_denies_dispatch(self):
        for price in (None, [], [{}]):
            self.assertFalse(_price_is_zero(price))
        self.price = None
        with self.assertRaises(ValueError): self.a.start('mission')
        self.assertFalse(any(m == 'POST' for m, _, _ in self.calls))

    def test_missing_cost_field_denies_dispatch(self):
        original = self.request
        def api(method, route, payload=None, **kw):
            result = original(method, route, payload, **kw)
            if route.startswith('/api/model?'):
                result['data'][0].pop('cost')
            return result
        self.a.request = api
        with self.assertRaises(ValueError): self.a.start('mission')
        self.assertFalse(any(m == 'POST' for m, _, _ in self.calls))

    def test_stop_created_by_pre_dispatch_get_prevents_prompt(self):
        self.a.start('mission')
        original = self.request
        def api(method, route, payload=None, **kw):
            result = original(method, route, payload, **kw)
            if method == 'GET' and route == '/api/session/' + self.sid:
                (self.runtime / 'STOP').touch()
            return result
        self.a.request = api
        with self.assertRaises(ValueError): self.a.status(self.sid)
        self.assertFalse(any(r.endswith('/prompt') for _, r, _ in self.calls))

    def test_native_quota_is_typed_and_resumes_same_session(self):
        self.start_and_post()
        self.idle('failed', {'type': 'provider', 'message': 'subscription_sharing_usage_limit_exceeded', 'retryAfterMs': 500000})
        self.assertEqual(self.a.status(self.sid), {'status': 'quota', 'weekly': False, 'retry_at': 1560})
        self.assertEqual(self.a.resume(self.sid, 'continue'), {'status': 'busy'})
        posts = [r for m, r, _ in self.calls if m == 'POST' and r.endswith('/prompt')]
        self.assertEqual(posts, [f'/api/session/{self.sid}/prompt'] * 2)

    def test_old_idle_is_not_new_prompt_completion(self):
        self.start_and_post(); self.idle()
        self.messages[0]['time']['created'] = 90
        self.assertEqual(self.a.status(self.sid), {'status': 'busy'})

    def test_server_busy_prevents_duplicate_resume(self):
        self.start_and_post()
        self.info['time'].update(busy=200, idle=100)
        before = sum(r.endswith('/prompt') for _, r, _ in self.calls)
        self.assertEqual(self.a.resume(self.sid, 'again'), {'status': 'busy'})
        self.assertEqual(sum(r.endswith('/prompt') for _, r, _ in self.calls), before)

    def test_unknown_transport_stays_uncertain_not_replayed(self):
        self.a.start('mission'); self.post_error = ProviderError('transport', 'provider')
        with self.assertRaises(ProviderError): self.a.status(self.sid)
        restored = MentorAdapter(self.root, self.runtime, self.request)
        with self.assertRaises(ValueError): restored.status(self.sid)
        self.assertEqual(sum(r.endswith('/prompt') for _, r, _ in self.calls), 1)

    def test_success_does_not_inherit_old_quota_error(self):
        self.start_and_post(); self.idle()
        self.messages.append({'type': 'assistant', 'time': {'created': 110},
                              'error': {'type': 'quota', 'message': 'usage_limit'}})
        self.assertEqual(self.a.status(self.sid), {'status': 'needs_continuation'})

    def test_step_limit_without_result_requests_continuation_not_complete(self):
        self.start_and_post(); self.idle()
        self.assertEqual(self.a.status(self.sid), {'status': 'needs_continuation'})

    def test_model_result_is_not_itself_mission_acceptance(self):
        self.start_and_post(); self.idle()
        (self.runtime / 'mission-result.json').write_text(json.dumps({'session_id': self.sid, 'status': 'resource_blocked'}))
        self.assertEqual(self.a.status(self.sid), {'status': 'complete'})  # observe independently rejects false mission COMPLETE.

    def test_changed_session_agent_or_cost_blocks(self):
        self.start_and_post(); self.idle(); self.info['cost'] = .1
        with self.assertRaises(ValueError): self.a.status(self.sid)

    def test_stop_interrupts_only_own_session(self):
        self.a.start('mission')
        self.a.stop(self.sid)
        self.assertIn(('POST', f'/api/session/{self.sid}/interrupt', None), self.calls)
        with self.assertRaises(ValueError): self.a.stop('other')

    def test_native_quota_through_controller_waits_five_hours_then_resumes(self):
        from experiments.mission_watchdog.controller import Controller, QUOTA_WAIT
        now = [1000.0]; posts = []
        original = self.request
        def api(method, route, payload=None, **kw):
            result = original(method, route, payload, **kw)
            if method == 'POST' and route.endswith('/prompt'):
                posts.append(now[0])
                self.idle('failed', {'type': 'provider', 'message': 'subscription_sharing_usage_limit_exceeded'})
            return result
        adapter = MentorAdapter(self.root, self.runtime, api, clock=lambda: now[0])
        controller = Controller(self.runtime / 'controller.json', self.runtime / 'STOP',
                                clock=lambda: now[0], sleep=lambda seconds: now.__setitem__(0, now[0] + seconds))
        def observe():
            state = {'worker_alive': False, 'lifecycle': 'partial', 'facts_sha': 'same-accepted-partial'}
            if len(posts) == 2:
                state['hard_stop'] = 'author cap exhausted; unresolved'
            return state
        result = controller.run(adapter, observe)
        self.assertGreaterEqual(posts[1] - posts[0], QUOTA_WAIT)
        self.assertEqual(controller.state['session_id'], self.sid)
        self.assertEqual(controller.state['attempts'], 1)
        self.assertEqual(sum(m == 'POST' and r == '/api/session' for m, r, _ in self.calls), 1)
        self.assertNotEqual(result['reason'], 'accepted complete')


if __name__ == '__main__': unittest.main()
