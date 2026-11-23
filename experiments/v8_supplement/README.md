# Дополнение к v8: четыре научных пробела

closes: LG-2026-11-17-01. Дословное поручение и scientific brief — `brief.md` и
исходная карточка v8. Продолжение17.11 оформлено отдельным явным amendment;
оно не меняет исторический accepted PARTIAL и не обнуляет его счётчики.

Гипотеза:8целенаправленных поисков позволят получить первичные сведения для
русского streaming ASR, альтернатив SA-ASR, определений метрик и HCI. Это
не гарантия закрытия каждого gap или новизны проекта. Данные — извлечённые
страницы и точные цитаты; новые WER/DER/пользовательские эксперименты не запускаются.

Явный запуск: `.venv\Scripts\python.exe -m experiments.v8_supplement.run experiments/v8_supplement/queries.json`.
Подтверждён владельцем17.11 в рамках bounded continuation; не автозапуск Windows.
Workspace requestbase/supplement-run; научные файлы в reports/mentor/...v8/supplement.
Нет перезаписи старых3acceptedфайлов, originalrun и source0..11. ВсеSHA проверяются
после выполнения. Кэш этого продолжения — ранее изолированный recoverycache,
не originalrun. Не копировать сохранённый partial в новыйID ради сброса расходов.

Ресурсы: прежние used/budget/time/subscription_run_id перенесены, до8 из17
оставшихся queries; ровно максимум2новых автора(total≤6) по explicit amendment.
Money≤$0.50 cumulatively, Kimi8/8 не используется, reviewer — существующий
chatgpt_critic в прежнем cap4. Источники запускаются bounded subprocess,
stdout/stderr/команды/SHA и retrievaljournal сохраняются. Это не legacy receipt
и не научная приёмка само по себе. Модельные вызовы через прежний Router с
сохранением provider ledger и quota wait. STOP: supplement-run/STOP либо supervisor/STOP.

Точный system/user payload каждой попытки, ответы, code/briefSHA и безопасная
эффективная cfg сохраняются. Автор видит обозначенные excerpts≤2500char/page;
всё непоказанное считается непроверенным. Валидатор проверяет цитаты только в
показанном контексте; финальный независимый модельный review — смысл выводов.
PASS+complete безgaps → complete только дополнения; PARTIAL+partial сgaps →
partial; противоречие отправляется на оставшуюся авторскую попытку либо unreviewed.

Метрики эксперимента: coverage/gaps, доказательная поддержка, outcome review,
фактический расход и время. Seed неприменим; версии/команда в executionmanifest.
21offline тест: literal checks, лимиты, полныйmock pipeline8queries, отсутствие
сброса/изменениястарогоSTATE, STOPмеждуавтором/reviewer. Scoped static reviewer
PASS после4исправлений. Это не livePASS и не доказательство научного качества.
Исход реалпрогона — acceptance.json и docs/audits/2026-11-17/.
