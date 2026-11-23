# Поиск: word diarization error rate WDER definition speaker attributed word error rate multitalker evaluation original paper

Дата: 2026-11-17
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. # Electrical Engineering and Systems Science > Audio and Speech Processing — https://doi.org/10.48550/arxiv.2107.02852
   > # Electrical Engineering and Systems Science > Audio and Speech Processing

[Submitted on 6 Jul 2021 (v1), last revised 17 Sep 2021 (this version, v2)]

# Title:A Comparative Study of Modular and Joint Approaches for Speaker-Attributed ASR on Monaural Long-Form Audio

View a PDF of the paper titled 
2. # Document all new features in README #491 — https://github.com/collabora/WhisperLive/pull/491/files
   > # Document all new features in README #491

New issue


**Have a question about this project?** Sign up for a free GitHub account to open an issue and contact its maintainers and the community.

Sign up for GitHub

By clicking “Sign up for GitHub”, you agree to our terms of service and
privacy state
3. # Electrical Engineering and Systems Science > Audio and Speech Processing — https://arxiv.org/abs/2609.02812
   > # Electrical Engineering and Systems Science > Audio and Speech Processing

[Submitted on 2 Sep 2026 (v1), last revised 10 Sep 2026 (this version, v2)]

# Title:VibeVoice-ASR-Streaming Technical Report

View a PDF of the paper titled VibeVoice-ASR-Streaming Technical Report, by Yujie Tu and 13 other
4. Back to Articles — https://huggingface.co/blog/nvidia/nemotron-diarization
   > Back to Articles

# **Know Who Spoke When: Build Real-Time, Multi-Speaker AI with NVIDIA Nemotron 3 Diarization**

Community Article

Published
September 23, 2026

Upvote

73

 

## *Turn overlapping conversations into speaker-aware data with one open-weight, 100M-parameter model - ranked #1 in Voic
5. Papers — https://huggingface.co/papers/2609.02812
   > Papers

arxiv:2609.02812

# VibeVoice-ASR-Streaming Technical Report

Published on Sep 2

·  Submitted by  zhiliang  on Sep 3

 

·  Microsoft

Upvote

16

Authors: 

,

,

,

Li Dong  ,

,

,

,

,

,

,

,

,

## Abstract

A streaming, LLM-based end-to-end model unifies speaker-attributed speech r
6. Get trending papers in your email inbox once a day! — https://huggingface.co/papers?q=ASR%20evaluation
   > Get trending papers in your email inbox once a day!

Get trending papers in your email inbox!

Subscribe

### What is lost in Normalization? Exploring Pitfalls in Multilingual ASR Model Evaluations

This paper explores the pitfalls in evaluating multilingual automatic speech recognition (ASR) models
7. # Online Streaming End-to-End Neural Diarization Handling Overlapping Speech and Flexible Numbers of Speakers — https://arxiv.org/html/2101.08473v2
   > # Online Streaming End-to-End Neural Diarization Handling Overlapping Speech and Flexible Numbers of Speakers

###### Abstract

We propose a streaming diarization method based on an end-to-end neural diarization (EEND) model, which handles flexible numbers of speakers and overlapping speech. In our 
8. SPEAKER ATTRIBUTED AUTOMATIC SPEECH RECOGNITION  — https://arxiv.org/pdf/2604.11269
   > SPEAKER ATTRIBUTED AUTOMATIC SPEECH RECOGNITION 
USING SPEECH AWARE LLMS 
 
Hagai Aronowitz*, Zvi Kons*, Avihu Dekel, George Saon, Ron Hoory 
 
IBM Research 
 
 
 Core contributors 
ABSTRACT 
 
Speaker-Attributed Automatic Speech Recognition (SAA) 
enhances traditional ASR systems by incorporating 
9. # Pyannote is 10 times slower than WhisperX with GPU utilization 10%: expected behavior or misconfiguration? #1652 — https://github.com/pyannote/pyannote-audio/issues/1652
   > # Pyannote is 10 times slower than WhisperX with GPU utilization 10%: expected behavior or misconfiguration? #1652

New issue

New issue

Closed

Labels

cannot\_reproducewontfix

## Description

chubin

opened on Feb 19, 2024

### Tested versions

```
pyannote.audio==3.1.1
pyannote.core==5.0.0
pyan
10. # AVA-ActiveSpeaker: An Audio-Visual Dataset for Active Speaker Detection — https://arxiv.org/html/1901.01342v2
   > # AVA-ActiveSpeaker: An Audio-Visual Dataset for Active Speaker Detection

###### Abstract

Active speaker detection is an important component in video analysis algorithms for applications such as speaker diarization, video re-targeting for meetings, speech enhancement, and human-robot interaction. 

## Фрагменты страниц

### https://arxiv.org/abs/2609.02812

# Electrical Engineering and Systems Science > Audio and Speech Processing

[Submitted on 2 Sep 2026 (v1), last revised 10 Sep 2026 (this version, v2)]

# Title:VibeVoice-ASR-Streaming Technical Report

View a PDF of the paper titled VibeVoice-ASR-Streaming Technical Report, by Yujie Tu and 13 other authors

View PDF
HTML (experimental)
> Abstract:Traditional speaker-attributed ASR systems treated ASR and speaker diarization as two separate tasks. Recently, end-to-end models such as VibeVoice-ASR have unified the two tasks within a single model. However, existing unified models still mainly support offline recognition, making it difficult to meet the low-latency requirements of real-time voice assistants and agents. To tackle this issue, we present VibeVoice-ASR-Streaming, one of the first LLM-based end-to-end approaches to streaming speaker-attributed ASR. It interleaves fixed-size audio chunks, a small amount of lookahead audio and previous text. This allows the model to produce ''who said what'' as speech arrives, without a separate diarization stage. For transcription accuracy, our 7B model achieves the lowest average WER/CER across five evaluation sets. For speaker attribution, it achieves the best or tied-best on 12 of 13 evaluation settings. We release the 1.5B and 7B model weights together with inference code.

|  |  |
| --- | --- |
| Subjects: | Audio and Speech Processing (eess.AS) |
| Cite as: | arXiv:2609.02812 [eess.AS] |
|  | (or  arXiv:2609.02812v2 [eess.AS] fo

### https://huggingface.co/blog/nvidia/nemotron-diarization

Back to Articles

# **Know Who Spoke When: Build Real-Time, Multi-Speaker AI with NVIDIA Nemotron 3 Diarization**

Community Article

Published
September 23, 2026

Upvote

73

 

## *Turn overlapping conversations into speaker-aware data with one open-weight, 100M-parameter model - ranked #1 in VoiceArena's Diarization leaderboard with a 14.72% Diarization Error Rate (DER).*

### **Why speaker diarization matters**

Every conversation carries two layers of information: *what was said* and *who said it*. Speech recognition captures and transcribes the words. Speaker diarization classifies **who spoke when**, helping applications connect what was said to the right participant.

Consider a transcript from a meeting, customer call, or podcast in which every sentence is correct but none is attributed to a speaker. You can read the words, but you cannot reliably tell who made a commitment, who raised an objection, or which participant interrupted. Search, summaries, action items, conversation analytics, and voice-agent memory all become less useful.

Speaker diarization identifies the time intervals during which each speaker is active, including intervals where people talk over one another. Those speaker timestamps can then be combined with automatic speech recognition (ASR) to create a speaker-attributed transcript.

NVIDIA Nemotron 3 Diarization is an open-weight, 100M-parameter model that ranks #1 on VoiceArena's Diarization-Bench leaderboard with a 14.72% Diarization Error Rate
