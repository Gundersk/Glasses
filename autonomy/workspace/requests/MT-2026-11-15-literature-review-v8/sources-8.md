# Поиск: speaker attributed transcription cpWER tcpWER WDER DER definitions evaluation original papers MeetEval

Дата: 2026-11-16
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. MeetEval - A meeting transcription evaluation toolkit — https://github.com/fgnt/meeteval
   > An alignment visualization tool for system analysis. Supports most WER definitions from above. Helpful for spotting errors. View examples! File format ...
2. MeetEval: A Toolkit for Computation of Word Error Rates for Meeting Transcription Systems — https://doi.org/10.48550/arxiv.2307.11394
   > cpWER
One common metric for evaluation of Diarization-style output is the cpWER [6]. The reference streams R1, ..., RI and hypothesis streams H1, ..., HI are grouped by I speakers, where
3. MeetEval: A Toolkit for Computation of Word Error Rates for Meeting Transcription Systems — https://arxiv.org/html/2307.11394v2
   > ### 3.2 cpWER
One common metric for evaluation of *Diarization-style* output is the cpWER [6]. The reference streams ℛ_1,…,ℛ_I and hypothesis streams ℋ_1,…,ℋ_I are grouped by I speakers, where
4. MeetEval: A Toolkit for Computation of Word Error Rates ... — https://www.researchgate.net/publication/376213788_MeetEval_A_Toolkit_for_Computation_of_Word_Error_Rates_for_Meeting_Transcription_Systems
   > cpWER. Speaker-attributed ASR is evaluated using concatenated minimum-permutation WER, following the meeting-transcription convention (von Neumann et al., 2023) ...
5. meeteval/doc/tcpwer.md at main · fgnt/meeteval — https://github.com/fgnt/meeteval/blob/main/doc/tcpwer.md
   > # Time-Constrained minimum Permutation Word Error Rate (tcpWER)
The Time-Constrained minimum Permutation Word Error Rate (tcpWER) is similar to the cpWER, but uses temporal information to prevent
6. meeteval/README.md at main · fgnt/meeteval — https://github.com/fgnt/meeteval/blob/main/README.md
   > # cpWER
wer = meeteval.wer.wer.cp.cp_word_error_rate(
reference=['The quick brown fox', 'jumps over the lazy dog'],
hypothesis=['The kwick brown fox', 'jump over lazy ']
)
print(wer)
#
7. MeetEval: A Toolkit for Computation of Word Error Rates ... — https://arxiv.org/abs/2307.11394
   > by T von Neumann · 2023 · Cited by 76 — MeetEval is an open-source toolkit to evaluate all kinds of meeting transcription systems. It provides a unified interface for the computation ...
8. Zero WER Can Hide Speaker Errors: A cpWER Acceptance ... — https://aident.ai/blog/wer-cpwer-speaker-assignment-test
   > The cpWER calculation preserves speaker grouping. MeetEval's algorithm documentation describes computing distances between speaker streams and ...
9. MeetEval: A Toolkit for Computation of Word Error Rates ... — https://arxiv.org/html/2307.11394v3
   > This paper presents the MeetEval toolkit which implements a variety of Word Error Rate metrics for the evaluation of meeting transcription systems. We propose ...
10. How to evaluate speaker diarization (DER, WDER, JER) — https://www.pyannote.ai/blog/how-to-evaluate-speaker-diarization-performance
   > Learn how to evaluate speaker diarization systems using DER, WDER, and JER metrics, benchmark datasets, and real-world evaluation strategies.

## Фрагменты страниц

### https://arxiv.org/html/2307.11394v3

1Paderborn University, Germany
  
2NTT Corporation, Japan

# MeetEval: A Toolkit for Computation of Word Error Rates for Meeting Transcription Systems

Thilo von Neumann1, Christoph Boeddeker1, Marc Delcroix2, Reinhold Haeb-Umbach1

###### Abstract

MeetEval is an open-source toolkit to evaluate all kinds of meeting transcription systems.
It provides a unified interface for the computation of commonly used Word Error Rates (WERs), specifically cpWER, ORC-WER and MIMO-WER along other WER definitions.
We extend the cpWER computation by a temporal constraint to ensure that only words are identified as correct when the temporal alignment is plausible.
This leads to a better quality of the matching of the hypothesis string to the reference string that more closely resembles the actual transcription quality, and a system is penalized if it provides poor time annotations.
Since word-level timing information is often not available, we present a way to approximate exact word-level timings from segment-level timings (e.g., a sentence) and show that the approximation leads to a similar WER as a matching with exact word-level annotations.
At the same time, the time constraint leads to a speedup of the matching algorithm, which outweighs the additional overhead caused by processing the time stamps.

††address: ††email: vonneumann@nt.upb.de, boeddeker@nt.upb.de, marc.delcroix@ieee.org, haeb@nt.upb.de

Index Terms: speech recognition, word error rate, meeting transcription0

## 1 Introducti

### https://github.com/fgnt/meeteval

**7** Branches**9** Tags

## Latest commit

bd4e1a8 · Oct 14, 2026

## History

830 Commits

## Folders and files

## Repository files navigation

# MeetEval

### A meeting transcription evaluation toolkit

  



## Features

### Metrics for meeting transcription evaluation

* **Standard WER** for single utterances (Called SISO WER in MeetEval)  
  `meeteval-wer wer -r ref -h hyp`
* **Concatenated minimum-Permutation Word Error Rate (cpWER)**  
  `meeteval-wer cpwer -r ref.stm -h hyp.stm`
* **Optimal Reference Combination Word Error Rate (ORC WER)**  
  `meeteval-wer orcwer -r ref.stm -h hyp.stm`
* **Fast Greedy Approximation of Optimal Reference Combination Word Error Rate (greedy ORC WER)**  
  `meeteval-wer greedy_orcwer -r ref.stm -h hyp.stm`
* **Multi-speaker-input multi-stream-output Word Error Rate (MIMO WER)**  
  `meeteval-wer mimower -r ref.stm -h hyp.stm`
* **Time-Constrained Multi-speaker-input multi-stream-output Word Error Rate (tcMIMO WER)**  
  `meeteval-wer tcmimower -r ref.stm -h hyp.stm --collar 5`
* **Time-Constrained minimum-Permutation Word Error Rate (tcpWER)**  
  `meeteval-wer tcpwer -r ref.stm -h hyp.stm --collar 5`
* **Time-Constrained Optimal Reference Combination Word Error Rate (tcORC WER)**  
  `meeteval-wer tcorcwer -r ref.stm -h hyp.stm --collar 5`
* **Fast Greedy Approximation of Time-Constrained Optimal Reference Combination Word Error Rate (greedy tcORC WER)**  
  `meeteval-wer greedy_tcorcwer -r ref.stm -h hyp.stm --collar 5`
* **Diarizati
