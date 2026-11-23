# Поиск: SURT streaming unmixing recognition transducer speaker attributed ASR Raj original paper AMI evaluation

Дата: 2026-11-17
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. # Electrical Engineering and Systems Science > Audio and Speech Processing — https://arxiv.org/abs/2609.02812
   > # Electrical Engineering and Systems Science > Audio and Speech Processing

[Submitted on 2 Sep 2026 (v1), last revised 10 Sep 2026 (this version, v2)]

# Title:VibeVoice-ASR-Streaming Technical Report

View a PDF of the paper titled VibeVoice-ASR-Streaming Technical Report, by Yujie Tu and 13 other
2. # Electrical Engineering and Systems Science > Audio and Speech Processing — https://doi.org/10.48550/arxiv.2107.02852
   > # Electrical Engineering and Systems Science > Audio and Speech Processing

[Submitted on 6 Jul 2021 (v1), last revised 17 Sep 2021 (this version, v2)]

# Title:A Comparative Study of Modular and Joint Approaches for Speaker-Attributed ASR on Monaural Long-Form Audio

View a PDF of the paper titled 
3. Papers — https://huggingface.co/papers/2609.02812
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
4. # The USTC-NERCSLIP Systems for the CHiME-8 MMCSG Challenge — https://arxiv.org/html/2410.05986v1
   > # The USTC-NERCSLIP Systems for the CHiME-8 MMCSG Challenge

###### Abstract

In the two-person conversation scenario with one wearing smart glasses, transcribing and displaying the speaker’s content in real-time is an intriguing application, providing a priori information for subsequent tasks such 
5. Back to Articles — https://huggingface.co/blog/nvidia/nemotron-diarization
   > Back to Articles

# **Know Who Spoke When: Build Real-Time, Multi-Speaker AI with NVIDIA Nemotron 3 Diarization**

Community Article

Published
September 23, 2026

Upvote

73

 

## *Turn overlapping conversations into speaker-aware data with one open-weight, 100M-parameter model - ranked #1 in Voic
6. # Online Streaming End-to-End Neural Diarization Handling Overlapping Speech and Flexible Numbers of Speakers — https://arxiv.org/html/2101.08473v2
   > # Online Streaming End-to-End Neural Diarization Handling Overlapping Speech and Flexible Numbers of Speakers

###### Abstract

We propose a streaming diarization method based on an end-to-end neural diarization (EEND) model, which handles flexible numbers of speakers and overlapping speech. In our 
7. SPEAKER ATTRIBUTED AUTOMATIC SPEECH RECOGNITION  — https://arxiv.org/pdf/2604.11269
   > SPEAKER ATTRIBUTED AUTOMATIC SPEECH RECOGNITION 
USING SPEECH AWARE LLMS 
 
Hagai Aronowitz*, Zvi Kons*, Avihu Dekel, George Saon, Ron Hoory 
 
IBM Research 
 
 
 Core contributors 
ABSTRACT 
 
Speaker-Attributed Automatic Speech Recognition (SAA) 
enhances traditional ASR systems by incorporating 
8. Get trending papers in your email inbox once a day! — https://huggingface.co/papers?q=ASR%20evaluation
   > Get trending papers in your email inbox once a day!

Get trending papers in your email inbox!

Subscribe

### What is lost in Normalization? Exploring Pitfalls in Multilingual ASR Model Evaluations

This paper explores the pitfalls in evaluating multilingual automatic speech recognition (ASR) models
9. # Streaming evaluation¶ — https://sibnn.github.io/asr_eval/guide_streaming_evaluation.html
   > # Streaming evaluation¶

Streaming speech recognition system can be evaluated by a variety of parameters:

1. Final WER/CER.
2. Latency induced by calculations.
3. Latency induced by accumulating context, where the model refuses to emit a word until accumulates enough audio frames, even with infinit
10. # What Is NVIDIA Nemotron 3.5 ASR? The Streaming Speech-to-Text Model Explained — https://www.mindstudio.ai/blog/what-is-nvidia-nemotron-3-5-asr
   > # What Is NVIDIA Nemotron 3.5 ASR? The Streaming Speech-to-Text Model Explained

NVIDIA Nemotron 3.5 ASR is a 600M streaming model supporting 40 languages with cache-aware architecture. Learn how it works and when to use it.

## A New Generation of Real-Time Transcription

Speech recognition has bee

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

### https://huggingface.co/papers/2609.02812

Papers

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

A streaming, LLM-based end-to-end model unifies speaker-attributed speech recognition and diarization for low-latency real-time applications.

Generated by thinkingmachines/Inkling-Small

Traditional speaker-attributed ASR systems treated ASR and speaker diarization as two separate tasks. Recently, end-to-end models such as VibeVoice-ASR have unified the two tasks within a single model. However, existing unified models still mainly support offline recognition, making it difficult to meet the low-latency requirements of real-time voice assistants and agents. To tackle this issue, we present VibeVoice-ASR-Streaming, one of the first LLM-based end-to-end approaches to streaming speaker-attributed ASR. It interleaves fixed-size audio chunks, a small amount of lookahead audio and previous text. This allows the model to produce ''who said what'' as speech arrives, without a separate diarization stage. For transcription accuracy, our 7B model achieves the lowest average WER/CER across five evaluation sets. For speaker attribution, it achieves the best or tied-best on 12 of 13 evaluation settings. We release the 1.5B and 7B model weights together with inference code.

View arXiv page View PDF     Add to collection

    

### Community

zzliang

   Paper submitter
