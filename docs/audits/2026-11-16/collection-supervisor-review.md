# Ревью восстановления и супервизора

closes LG-2026-11-16-01/02. Только scoped static, без сети и исполнения reviewer.

- ses_e1f5a78f0ffeglbkDS3baT8muR: два MEDIUM (атрибуция page_not_found,
  смешанные ошибки могли оплатить404) устранены; повторный scoped PASS.
- ses_e1f591568ffexugcEbiRDPYHBt: три HIGH (cache subprocess писал в оригинал,
  Windows receipt separators, research-plan/pending писал в оригинал) устранены;
  добавлены реальные subprocess и chain-регрессии; повторный scoped PASS.
- ses_e1f585fabffenX67BMTEeK80M3: замечание об отсутствующих файлах снято после
  исправления путей постановки; MEDIUM валидации до lease устранён; PASS.

Тесты родителей: collection-supervisor-tests.json. Исход failed v8 не скрывать.
Исполнение после убийства процесса/in-flight неопределённость не покрыто;
не выдавать отдельный процесс и fakeclock за гарантированный ночной результат.

## Live-прогон и ремонт журнала супервизора

Первый recovery:11 оставшихся команд rc0,20 страниц, research_collection PASS,
execution_receipt PASS. Write_scope обнаружил собственный stdout супервизора
в requestroot; результат заблокирован ДО автора. Нового поиска для исправления
не нужно. Исходный run/cache/plan остался неизменным.

Журналы перенесены в supervisor/runs (стандартный исключённый logging-каталог).
Только exact lease/lifecycle/reclaim orchestration-файлы исключены из snapshot;
произвольные файлы supervisor не исключаются. receipt_revalidation архивирует
failed report/state/snapshot, допускает ТОЛЬКО единственную write_scope ошибку
по exact stdout; источники/receipt/inputs проверяются повторно. Операторские
изменения exact code paths отражены в отдельном baseline repair manifest, а
старый baseline source outputs сохранён для проверки свежести. Новый critic,
затем VERIFY без EXECUTE и без сброса счётчиков. Историческая violation сохранена
в resolved_orchestrator_violations и архиве, не выдана за старый PASS.

ses_e1f4bdff3ffe33DtEHRfrMaWZd нашёл HIGH отсутствия STOP-relay в новом входе;
исправлен общим contextmanager с thread shutdown/join для обоих входов. Реальный
локальный threadtest: STOP приходит во время ожидания → workspace STOP → нет retry.
Повторный scoped static PASS. Итог suite580 (577PASS/3skip),23 прежних standalone
PASS. Это не доказательство реального5часового ожидания или принятого обзора.
Дальнейший live-вход: receipt-revalidation/authorization.json, без повторного поиска.
