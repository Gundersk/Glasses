"""Offline-by-default mission controller; all external operations are injected."""
from __future__ import annotations

import json
import math
import os
import time
import uuid
from pathlib import Path

POLL = 15
QUOTA_WAIT = 5 * 3600 + 60
DEADLINE = 36 * 3600
MAX_ATTEMPTS = 3


def atomic_json(path, value):
    """Windows indexers may briefly deny replace; never dispatch before success."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    with temp.open('w', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, sort_keys=True)
        stream.flush()
        os.fsync(stream.fileno())
    for attempt in range(10):
        try:
            os.replace(temp, path)
            return
        except PermissionError:
            if attempt == 9:
                raise
            time.sleep(min(.02 * (attempt + 1), .2))


def _validate_state(value):
    if (not isinstance(value, dict) or type(value.get('version')) is not int or value['version'] != 1
            or value.get('phase') not in ('idle', 'inflight', 'quota', 'continuation', 'dispatching')
            or type(value.get('attempts')) is not int or not 0 <= value['attempts'] <= MAX_ATTEMPTS
            or type(value.get('deadline')) not in (int, float) or not math.isfinite(value['deadline'])
            or not isinstance(value.get('woken'), list) or any(not isinstance(k, str) for k in value['woken'])):
        raise ValueError('invalid controller state')
    session = value.get('session_id')
    if session is not None and (not isinstance(session, str) or not session):
        raise ValueError('invalid persisted session')
    if value['phase'] in ('inflight', 'quota', 'continuation') and not session:
        raise ValueError('missing persisted session')
    if value['phase'] in ('quota', 'continuation'):
        retry = value.get('retry_at')
        if type(retry) not in (int, float) or not math.isfinite(retry) or retry < 0:
            raise ValueError('invalid persisted retry timestamp')
    return value
PROMPT = """Продолжи только разрешённое владельцем поручение v8, без новых подтверждений.
Прочитай docs/session-handoff.md, актуальный STATUS.md и карточку MT-2026-11-15-literature-review-v8
в workspace; проверь актуальные пути и факты. При partial заверши документацию,
provenance или анализ известных пробелов, не выдавай partial за complete. При
blocked устрани допустимую техническую причину. Не спрашивай владельца. Исправления
кода допустимы в рамках LG-2026-11-16-02. Не менять money/provider/query/answer
caps и не сбрасывать ledger, не создавать новую карточку для обхода бюджета, не
отправлять отчёт и не менять дорожную карту. При невозможности из-за безопасности
или бюджета зафиксируй причину и ограничения; не выдумывай результат.
Служебный возврат не создаёт нового денежного бюджета: не вызывай платные API,
не меняй модель и не запускай платных субагентов. Для завершения документации
используй уже принятые материалы; если нужны новые авторские попытки сверх caps,
зафиксируй resource_blocked без вопроса владельцу, не называй это complete.
Не редактируй принятые response.md/claims.json/decision.json v8: их SHA уже
связаны с приёмкой. Документацию и mission-result.json вести отдельно.
Перед завершением создай experiments/mission_watchdog/runtime/mission-result.json:
{status:complete|resource_blocked|needs_continuation, reason:string, artifacts:[paths]}.
complete разрешён только при request_outcome=complete и научной приёмке; partial
не full. При исчерпании caps не задавай вопросов и не обходи их: resource_blocked.
Если лимит шагов не даёт завершить ремонт, оставь needs_continuation и точный
следующий шаг; внешний контроллер может продолжить ТУ ЖЕ сессию. Не запускай
другой watchdog или ещё одного ментора; controller уже работает."""


def step(state: dict, observation: dict, now: float) -> dict:
    """Pure decision. Observations must be validated by the caller's adapter."""
    if observation.get("stop"):
        return {"action": "stop", "reason": "STOP"}
    if state.get("terminal"):
        return {"action": "stop", "reason": state["terminal"]}
    if now >= state["deadline"]:
        return {"action": "stop", "reason": "deadline; result not established"}
    if state.get("phase") == "dispatching":
        return {"action": "hold", "reason": "unknown launch; manual reconciliation required"}
    if observation.get("hard_stop"):
        return {"action": "stop", "reason": str(observation["hard_stop"])}
    if observation.get("accepted_complete") is True and observation.get("lifecycle") == "complete":
        return {"action": "stop", "reason": "accepted complete"}
    if state.get("phase") == "inflight":
        return {"action": "poll"}
    if state.get('phase') == 'continuation':
        if observation.get('worker_alive') is not False:
            return {'action': 'wait', 'seconds': POLL}
        if now < state.get('retry_at', now):
            return {'action': 'wait', 'seconds': min(POLL, state['retry_at'] - now)}
        if state['attempts'] >= MAX_ATTEMPTS:
            return {'action': 'stop', 'reason': 'repair dispatch budget exhausted; unresolved'}
        return {'action': 'continue'}
    if state.get("phase") == "quota":
        if observation.get("worker_alive") is not False:
            return {"action": "wait", "seconds": POLL}
        if now < state["retry_at"]:
            return {"action": "wait", "seconds": min(POLL, state["retry_at"] - now)}
        return {"action": "resume"}
    # Unknown lease/lifecycle is unsafe: no speculative launch.
    if observation.get("worker_alive") is not False:
        return {"action": "wait", "seconds": POLL}
    lifecycle = observation.get("lifecycle")
    facts = observation.get("facts_sha")
    if lifecycle not in ("partial", "blocked") or not isinstance(facts, str) or not facts:
        return {"action": "wait", "seconds": POLL}
    key = lifecycle + ":" + facts
    if key in state["woken"]:
        return {"action": "wait", "seconds": POLL}
    if state["attempts"] >= MAX_ATTEMPTS:
        return {"action": "stop", "reason": "repair dispatch budget exhausted; unresolved"}
    return {"action": "wake", "key": key}


class Controller:
    def __init__(self, state_file: Path, stop_file: Path, clock=time.time, sleep=time.sleep):
        self.path = Path(state_file)
        self.stop_file = Path(stop_file)
        self.clock, self.sleep = clock, sleep
        if self.path.exists():
            self.state = _validate_state(json.loads(self.path.read_text(encoding="utf-8")))
        else:
            self.state = {"version": 1, "deadline": clock() + DEADLINE, "phase": "idle",
                          "attempts": 0, "woken": [], "session_id": None}
            self._save()

    def _save(self):
        atomic_json(self.path, self.state)

    def step(self, observation):
        obs = dict(observation)
        obs["stop"] = obs.get("stop", False) or self.stop_file.exists()
        return step(self.state, obs, self.clock())

    def _result(self, result):
        if not isinstance(result, dict):
            raise ValueError("adapter status must be a dict")
        status = result.get("status")
        if status == "busy":
            self.state["phase"] = "inflight"
        elif status == "quota":
            if not self.state.get("session_id"):
                raise ValueError("quota without session id; unknown launch")
            retry = result.get("retry_at")
            if retry is not None and (type(retry) not in (int, float) or not math.isfinite(retry)):
                raise ValueError('invalid quota retry timestamp')
            if result.get('weekly') and (retry is None or retry <= self.clock()):
                retry = self.clock() + 7 * 86400
            elif retry is not None and retry <= self.clock():
                # A fresh quota rejection contradicts an already elapsed reset.
                # Treat that metadata as stale, not as permission for a tight retry.
                retry = self.clock() + QUOTA_WAIT
            self.state["retry_at"] = max(self.clock() + POLL, float(retry)) if retry is not None else self.clock() + QUOTA_WAIT
            self.state["phase"] = "quota"
        elif status == 'needs_continuation':
            self.state['phase'] = 'continuation'
            self.state['retry_at'] = self.clock() + POLL
        elif status in ("complete", "error"):
            self.state["phase"] = "idle"
            self.state["last_adapter_status"] = status
        else:
            raise ValueError("unknown adapter status")
        self._save()

    def run(self, adapter, observe):
        """Block until stop or uncertain dispatch. Single writer only; no default adapter."""
        if adapter is None:
            raise ValueError("an explicit adapter is required")
        while True:
            decision = self.step(observe())
            action = decision["action"]
            if action == "stop":
                if decision['reason'] == 'STOP' and self.state.get('session_id') and hasattr(adapter, 'stop'):
                    try:
                        adapter.stop(self.state['session_id'])
                    except Exception as error:
                        self.state['stop_error_class'] = type(error).__name__
                self.state["terminal"] = decision["reason"]
                self._save()
                return decision
            if action == "hold":
                return decision
            if action == "wait":
                self.sleep(decision["seconds"])
            elif action == "poll":
                self._result(adapter.status(self.state["session_id"]))
                self.sleep(POLL)
            elif action in ("wake", "resume", "continue"):
                if action == "wake":
                    self.state["attempts"] += 1
                    self.state["woken"].append(decision["key"])
                elif action == 'continue':
                    self.state['attempts'] += 1
                self.state["phase"] = "dispatching"
                self._save()  # Never repeat an uncertain side effect after a crash.
                if self.state["session_id"] is None:
                    session_id = adapter.start(PROMPT)
                    if not isinstance(session_id, str) or not session_id:
                        raise ValueError("start must return a session id")
                    self.state["session_id"] = session_id
                    self.state["phase"] = "inflight"
                    self._save()
                else:
                    self._result(adapter.resume(self.state["session_id"], PROMPT))
