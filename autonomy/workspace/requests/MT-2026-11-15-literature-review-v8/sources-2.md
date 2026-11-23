# Поиск: Russian multilingual streaming speech recognition benchmark WER latency datasets research paper

Дата: 2026-11-16
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. nur-dev/realtime-streaming-asr-kk-ru-en · Hugging Face — https://huggingface.co/nur-dev/realtime-streaming-asr-kk-ru-en
   > | Offline (full-context attn) | — | 13.50 | 14.95 | 16.31 | 12.69 | **14.92** | ~0.009 |
| Streaming `[70,13]` | ~1040 ms | 13.90 | 14.94 | 16.39 | 12.89 | **15.08** | ~0.015 |
|
2. Golos: Russian Dataset for Speech Research — https://www.isca-archive.org/interspeech_2021/karpov21_interspeech.pdf
   > by N Karpov · 2021 · Cited by 39 — In this paper we reveal an open Russian language dataset. It is a large corpus suitable for speech research. It consists of audios obtained both from the ...
3. raw.githubusercontent.com/ekhodzitsky/gigastt/main/benchmark/README.md — https://raw.githubusercontent.com/ekhodzitsky/gigastt/main/benchmark/README.md
   > Reproducible benchmark comparing **gigastt** against popular open-source ASR engines on Russian speech.
4. 1Introduction — https://arxiv.org/html/2601.20992v1
   > 3.5 hours of speech in form of 2-3 munute long audios. We take YODAS dataset (Li et al., 2023) as a source (a "YODAS2" version with full audios) and use correction based on multiple alignments,
5. Voxtral Realtime — https://arxiv.org/html/2602.11298v1
   > | — | — |
| Nemotron Streaming | 560 | 9.59 | 14.29 | — | — |
| 1120 | 9.41 | 13.02 | — | — | |
| Voxtral Realtime | 240 | 9.95 | 9.29 | 10.80 | 19.22 |
| 480 | 8.47 | 7.73 | 8.72 | 15.24 | |
|
6. aclanthology.org/2026.eacl-demo.40.pdf — https://aclanthology.org/2026.eacl-demo.40.pdf
   > five-word chunks. Our streaming
speech recognition achieves a word error rate of
10.2% and a BLEU score of 26.1 for Estonian-
to-English, significantly outperforming exist-
ing streaming
7. Benchmarking open source and paid services for speech ... — https://www.frontiersin.org/journals/big-data/articles/10.3389/fdata.2023.1210559/full
   > by A Ferraro · 2023 · Cited by 37 — The evaluation metric used for comparing the performance of the ASR models is the Word Error Rate (WER), which is a widely used metric for evaluating ASR ...
8. asr_eval: Algorithms and tools for multi-reference and streaming speech recognition evaluation — https://arxiv.org/pdf/2601.20992
   > as a source (a "YODAS2"
version with full audios) and use correction based on
multiple alignments, as described in Section 5.1.
2. A multi-reference re-annotation of 500 samples from
Sova-RuDevices
9. Daily Papers — https://huggingface.co/papers?q=ASR%20evaluation
   > Progress in speech processing has been facilitated by shared datasets and benchmarks. Historically these have focused on automatic speech recognition (ASR) ...
10. asr_eval: Algorithms and tools for multi-reference and streaming speech recognition evaluation — https://doi.org/10.48550/arxiv.2601.20992
   > In this paper, we propose MWER^1^^1^1Acronym for Multi-reference Wildcard and Enhanced alignment with Relaxed insertion penalty, a string alignment algorithm that can parse this syntax directly and

## Фрагменты страниц

### https://www.isca-archive.org/interspeech_2021/karpov21_interspeech.pdf

Golos: Russian Dataset for Speech Research
Nikolay Karpov, Alexander Denisenko, Fedor Minkin
Sber, Russia
karpnv@gmail.com, alexander.denisenko@phystech.edu, minkin.f.a@sberbank.ru
Abstract
This paper introduces a novel Russian speech dataset called
Golos, a large corpus suitable for speech research. The dataset
mainly consists of recorded audio ﬁles manually annotated on
the crowd-sourcing platform. The total duration of the audio
is about 1240 hours. We have made the corpus freely avail-
able to download, along with the acoustic model with CTC loss
prepared on this corpus. Additionally, transfer learning was ap-
plied to improve the performance of the acoustic model. In or-
der to evaluate the quality of the dataset with the beam-search
algorithm, we have built a 3-gram language model on the open
Common Crawl dataset. The total word error rate (WER) met-
rics turned out to be about 3.3% and 11.5%.
Index Terms: speech recognition, open dataset, Russian lan-
guage, speech corpus, acoustic model, language model
1. Introduction
We believe that open data is one of the key drivers of the re-
cent success in the ﬁeld of artiﬁcial intelligence. In particular,
automatic speech recognition (ASR) algorithms became much
better in quality and more robust during the recent years. These
new algorithms allow researchers to create conversational sys-
tems with good user experience; as a result, such technologies
become more popular. That disrupts traditional business strate-
gies and provid

### https://arxiv.org/pdf/2601.20992

asr_eval: algorithms and tools for multi-reference and streaming speech
recognition evaluation
Oleg Sedukhin 1 Andrey Kostin 1
Abstract
We propose several improvements to the speech
recognition evaluation. First, we propose a string
alignment algorithm that supports both multi-
reference labeling, arbitrary-length insertions and
better word alignment. This is especially useful
for non-Latin languages, those with rich word for-
mation, to label cluttered or longform speech. Sec-
ondly, we collect a novel test set DiverseSpeech-
Ru of longform in-the-wild Russian speech with
careful multivariant labeling. We also perform
multivariant relabeling of popular Russian tests
set and study fine-tuning dynamics on its corre-
sponding train set. We demostrate that the model
often adopts to dataset-specific labeling, causing
an illusion of metric improvement. Based on
the improved word alignment, we develop tools
to evaluate streaming speech recognition and to
align multiple transcriptions to compare them vi-
sually. Additionally, we provide uniform wrap-
pers for many offline and streaming speech recog-
nition models. Our code will be made publicly
available.
1. Introduction
Speech recognition evaluation is complicated by multiple
possible spellings, cluttered and overlapping speech. This is
typically solved by text normalization, but it does not cover
all cases. Table 1 summarizes multiple kinds of complexities
that arise when annotating speech, and the possbility to solve
them by text
