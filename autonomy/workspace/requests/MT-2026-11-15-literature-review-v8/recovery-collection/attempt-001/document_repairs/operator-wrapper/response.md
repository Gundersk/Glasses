# Черновик ответа ментору: литературный обзор v8

**Запрос:** MT-2026-11-15-literature-review-v8  
**Дата:** 2026-11-16  
**Статус:** ЧАСТИЧНЫЙ РЕЗУЛЬТАТ (completion_status=partial)  
**Не отправлено ментору, не закрывает этап автоматически.**

---

## 1. Что это за документ

Это ограниченный обзор восьми заданных тем по задаче субтитров с определением говорящего для умных очков. Это **не** систематический обзор всей литературы и **не** доказательство новизны или отсутствия других работ. Все внешние утверждения связаны с claims.json и точными цитатами из сохранённых источников.

**Выполненные поисковые запросы (12 начальных):**
1. augmented reality smart glasses live captions deaf hard of hearing speaker identification user study research paper
2. smart glasses live captions XRAI AirCaps Even Realities official documentation supported languages speaker identification
3. Russian multilingual streaming speech recognition benchmark WER latency datasets research paper
4. streaming ASR sherpa-onnx Vosk NVIDIA NeMo official documentation hardware requirements code model license
5. streaming speaker attributed speech recognition t-SOT SURT serialized output training original paper
6. online offline speaker diarization EEND diart Sortformer speaker label stability original paper
7. Russian conversational speech corpus speaker diarization transcripts dataset license
8. audiovisual active speaker detection TalkNet Light-ASD AVA original papers captions
9. speaker attributed transcription cpWER tcpWER WDER DER definitions evaluation original papers MeetEval
10. live caption latency accuracy deaf hard of hearing comprehension user study
11. on-device cloud edge hybrid speech recognition diarization real-time captions research latency privacy
12. speech recognition diarization pretrained model weights code dataset licenses official documentation

**Собрано:** 13 источников, 12 URL, 8 доменов. Формальный минимум выполнен, но это не научная достаточность.

---

## 2. Краткий ответ (7 пунктов)

1. **Продуктовые системы живых субтитров на очках существуют.** AirCaps заявляет точность 97% и задержку 300 мс (C01, https://aircaps.com), упоминает speaker identification как функцию AI-встреч без методики (C02). Это маркетинговые материалы, не рецензируемые статьи.
2. **Научные AR-субтитры для глухих существуют.** Статья arXiv 2504.17171 описывает AR-интерфейс на Unity с маркерами тона и жестов (C03, https://arxiv.org/pdf/2504.17171).
3. **Русские корпуса существуют, но с ограничениями.** Golos — 1240 часов с ручной аннотацией, свободно доступен (C04, https://www.isca-archive.org/interspeech_2021/karpov21_interspeech.pdf). Nexdata предлагает русские диалоги (93 и 107 часов) с транскриптами и speaker ID, но по коммерческой лицензии (C11, C12).
4. **Инструменты оценки потокового ASR существуют.** asr_eval предлагает алгоритмы для multi-reference и streaming evaluation (C05, https://arxiv.org/pdf/2601.20992). MeetEval реализует cpWER, ORC-WER, MIMO-WER (C16, https://arxiv.org/html/2307.11394v3) и tcpWER с collar (C17, https://github.com/fgnt/meeteval).
5. **Потоковая атрибуция говорящего делается двумя путями:** end-to-end (t-SOT с одним выходным слоем, C08, https://arxiv.org/pdf/2202.00842v2; DASHA — модульный каскад, C21, https://arxiv.org/html/2603.06373v2) или модульно (Streaming Sortformer с Arrival-Order Speaker Cache, C09, C10, https://arxiv.org/html/2507.18446v1).
6. **ASD для очков ограничен.** TalkNet — модель ASD из ACM MM 2021 с mAP 92.3 на валидации AVA (C13, C14, https://github.com/TaoRuijie/TalkNet-ASD/tree/main). Но в egocentric записях (очки) синхронизационные методы ASD деградируют из-за окклюзий и перекрытия речи (C15, https://arxiv.org/html/2508.10580).
7. **Пользовательские критерии качества подтверждены косвенно.** Пользователь с нарушением слуха на Reddit предпочитает точность 85–90% при синхронности, а не задержку 5 секунд (C18, https://www.reddit.com/r/hardofhearing/comments/viosgh/goodbad_live_captioning_need_your_insight/). Это не рецензируемое исследование.

---

## 3. Таблица ключевых работ и аналогов

| Название/авторы или продукт | Год | Задача и подход | Язык и данные | Потоковость | Атрибуция говорящего | Метрики и условия | Результат по источнику | Ограничения | URL и дата | Тип |
|---|---|---|---|---|---|---|---|---|---|---|
| AirCaps | 2026 | Очки с живыми субтитрами | 60+ языков, русский не подтверждён | Да | Speaker identification (без методики) | 97% accuracy, 300ms latency (маркетинг) | Заявлено | Маркетинг, нет методики | https://aircaps.com, 2026-11-16 | Маркетинг |
| AR-субтитры с эмоциями (Ubur) | 2026 | AR-интерфейс на Unity с маркерами тона и жестов | Английский | Да | Нет | Не указаны | Заявлено | Препринт, нет метрик | https://arxiv.org/pdf/2504.17171, 2026-11-16 | Препринт |
| Golos (Karpov et al.) | 2021 | Русский корпус речи | Русский, 1240 часов | Нет (офлайн) | Нет | WER | Заявлено | Офлайн, нет диаризации | https://www.isca-archive.org/interspeech_2021/karpov21_interspeech.pdf, 2026-11-16 | Рецензируемая статья |
| asr_eval (Sedukhin, Kostin) | 2026 | Инструмент оценки потокового ASR | Русский, DiverseSpeech-Ru | Да | Нет | WER, MWER | Заявлено | Препринт | https://arxiv.org/pdf/2601.20992, 2026-11-16 | Препринт |
| sherpa-onnx Nemotron | 2026 | Потоковый ASR | Английский | Да | Нет | Чанки 80/160/560/1120 мс | Заявлено | Английский, не русский | https://k2-fsa.github.io/sherpa/onnx/nemo/nemotron-streaming.html, 2026-11-16 | Документация |
| onnx-asr | 2026 | Обёртка ONNX ASR | GigaAM v2 (Ru), Parakeet | Нет (batch) | Нет | WER | Заявлено | Не потоковый | https://pypi.org/project/onnx-asr/0.7.0/, 2026-11-16 | Документация |
| t-SOT (Kanda et al.) | 2022 | Потоковый multi-talker ASR | Английский, LibriSpeechMix/LibriCSS | Да | Да (token-level) | WER | SOTA на LibriSpeechMix/LibriCSS | Английский | https://arxiv.org/pdf/2202.00842v2, 2026-11-16 | Рецензируемая статья |
| Streaming Sortformer (NVIDIA) | 2025 | Потоковая диаризация | Английский | Да | Да (AOSC) | DER | Заявлено | Английский | https://arxiv.org/html/2507.18446v1, 2026-11-16 | Препринт |
| Nexdata 93h Russian | 2026 | Русские телефонные диалоги | Русский, 93 часа | Нет | Да (speaker ID) | WAR 98% | Заявлено | Коммерческая лицензия | https://github.com/Nexdata-AI/93-Hours-Russian-Conversational-Speech-Data-by-Telephone, 2026-11-16 | Коммерческий датасет |
| Nexdata 107h Russian | 2026 | Русские мобильные диалоги | Русский, 107 часов | Нет | Да (speaker ID) | WAR 98% | Заявлено | Коммерческая лицензия | https://github.com/Nexdata-AI/107-Hours-Russian-Conversational-Speech-Data-by-Mobile-Phone, 2026-11-16 | Коммерческий датасет |
| TalkNet (Tao et al.) | 2021 | ASD | Английский, AVA | Нет (batch) | Да (ASD) | mAP 92.3 val / 90.8 test | Заявлено | Не для очков | https://github.com/TaoRuijie/TalkNet-ASD/tree/main, 2026-11-16 | Код + статья |
| ASD ensemble for egocentric | 2025 | ASD для egocentric записей | Английский, Ego4D-AVD | Нет | Да (ASD) | mAP | Заявлено | Не для субтитров | https://arxiv.org/html/2508.10580, 2026-11-16 | Препринт |
| MeetEval (von Neumann et al.) | 2023 | Инструмент оценки WER | Многоязычный | Нет | Да (cpWER/tcpWER) | cpWER, ORC-WER, MIMO-WER, tcpWER | Заявлено | Не для русского | https://arxiv.org/html/2307.11394v3, 2026-11-16 | Рецензируемая статья |
| MeetEval (код) | 2026 | Инструмент оценки | Многоязычный | Нет | Да | tcpWER с collar, DER | Заявлено | — | https://github.com/fgnt/meeteval, 2026-11-16 | Код |
| Reddit r/hardofhearing | 2022 | Восприятие субтитров | Английский | — | Нет | Пользовательский опыт | 85–90% accuracy при синхронности | Не рецензируемое | https://www.reddit.com/r/hardofhearing/comments/viosgh/goodbad_live_captioning_need_your_insight/, 2026-11-16 | Пользовательский форум |
| Picovoice Cheetah | 2026 | On-device потоковый ASR | Английский, корейский | Да | Нет | WER 7.7% vs Google 9.0% | Заявлено | Маркетинг | https://picovoice.ai/products/voice/streaming-speech-to-text/, 2026-11-16 | Маркетинг |
| ABR Streaming | 2026 | Edge потоковый ASR | Английский | Да | Нет | 120 мс от начала аудио | Заявлено | Маркетинг | https://www.appliedbrainresearch.com/speech-to-text, 2026-11-16 | Маркетинг |
| DASHA | 2026 | Модульный каскад диаризации + SA-ASR | Хинглиш | Нет | Да | tcpWER 19.27% | Заявлено | Не русский | https://arxiv.org/html/2603.06373v2, 2026-11-16 | Препринт |
| pyannote/speaker-diarization | 2026 | Диаризация | Многоязычный | Нет | Да | RTF 2.5% на V100 | Заявлено | Требует принятия условий HF | https://huggingface.co/pyannote/speaker-diarization, 2026-11-16 | Документация |

---

## 4. Матрица «класс решения → работа/продукт → первоисточник → подтверждённые сведения → пробел»

| Класс решения | Работа/продукт | Первоисточник | Подтверждённые сведения | Пробел |
|---|---|---|---|---|
| Системы субтитров для очков и доступности | AirCaps (C01, C02) | https://aircaps.com | 97% accuracy, 300ms latency, speaker identification | Нет методики, русский не подтверждён |
| Системы субтитров для очков и доступности | AR-субтитры с эмоциями (C03) | https://arxiv.org/pdf/2504.17171 | Unity, маркеры тона и жестов | Нет метрик, английский |
| End-to-end speaker-attributed ASR | t-SOT (C08) | https://arxiv.org/pdf/2202.00842v2 | Один выходной слой, хронологический порядок | Английский, нет русского |
| End-to-end speaker-attributed ASR | DASHA (C21) | https://arxiv.org/html/2603.06373v2 | Модульный каскад диаризации + SA-ASR | Хинглиш, не русский |
| Модульные ASR + диаризация | Streaming Sortformer (C09, C10) | https://arxiv.org/html/2507.18446v1 | AOSC, real-time multi-speaker tracking | Английский |
| Модульные ASR + диаризация | pyannote/speaker-diarization (C22, C23) | https://huggingface.co/pyannote/speaker-diarization | RTF 2.5% на V100, требует принятия условий | Нет русского, нет CPU-метрик |
| Потоковая и офлайн-диаризация | Streaming Sortformer (C09, C10) | https://arxiv.org/html/2507.18446v1 | AOSC, real-time | Английский |
| Аудиовизуальное определение активного говорящего | TalkNet (C13, C14) | https://github.com/TaoRuijie/TalkNet-ASD/tree/main | mAP 92.3 val / 90.8 test | Не для очков |
| Аудиовизуальное определение активного говорящего | ASD ensemble for egocentric (C15) | https://arxiv.org/html/2508.10580 | Деградация в очках | Не для субтитров |
| Восприятие субтитров | Reddit r/hardofhearing (C18) | https://www.reddit.com/r/hardofhearing/comments/viosgh/goodbad_live_captioning_need_your_insight/ | 85–90% accuracy при синхронности | Не рецензируемое |
| On-device/cloud/edge | Picovoice Cheetah (C19) | https://picovoice.ai/products/voice/streaming-speech-to-text/ | 7.7% WER vs Google 9.0% | Маркетинг, английский |
| On-device/cloud/edge | ABR Streaming (C20) | https://www.appliedbrainresearch.com/speech-to-text | 120 мс от начала аудио | Маркетинг, английский |
| On-device/cloud/edge | sherpa-onnx Nemotron (C06) | https://k2-fsa.github.io/sherpa/onnx/nemo/nemotron-streaming.html | Чанки 80/160/560/1120 мс | Английский |
| On-device/cloud/edge | onnx-asr (C07) | https://pypi.org/project/onnx-asr/0.7.0/ | GigaAM v2 (Ru), Parakeet | Не потоковый |
| Метрики и протоколы | MeetEval (C16, C17) | https://arxiv.org/html/2307.11394v3, https://github.com/fgnt/meeteval | cpWER, ORC-WER, MIMO-WER, tcpWER | Нет multitalker WER, WDER |
| Русские данные | Golos (C04) | https://www.isca-archive.org/interspeech_2021/karpov21_interspeech.pdf | 1240 часов, ручная аннотация | Офлайн, нет диаризации |
| Русские данные | Nexdata 93h (C11) | https://github.com/Nexdata-AI/93-Hours-Russian-Conversational-Speech-Data-by-Telephone | 93 часа, speaker ID | Коммерческая лицензия |
| Русские данные | Nexdata 107h (C12) | https://github.com/Nexdata-AI/107-Hours-Russian-Conversational-Speech-Data-by-Mobile-Phone | 107 часов, speaker ID | Коммерческая лицензия |

**Непокрытые классы:** нет подтверждённых первичных источников по multitalker WER и WDER (тема 6), нет подтверждённых метрик WER/задержки для русского потокового ASR (тема 2).

---

## 5. Связь с roadmap:этап1-шаг2 (сравнение 2–3 инструментов)

| Инструмент | Подтверждённые требования к оборудованию | Лицензия кода | Лицензия весов | Лицензия данных | Связь с архитектурой |
|---|---|---|---|---|---|
| sherpa-onnx (C06) | CPU, чанки 80–1120 мс | Apache-2.0 (по метаданным GitHub, не проверено в этом проходе) | Не проверена | Не применимо | Потоковый ASR на CPU |
| onnx-asr (C07) | CPU, без PyTorch | Не проверена | Не проверена | Не применимо | Обёртка для GigaAM v2 (Ru) |
| pyannote/speaker-diarization (C22, C23) | GPU V100 для RTF 2.5%, CPU не подтверждён | Не проверена | Требует принятия условий HF | Не применимо | Офлайн-диаризация |

**Предварительные критерии выбора:** (1) поддержка русского языка; (2) потоковость; (3) CPU-совместимость; (4) лицензия кода и весов; (5) наличие метрик WER/задержки. sherpa-onnx и onnx-asr подтверждены частично, pyannote — только офлайн. Vosk и T-one не подтверждены в этом проходе.

---

## 6. Метрики: определения и условия

- **WER** — доля ошибок распознавания слов. Наши числа: sherpa-onnx 11.35%, Vosk 18.92% на FLEURS ru, 50 клипов, чтение (docs/benchmarks.md). Это speaker-agnostic WER на чтении, не сопоставим с multitalker WER на диалоге.
- **cpWER/tcpWER** — метрики для встреч с несколькими говорящими, реализованы в MeetEval (C16, C17). tcpWER добавляет временное ограничение (collar).
- **multitalker WER** — не подтверждён первичным источником в этом проходе (пробел темы 6).
- **WDER** — не подтверждён первичным источником в этом проходе (пробел темы 6).
- **DER** — доля ошибок диаризации. MeetEval реализует DER через обёртку (C17). Наши числа не приводятся как DER.
- **Задержка** — Picovoice заявляет 7.7% WER (C19), ABR — 120 мс от начала аудио (C20), AirCaps — 300 мс (C01). Это маркетинговые заявления без методики, не сопоставимы с нашими измерениями.

**Протокол честного сравнения:** использовать один корпус, один эталон, одну нормализацию, один scorer (MeetEval для cpWER/tcpWER), фиксировать collar и overlap. Наши числа приводить только из docs/benchmarks.md и STATUS.md как предварительные.

---

## 7. Что подтверждено, что нет, какие прежние выводы требуют исправления

**Подтверждено первичными источниками в этом проходе:** C01–C23 (см. claims.json).

**Осталось непроверенным:**
- Метрики WER/задержки для русского потокового ASR (тема 2)
- Определения multitalker WER и WDER (тема 6)
- Лицензии весов и данных для большинства источников
- Поддержка русского языка в AirCaps, Picovoice, ABR
- CPU-метрики для pyannote

**Прежние выводы, требующие исправления:** в docs/literature-review-2026-11.md были числа DH3 DER для Nemotron-3 и Sortformer-v2.1, но в этом проходе они не перепроверены первичными источниками. Не наследовать старые verdicts v5–v7.

---

## 8. Практический вывод

1. **Метрики для отчёта:** WER (на чтении и диалоге отдельно), cpWER/tcpWER (через MeetEval), DER (при достаточной разметке), задержка (p50/p95 с определением, что считается задержкой).
2. **Что требует нашего измерения:** WER и задержка sherpa-onnx и onnx-asr с GigaAM v2 на русском корпусе (Golos), DER на русских диалогах.
3. **Правка отчёта:** не требуется в этом проходе, так как нет новых измерений.
4. **Предложение RC:** не требуется, так как нет достаточных доказательств для смены направления.

---

## 9. Ограничения поиска

- Собрано 13 источников, 12 URL, 8 доменов — формальный минимум, не научная достаточность.
- Тема 2 (русский потоковый ASR) не подтверждена первичными метриками.
- Тема 6 (multitalker WER, WDER) подтверждена только частично через MeetEval.
- Сравнение 2–3 инструментов по closes частично: sherpa-onnx и onnx-asr подтверждены, Vosk/T-one — нет.
- REVIEW=PASS не достигнут.
- Это ЧАСТИЧНЫЙ РЕЗУЛЬТАТ, не полный обзор.

---

## 10. Стратегическое заключение

**Рекомендация: insufficient_evidence.** Собранные источники подтверждают существование близких постановок, но не дают достаточных доказательств для уверенного выбора направления. Требуется дополнительный поиск по русским потоковым моделям и метрикам.

**Альтернативы:**
1. **Использование готовой системы** — подтверждено существование AirCaps (C01, C02), но нет данных о русском языке и атрибуции.
2. **Воспроизводимая оценка** — подтверждены MeetEval (C16, C17) и русские корпуса (C04, C11, C12), но нет базовых метрик WER/DER для русского потокового ASR.
3. **Узкая интеграция** — подтверждены компоненты (C06, C07, C09, C10, C13, C14), но нет проверяемой гипотезы; ASD в очках деградирует (C15).

**Кандидат вклада:** воспроизводимая оценка русского потокового ASR с атрибуцией говорящего на публичном корпусе. Минимальный тест: прогнать sherpa-onnx (C06) и onnx-asr с GigaAM v2 (C07) на 50 клипах Golos (C04), измерить WER и задержку. Критерий отказа: WER > 30% или задержка > 5 с.

**Следующий эксперимент:** вопрос — каковы WER и задержка sherpa-onnx и onnx-asr с GigaAM v2 на русском публичном корпусе на нашем CPU? Протокол — 50 клипов Golos, sherpa-onnx и onnx-asr, фиксация команды, seed, версий. Успех — WER < 25% и задержка < 3 с p50. Отказ — WER > 30% или задержка > 5 с p50.

**Пересмотр:** когда появятся подтверждённые первичные метрики WER/DER для русского потокового ASR или будут получены собственные измерения на Golos.
