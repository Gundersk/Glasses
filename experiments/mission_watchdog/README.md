# Mission watchdog — LG-2026-11-16-02

Core tests are offline; a separate explicit live entrypoint now exists. Importing
these modules starts no model, process or scheduler. Seed: not applicable. Config: constants
in controller.py (15 s polling, 5 h + 60 s quota fallback, 36 h deadline, 3 logical
dispatches); test time is virtual. Test command and output: `uv run --no-project
python -m unittest discover -s experiments/mission_watchdog -p test_controller.py -v`;
see invoking session output (no runtime logs or extra files in this scope).

## Contract

`Controller(state_file: Path, stop_file: Path, clock=time.time, sleep=time.sleep)`;
`step(observation) -> {action, ...}` is side-effect-free except STOP existence check;
module `step(state, observation, now)` is pure. `run(adapter, observe)` persists
JSON and blocks. `observe() -> dict`: `worker_alive` is strictly boolean or unknown;
`lifecycle` is `complete`, `partial`, `blocked`, or unknown; `facts_sha` must hash
the relevant persisted facts and cause; `accepted_complete` must be verified from
the mission result AND lifecycle; `hard_stop` is a security/budget reason; `stop`
is optional. Unknown observations fail closed. Adapter must perform independent
PID/lease and lifecycle checks, and must not fake accepted completion.

Adapter: `start(prompt) -> nonempty session_id`; `status(session_id) -> dict`;
`resume(session_id, prompt) -> dict`. Dict: `status` in `busy`, `complete`, `quota`,
`error`; quota may include numeric Unix `retry_at`. Quota retries resume the same
session and do not consume logical repair attempts; they remain bounded by deadline.
Stale reset timestamps receive the full safe fallback; weekly stale/unknown uses
the weekly path, never five hours. Persisted state types/timestamps are validated.
`complete` from adapter alone is not mission completion. For partial/blocked only
one wake per lifecycle/facts hash; attempts and hashes remain in the same ledger.
Adapter must preserve the existing mission ledger and all caps. STOP is checked at
most every 15s while waiting; blocking adapter calls cannot be interrupted here.

Write-ahead `dispatching` survives exceptions/crashes and causes a hold, not replay;
reconciliation requires external verification. JSON replacement is atomic with file
flush, but no cross-process lock/directory fsync: **single controller writer only**.
Protect state and STOP paths from untrusted writes. `live.py` provides the managed
API adapter; `observe.py` independently checks request/results provenance. See ADR-0018.
No boot resume, Task Scheduler, universal crash-recovery automation or guarantee
when PC/process exits. The explicit process launcher may outlive chat.
Do not treat mock tests as proof of live reliability. Deadline, STOP and exhausted
repair budget end unresolved, not as success.

## Explicit launch and stop

`start_mission.ps1` starts only the authorized v8 controller in a separate process.
State/logs are in `runtime/` (gitignored). To stop, create `runtime/STOP`; new
dispatch is denied and an existing own-session is interrupted best-effort. No
permission approval endpoints are invoked. Do not remove controller/adapter state
to reset quotas or duplicate an unknown request.

Tests: `.venv\Scripts\python.exe -m unittest discover -s experiments/mission_watchdog -p 'test_*.py' -q`.
49 offline PASS at integration; 51 PASS on the final read-only recheck
(`docs/audits/2026-11-16/mission-watchdog-live-recheck.log`). One native initial
dispatch to primary session `ses_e1b40a47affeuQ5X378Eh2ieEb` was subsequently
confirmed through read-only OpenCode API inspection. Live quota→resume and crash
recovery were not demonstrated. The accepted scientific result remains PARTIAL;
full completion is resource-blocked by the original card caps, not established.
Final evidence: `docs/audits/2026-11-16/v8-resource-blocked-final.json`.
