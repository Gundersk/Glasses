# Отчёт за ночь 20261116

**Итог (посчитано кодом по verify.json):** задач 2, done 1, partial 1, failed 0. Бюджет $0.0494.

**Нужно решение владельца:** Сохранён проверенный частичный материал; поручение не выполнено полностью

Задание: `MT-2026-11-15-literature-review-v8`, SHA-256 `b908bfbc5c16149cf35589e86baac28981570548b7f34344717a5aab183d2811`. Это черновик ответа, не отправка ментору и не закрытие этапа.

**Исход поручения:** ЧАСТИЧНЫЙ РЕЗУЛЬТАТ: проверенный материал сохранён, поручение не выполнено полностью.
- Пробел — Потоковое распознавание русской и многоязычной речи: модели, данные, WER, задержка и вычислительные требования: Нет подтверждённых первичных метрик WER/задержки для русских потоковых моделей; Golos — офлайн-корпус, asr_eval — инструмент оценки, onnx-asr — обёртка.
- Пробел — End-to-end потоковая speaker-attributed ASR и альтернативные способы пословной атрибуции: t-SOT представляет одну линию; альтернативы token-level атрибуции и SURT не сопоставлены полноценно. DASHA не относится к end-to-end потоковой системе.
- Пробел — Метрики, датасеты и протоколы сравнения WER, cpWER/tcpWER, multitalker WER, WDER, DER, задержки и ресурсов: Нет подтверждённых определений multitalker WER и WDER из первичных источников; только cpWER/tcpWER через MeetEval.
- Пробел — Восприятие живых субтитров людьми с нарушением слуха, требования доступности и пользовательские критерии качества: C18 — один пользовательский комментарий, не исследование. Научно подтверждённые критерии восприятия и численные пороги в этом проходе не получены.
- Ограничение: Тема 2 (русский потоковый ASR) не подтверждена первичными метриками WER/задержки
- Ограничение: Тема 6 (multitalker WER, WDER) подтверждена только частично через MeetEval (cpWER/tcpWER)
- Ограничение: Сравнение 2–3 инструментов по closes частично: sherpa-onnx и onnx-asr подтверждены, Vosk/T-one — нет
- Ограничение: Научное подтверждение пользовательских критериев не получено; форум не задаёт пороги качества
- Ограничение: Лицензии весов и данных проверены не для всех источников
- Ограничение: Нет подтверждённых первичных источников по русским потоковым моделям с WER/задержкой

Лимиты: разрешено / использовано / осталось (не путать used с allowed).
- queries: 30 / 13 / 17
- plan_revisions: 3 / 1 / 2
- followup_rounds: 4 / 0 / 4
- answer_attempts: 4 / 4 / 0
- Время sources, с: 2700.0 / 128.5 / 2571.5
- Время answer, с: 1800.0 / 158.9 / 1641.1
- Время work_total, с: 4500.0 / 287.3 / 4212.7
Общие часы сохраняются между попытками; ожидание квоты не рабочее время.

Valyu reader: попыток 0; консервативно зарезервировано $0.0000; сообщено провайдером $0.0000; стоимость неизвестна для 0 попыток. Резерв не равен счёту провайдера; отсутствие cost не означает бесплатно.

## Задачи

| Задача | Цель | Статус | verify | чеков | Артефакты |
|---|---|---|---|---|---|
| collect-sources | MT-2026-11-15-literature-review-v8 | done | True | 24/24 | autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-1.md, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-1.md.json, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-10.md, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-10.md.json, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-11.md, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-11.md.json, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-2.md, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-2.md.json, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-3.md, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-3.md.json, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-4.md, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-4.md.json, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-5.md, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-5.md.json, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-6.md, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-6.md.json, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-7.md, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-7.md.json, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-8.md, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-8.md.json, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-9.md, autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/sources-9.md.json |
| answer-mentor | MT-2026-11-15-literature-review-v8 | partial | True | 4/4 | reports/mentor/MT-2026-11-15-literature-review-v8/claims.json, reports/mentor/MT-2026-11-15-literature-review-v8/decision.json, reports/mentor/MT-2026-11-15-literature-review-v8/response.md |

## Цели

| Цель | Тип | Статус | Доказательств | Ночей без прогресса | Формулировка |
|---|---|---|---|---|---|
| MT-2026-11-15-literature-review-v8 | local | open | 0 | 1 | Здравствуйте, прошу сделать литературный обзор, что было сделано по Вашей теме до Вас.

Тогда далее будет проще сравнивать Ваши результаты с аналогами, если они есть. |

## Вызовы моделей

chatgpt: 1, chatgpt_critic: 1, deepseek1017: 4, kimi_pro: 8

## Источники фактов

- план: `autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/recovery-collection/attempt-001/night_plan.yaml`
- цели: `autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/recovery-collection/attempt-001/goals.yaml`
- текущие вердикты и протоколы:
  - collect-sources: `autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/recovery-collection/attempt-001/verdicts/collect-sources-1794771695533601300-7a09c4db.json`; команды: `autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/recovery-collection/attempt-001/evidence/20261116T002825-8de070f4f2b6/receipt.json`
  - answer-mentor: `autonomy/workspace/requests/MT-2026-11-15-literature-review-v8/recovery-collection/attempt-001/verdicts/answer-mentor-1794803914826394700-8542b1f5.json`; команды: `None`

Физические попытки (включая неудачные): chatgpt: 3, chatgpt_critic: 1, deepseek1017: 4, kimi_pro: 8.

## Что это значит

Интерпретация отключена, недоступна или отклонена. Выше — автоматическая сводка; PASS и наличие файла не заменяют проверку происхождения результатов и научной методики.
