# Исправление черновика v8 и повторная приёмка

closes LG-2026-11-16-01. Контекст и зарегистрированная карточка не изменены.

## Что произошло

Сбор прошёл:20 страниц,13 физических query attempts (первый успешный не повторён,
один технический повтор второго),collection semantic PASS. Автор использовал4
попытки DeepSeek; ChatGPT дважды отклонён собственным input budget до генерации.
Суммарный локальный расход на момент последнего failed=$0.049417681, Kimi6,
ChatGPT3 попытки/1 успешный вызов, DeepSeek4. Допуск/счётчики не сброшены.

Последний отказ — claims.json был envelope вместо списка. Lossless unwrap
проверен сравнением структуры, старые три файла сохранены в
recovery-collection/attempt-001/document_repairs/operator-wrapper. Затем
исправлены3 цитаты по точному тексту сохранённых страниц: C07(пропущенный
Markdown TIP),C14(многоточие заменяло реальный фрагмент),C21(неверное начало).
Это операторский ремонт, НЕ только изменение упаковки и НЕ пятый вызов автора.

## Научное ревью

ses_e1f40d276ffeSv11otGKTdZDtA: HIGH минимальный тест не проверял атрибуцию,
MEDIUM классификация DASHA, MeetEval «не для русского», Reddit как критерий
качества, неверные счётчики. Исправлены в response/decision, пороги25/30% и3/5с
отозваны как необоснованные. Следующий тест — только план парного сравнения
на одном законном диалоге с speaker ID; FLEURS не заменяет baseline диалога.
AR-год не подтверждён, помечен; ASD-ограничение не обобщено на невозможность.
Повторный scoped PASS limited ДЛЯ PARTIAL, не полноты обзора. Две мелкие
несогласованности таблиц и baseline затем также исправлены.

## Код и границы

document_repair принимает только список или exact request-bound v1 envelope;
дубли JSON-ключей отвергаются. Архив writer содержит SHA сохранённых байтов
отдельно от original SHA и признак redaction. В coverage явный gap не исчезает
из-за непустых claim_ids. Два legacy теста complete исправлены: при реальном
закрытии gap надо удалить, а не оставить «No evidence» рядом с новой ссылкой.

document_revalidation требует исходный known failed verdict, неизменность
originalrun/контекста, актуальный collection proof и deterministic PASS; сохраняет
failed state/report/snapshot. Новый critic затем VERIFY, без EXECUTE автора;
request_answer_attempts/iter остаются4. На semantic FAIL нет пятой генерации.
Следующий положительный исход может быть только явно partial до закрытия пробелов.

ses_e1ef749e8ffeNUNaqWrcFww1m4: два MEDIUM (дубли JSON/backup SHA) исправлены,
повторный scoped PASS. Live вход ещё требует результата механизма, не выдумывать.
588 unittest (585PASS/3skip),23standalone ранееPASS; failed прогон новых gap-tests
сохранён в collection-supervisor-tests.json. Научный reviewer и primary в
разных контекстах, модельная независимость не гарантирована.

## Текущий исход

Детерминированно:23 supported literal claims,19 цитируемых URL,10 доменов;
8 тем с хотя бы одной ссылкой,4 явных содержательных gap. Partial,
insufficient_evidence, coverage_complete=false. Это не полный обзор/новый
эксперимент/доказательство новизны. Финальный semantic REVIEW выполняется отдельно.
