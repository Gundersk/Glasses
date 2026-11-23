# Поиск: CHiME-8 MMCSG speaker-attributed ASR official challenge page cpWER WDER definition results

Дата: 2026-11-15
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. Results — https://chimechallenge.org/challenges/chime8/task1/results
   > | Rank | Team Name | System Tag | macro DER (%) (eval) | macro tcpWER (%) (eval) | macro cpWER (%) (eval) | macro DER (%) (dev) | macro tcpWER (%) (dev) | macro cpWER (%) (dev) |
2. The USTC-NERCSLIP Systems for the CHiME-8 MMCSG Challenge — https://arxiv.org/html/2410.05986v1
   > Besides, we incorporate the IMU unit data with audio data, to assist multi-modal ASR architecture for capturing the useful information embedded in IMU unit data for speech recognition. Experimental results show the efficiency of the proposed audio-only and multi-modal ASR model in streaming speech r
3. The CHiME-8 MMCSG Challenge: Multi-modal conversations in smart glasses — https://isca-archive.org/chime_2024/zmolikova24_chime.html
   > challenge, we will evaluate speaker-attributed speech recognition systems on both multi-talker word error rate and algorithmic latency. To assist the challenge participants, we are providing two
4. Results | CHiME Challenges and Workshops — https://www.chimechallenge.org/challenges/chime8/task3/results
   > On the page below, we present the results of all submitted systems compared to the baseline we published for the challenge. We would like to thank all participants for their entries, which have not only improved the performance of the systems, but also proposed some interesting methodologies to addr
5. CHiME-8 Task 3 - MMCSG — https://chimechallenge.org/challenges/chime8/task3/index
   > recorded with [**smart Aria glasses**](https://www.projectaria.com/). The goal is to obtain **speaker-attributed transcriptions** in **streaming fashion**, using **audio**, **video**, and
6. Multi-modal Streaming ASR in Cross-talk Scenario for Smart ... — https://ieeexplore.ieee.org/abstract/document/10889243
   > In the MMCSG task of the CHiME-8 Challenge, achieving real-time speaker-attributed transcriptions with limited multi-modal data presents significant challenges. To cope with the problem, we propose a novel ASR framework that leverages both audio-only and multi-modal inputs in a streaming fashion. Fo
7. chime_poster — https://chimechallenge.org/workshops/chime2024/papers/5_poster.pdf
   > •
FastConformer RNN-T architecture
8. GitHub - facebookresearch/MMCSG: This repository contains the baseline system for CHiME-8 MMCSG challenge focusing on transcribing both sides of a conversation where one participant is wearing smart glasses equipped with a microphone array and camera. — https://github.com/facebookresearch/MMCSG
   > | ATTR [%] |
| 0.15 | 17.9 | 1.7 | 4.2 | 10.5 | 1.6 | 24.4 | 2.6 | 7.3 | 12.3 | 2.2 |
| 0.34 | 15.0 | 1.4 | 3.9 | 8.4 | 1.4 | 21.4 | 2.2 | 7.2 | 10.1 | 1.8 |
| 0.62 | 14.3 | 1.3 | 3.8 | 7.9 | 1.3 |
9. Who Said What, and Will It Be Remembered? Evaluating Persistent Speaker Attribution Across Meetings — https://doi.org/10.48550/arxiv.2609.39344
   > We evaluate five commercial diarize-then-identify cascades and two open academic baselines on CHiME-8 NOTSOFAR in clean and fixed noise-augmented conditions, plus CHiME-6. SI-cpWER, cpWER,
10. MMCSG/README.md at main · facebookresearch/MMCSG — https://github.com/facebookresearch/MMCSG/blob/main/README.md
   > [%] |
| 0.15 | 17.9 | 1.7 | 4.2 | 10.5 | 1.6 | 24.4 | 2.6 | 7.3 | 12.3 | 2.2 |
| 0.34 | 15.0 | 1.4 | 3.9 | 8.4 | 1.4 | 21.4 | 2.2 | 7.2 | 10.1 | 1.8 |
| 0.62 | 14.3 | 1.3 | 3.8 | 7.9 | 1.3 | 20.3 |

## Фрагменты страниц

### https://ieeexplore.ieee.org/abstract/document/10889243

### IEEE Account

* Change Username/Password
* Update Address

### Purchase Details

### Profile Information

### Need Help?

* **US & Canada:** +1 800 678 4333
* **Worldwide:**  +1 732 981 0060
* Contact & Support

A not-for-profit organization, IEEE is the world's largest technical professional organization dedicated to advancing technology for the benefit of humanity.  
© Copyright 2026 IEEE - All rights reserved. Use of this web site signifies your agreement to the terms and conditions.

### https://arxiv.org/html/2410.05986v1

# The USTC-NERCSLIP Systems for the CHiME-8 MMCSG Challenge

###### Abstract

In the two-person conversation scenario with one wearing smart glasses, transcribing and displaying the speaker’s content in real-time is an intriguing application, providing a priori information for subsequent tasks such as translation and comprehension. Meanwhile, multi-modal data captured from the smart glasses is scarce. Therefore, we propose utilizing simulation data with multiple overlap rates and a one-to-one matching training strategy to narrow down the deviation for the model training between real and simulated data. In addition, combining IMU unit data in the model can assist the audio to achieve better real-time speech recognition performance.

Index Terms: speech recognition, streaming system, multi-modal conversation scenario, smart glasses

## 1 Introduction

In recent years, with the development of deep learning, automatic speech recognition (ASR) has made rapid progress [1], especially end-to-end (E2E) speech recognition models that have surpassed traditional models (with separate acoustic, pronunciation, and language model components). To address the issue of inconsistency between the length of the speech sequence and the output sequence, end-to-end speech recognition techniques can be typically categorized as follows: connectionist temporal classification (CTC) [2], recurrent neural network transducer (RNN-T) [3], and attention-based approaches [4, 5, 6] are the most prominent appr
