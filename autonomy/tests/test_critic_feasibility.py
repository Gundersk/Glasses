"""Offline tests for the profile-only critic contract; no network or model calls."""
import copy
import json
import unittest

from autonomy import critic
from autonomy.tests.test_critic_search import FakeRouter, Log


def response(status="adequate", expected="complete"):
    return {"verdict": "approve", "feasibility": {
        "status": status, "expected_result": expected,
        "bottlenecks": ["coverage and limited reads"], "strategy": "state the scope",
        "checked_resources": [{"resource": r, "assessment": "check against plan"}
                              for r in sorted(critic.RESOURCES)]}}


class FeasibilityTests(unittest.TestCase):
    def setUp(self):
        self.cfg = {"research_policy": {"profile": "broad", "max_queries": 6},
                    "providers": {"p": {}, "q": {}},
                    "night": {"budget_usd_per_night": 1, "phase_timeout_minutes": 50,
                              "max_calls_per_provider": {"p": 3}, "secret": "DO_NOT_SEND"},
                    "role_limits": {"critic": {"max_tokens": 1000, "secret": "DO_NOT_SEND"}}}

    def review(self, answers, search_fn=None, cfg=None):
        rt = FakeRouter([json.dumps(a) for a in answers])
        result = critic.review(rt, {}, self.cfg if cfg is None else cfg, Log(),
                               tasks=[{"id": "broad"}], materials="context", search_fn=search_fn)
        return result, rt

    def test_missing_retries_then_blocks(self):
        result, rt = self.review([{"verdict": "approve"}, {"verdict": "approve"}])
        self.assertEqual(result["verdict"], "block")
        self.assertEqual(len(rt.seen), 2)
        self.assertIn("ТОЛЬКО JSON", rt.seen[1])

    def test_infeasible_broad_is_revise_not_heuristic(self):
        result, rt = self.review([response("infeasible", "none")])
        self.assertEqual(result["verdict"], "revise")
        self.assertIn('"max_queries": 6', rt.seen[0])
        self.assertIn("===RESOURCE ENVELOPE===", rt.seen[0])
        self.assertNotIn("DO_NOT_SEND", rt.seen[0])
        self.assertEqual(self.review([response()])[0]["verdict"], "approve")

    def test_constrained_requires_partial(self):
        self.assertEqual(critic.normalize(response("constrained", "complete"), True)["verdict"], "revise")
        self.assertEqual(critic.normalize(response("constrained", "partial"), True)["verdict"], "approve")

    def test_none_result_cannot_approve_even_if_adequate(self):
        self.assertEqual(critic.normalize(response('adequate', 'none'), True)['verdict'], 'revise')

    def test_runtime_telemetry_cannot_forward_error_text(self):
        marker = 'SECRET_MARKER_NOT_A_COUNTER'
        st = {'provider_fails': {'p': {'error': marker}, marker: 1},
              'attempts_by_provider': {'p': marker}, 'calls_by_provider': {'p': [marker]},
              'disabled_providers': {'p': marker, marker: 'reason'},
              'request_work_seconds': {'sources': marker, marker: 1},
              'budget_used_usd': marker, 'request_coordinator_seconds': marker}
        payload = json.dumps(critic._resource_envelope(self.cfg, st))
        self.assertNotIn(marker, payload)

    def test_strict_fields_and_types(self):
        base = response()
        for field in ("status", "expected_result", "bottlenecks", "strategy", "checked_resources"):
            bad = copy.deepcopy(base)
            del bad["feasibility"][field]
            self.assertIsNone(critic.normalize(bad, True), field)
        for key, value in (("bottlenecks", [""]), ("bottlenecks", ["x"] * 9),
                           ("strategy", "x" * 2001), ("strategy", 12),
                           ("checked_resources", []), ("status", "unknown")):
            bad = copy.deepcopy(base)
            bad["feasibility"][key] = value
            self.assertIsNone(critic.normalize(bad, True), key)
        bad = copy.deepcopy(base)
        bad["feasibility"]["checked_resources"][0] = bad["feasibility"]["checked_resources"][1]
        self.assertIsNone(critic.normalize(bad, True))

    def test_second_verdict_after_mock_search_also_requires_feasibility(self):
        initial = response()
        initial["needs_search"] = [{"query": "q", "why": "fact"}]
        result, rt = self.review([initial, {"verdict": "approve"}, {"verdict": "approve"}],
                                 search_fn=lambda q, why: "offline fixture")
        self.assertEqual(result["verdict"], "block")
        self.assertEqual(len(rt.seen), 3)

    def test_legacy_is_unchanged(self):
        result, rt = self.review([{"verdict": "approve"}], cfg={"research_policy": {"max_queries": 6}})
        self.assertEqual(result["verdict"], "approve")
        self.assertNotIn("feasibility", result)
        self.assertNotIn("RESOURCE ENVELOPE", rt.seen[0])

    def test_actual_counters_and_remaining_caps(self):
        st = {"night_id": "n", "attempts_night": "n", "attempts_by_provider": {"p": 2},
              "calls_by_provider": {"p": 1}, "disabled_providers": {"q": "sensitive reason"},
              "provider_fails": {"q": 2}, "request_work_seconds": {"sources": 42},
              "request_coordinator_seconds": 80}
        envelope = critic._resource_envelope(self.cfg, st)
        actual = envelope["runtime_snapshot"]
        self.assertEqual(actual["remaining_configured_local_caps"], {"p": 1})
        self.assertEqual(actual["calls_by_provider"], {"p": 1})
        self.assertEqual(actual["provider_fails"], {"q": 2})
        self.assertEqual(actual["request_work_seconds"], {"sources": 42})
        self.assertEqual(actual["request_coordinator_seconds"], 80)
        self.assertEqual(actual["disabled_providers"], ["q"])
        self.assertIn("UNKNOWN", actual["subscription_remaining"])
        st["attempts_night"] = "old"
        self.assertIsNone(critic._resource_envelope(self.cfg, st)["runtime_snapshot"]["remaining_configured_local_caps"]["p"])

    def test_profile_large_plan_not_sliced_legacy_blocks(self):
        task = {"id": "x" * 30000}
        rt = FakeRouter([json.dumps(response())])
        result = critic.review(rt, {}, self.cfg, Log(), tasks=[task], materials="ctx")
        self.assertEqual(result["verdict"], "approve")
        self.assertIn(task["id"], rt.seen[0])
        legacy = critic.review(FakeRouter([]), {}, {}, Log(), tasks=[task], materials="ctx")
        self.assertEqual(legacy["verdict"], "block")
        too_big = critic.review(FakeRouter([]), {}, self.cfg, Log(),
                                tasks=[{"id": "x" * 96001}], materials="ctx")
        self.assertEqual(too_big["verdict"], "block")

    def test_retry_refreshes_counters(self):
        st = {"night_id": "n", "attempts_night": "n", "attempts_by_provider": {"p": 0}}

        class CountingRouter(FakeRouter):
            def call(self, role, state, messages, **kwargs):
                state["attempts_by_provider"]["p"] += 1
                return super().call(role, state, messages, **kwargs)

        rt = CountingRouter([json.dumps({"verdict": "approve"}), json.dumps(response())])
        result = critic.review(rt, st, self.cfg, Log(), tasks=[], materials="ctx")
        self.assertEqual(result["verdict"], "approve")
        self.assertIn('"remaining_configured_local_caps": {"p": 3}', rt.seen[0])
        self.assertIn('"remaining_configured_local_caps": {"p": 2}', rt.seen[1])


if __name__ == "__main__":
    unittest.main()
