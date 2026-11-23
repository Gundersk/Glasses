# ADR-0018. Внешний возврат primary-ментора, не только request tick

16.11.2026. closes LG-2026-11-16-02. Направление принято прямой командой
владельца: без новых подтверждений чинить/продолжать поручение, после квоты
возвращать основного ментора. Старая реализация обеспечивала лишь работу tick;
она не возвращала основную сессию после её отказа и не была полным self-wake.

## Решение

Отдельный ручной процесс `python -m experiments.mission_watchdog.live` использует
штатный аутентифицированный OpenCodeCLI/API и agent=mentor. Не `/generate` без
инструментов, а POST `/api/session/{id}/prompt` с queue/resume после создания
primary-сессии. Контракт проверен по установленному `/openapi.json` (экспериментальная
схема0.0.1, snapshotSHA в реестре источников). Нет чтения OAuth-файлов/ключей.

Контроллер создаёт одну сессию, сохраняет её ID ДО первого модельного prompt.
Повтор при quota идёт в ту же сессию: известный retryAt, иначе5ч+60с; недельный
reset не подменяется5часами. Старый timestamp не разрешает tight retry.
Лимит шагов допускает до3 логических продолжений;36ч внешнего горизонта.
Безопасность/ресурсы могут завершить его unresolved, не success.

Observe проверяет закреплённый SHA v8, terminal STATE, lifecycle↔factsSHA,
актуальные SHA артефактов и verifier; COMPLETE дополнительно требует последнего
semantic_review PASS, привязанного к конкретной ревизии. Заявление модели в
mission-result.json не делает PARTIAL полным. Unknown PID не считается мёртвым.

Shared worker lease закрывает гонку между наблюдением и dispatch. Другой lease
исключает два controller. STOP перепроверяется под lease перед POST; при уже
работающей сессии отправляется штатный interrupt. Неопределённый transport/
dispatch после падения не повторяется вслепую. Нет обхода permissions.

Только согласованная configured mentor-модель: оба локальных уровня конфигурации
совпадают, API metadata enabled и явно нулевые цены. Пустые/неизвестные цены
блокируются; платных fallback/субагентов у служебного возврата нет. Нулевые
метаданные не гарантируют фактический биллинг или квоту.

## Границы полномочий

v8 остаётся immutable с4/4author и8/8Kimi. Метавызов ментора не обнуляет карточку,
не создаёт новый ID для обхода лимитов и не получает новую научную авторскую
попытку. При невозможности завершения — resource_blocked с причиной без вопроса
владельцу. Принятые три файла v8 не редактировать; документация отдельно.
Нет отправки ментору, изменений карты, Task Scheduler или Windows autorun.
Один отдельный процесс может пережить чат, но не выключенный ПК/неопределённый
kill in-flight. Универсального самовосстановления и гарантии полноты науки нет.

## Проверка и состояние

49offlineтестов контроллера/наблюдателя/адаптера на интеграции, включая virtual5ч
с native quota shape→второй prompt той же сессии, без нового session/create;
финальный read-only recheck —51PASS.590autonomy unittest(587PASS/3skip),
23standalone ранееPASS. Scoped reviews core, observer и adapter PASS после исправлений.
Первичный live dispatch затем подтверждён read-only OpenCodeAPI в primary-сессии
`ses_e1b40a47affeuQ5X378Eh2ieEb`: agent/model/ACK/последующие assistant messages.
Это не подтверждение живого quota→resume или crash-recovery. Принятые SHA v8
не изменились; полный обзор завершён служебно как resource_blocked по исходным caps,
не complete. Доказательства `docs/audits/2026-11-16/mission-watchdog-tests.json`,
`v8-resource-blocked-final.json` и `mission-watchdog-live-recheck.log`.
