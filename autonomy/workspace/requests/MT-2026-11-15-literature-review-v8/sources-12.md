# Поиск: T-one Russian streaming ASR Conformer CTC original paper model card WER latency license CPU

Дата: 2026-11-17
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. # Streaming evaluation¶ — https://sibnn.github.io/asr_eval/guide_streaming_evaluation.html
   > # Streaming evaluation¶

Streaming speech recognition system can be evaluated by a variety of parameters:

1. Final WER/CER.
2. Latency induced by calculations.
3. Latency induced by accumulating context, where the model refuses to emit a word until accumulates enough audio frames, even with infinit
2. # Electrical Engineering and Systems Science > Audio and Speech Processing — https://arxiv.org/abs/2609.02812
   > # Electrical Engineering and Systems Science > Audio and Speech Processing

[Submitted on 2 Sep 2026 (v1), last revised 10 Sep 2026 (this version, v2)]

# Title:VibeVoice-ASR-Streaming Technical Report

View a PDF of the paper titled VibeVoice-ASR-Streaming Technical Report, by Yujie Tu and 13 other
3. # The USTC-NERCSLIP Systems for the CHiME-8 MMCSG Challenge — https://arxiv.org/html/2410.05986v1
   > # The USTC-NERCSLIP Systems for the CHiME-8 MMCSG Challenge

###### Abstract

In the two-person conversation scenario with one wearing smart glasses, transcribing and displaying the speaker’s content in real-time is an intriguing application, providing a priori information for subsequent tasks such 
4. Papers — https://huggingface.co/papers/2609.02812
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
5. File size: 645 Bytes — https://huggingface.co/alphacep/vosk-model-streaming-ru/blame/83bbf6f40059480e96251be8aed3d32bc7c80c33/README.md
   > File size: 645 Bytes

|  |  |  |
| --- | --- | --- |
| ``` 83bbf6f                                                                         ``` | ``` 1 ```  ``` 2 ```  ``` 3 ```  ``` 4 ```  ``` 5 ```  ``` 6 ```  ``` 7 ```  ``` 8 ```  ``` 9 ```  ``` 10 ```  ``` 11 ```  ``` 12 ```  ``` 13 ```  ``` 14 `
6. # What Is NVIDIA Nemotron 3.5 ASR? The Streaming Speech-to-Text Model Explained — https://www.mindstudio.ai/blog/what-is-nvidia-nemotron-3-5-asr
   > # What Is NVIDIA Nemotron 3.5 ASR? The Streaming Speech-to-Text Model Explained

NVIDIA Nemotron 3.5 ASR is a 600M streaming model supporting 40 languages with cache-aware architecture. Learn how it works and when to use it.

## A New Generation of Real-Time Transcription

Speech recognition has bee
7. # Online Streaming End-to-End Neural Diarization Handling Overlapping Speech and Flexible Numbers of Speakers — https://arxiv.org/html/2101.08473v2
   > # Online Streaming End-to-End Neural Diarization Handling Overlapping Speech and Flexible Numbers of Speakers

###### Abstract

We propose a streaming diarization method based on an end-to-end neural diarization (EEND) model, which handles flexible numbers of speakers and overlapping speech. In our 
8. nshmyrevgmail commited on — https://huggingface.co/alphacep/vosk-model-small-streaming-uz/commit/ead769744f9f71955db00a7b8685143e2f1b88c7
   > nshmyrevgmail commited on

Commit ·

ead7697

1
Parent(s): 83a0ab4

# Initial import

Browse files

1. README.md +51 -0
2. am-onnx/decoder.onnx +3 -0
3. am-onnx/encoder.onnx +3 -0
4. am-onnx/joiner.onnx +3 -0
5. lang/tokens.txt +500 -0

README.md
CHANGED

|  |
| --- |
| @@ -1,3 +1,54 @@ |
| 1 | --- 
9. Back to Articles — https://huggingface.co/blog/nvidia/nemotron-diarization
   > Back to Articles

# **Know Who Spoke When: Build Real-Time, Multi-Speaker AI with NVIDIA Nemotron 3 Diarization**

Community Article

Published
September 23, 2026

Upvote

73

 

## *Turn overlapping conversations into speaker-aware data with one open-weight, 100M-parameter model - ranked #1 in Voic
10. Get trending papers in your email inbox once a day! — https://huggingface.co/papers?q=ASR%20evaluation
   > Get trending papers in your email inbox once a day!

Get trending papers in your email inbox!

Subscribe

### What is lost in Normalization? Exploring Pitfalls in Multilingual ASR Model Evaluations

This paper explores the pitfalls in evaluating multilingual automatic speech recognition (ASR) models

## Фрагменты страниц

### https://sibnn.github.io/asr_eval/guide_streaming_evaluation.html

# Streaming evaluation¶

Streaming speech recognition system can be evaluated by a variety of parameters:

1. Final WER/CER.
2. Latency induced by calculations.
3. Latency induced by accumulating context, where the model refuses to emit a word until accumulates enough audio frames, even with infinite compute speed.
4. The dependency between average WER and time delta, if the system is able to correct previous transcription as more audio context comes.
5. Distributions, spikes and edge cases of the parameters described above.

In view of the diversity of all the streaming characteristics, we believe that diagramming is a good way to analyze a streaming system.

## StreamingASR interface¶

First, to unify evaluation,
we define a general input-output interface: the system accepts audio chunks labeled
by recording ID via input buffer, and emits strings labeled by recording ID and part
ID. When a new string is emitted, if the part ID matches that for one of the previous
parts, it replaces that part, otherwise the new string appended to the end of the
text. This allows a system to correct previously emitted words or sentences, if needed.
For the described interface, we develop a wrapper

```
StreamingASR
```

with input and output buffers, which
makes it easy to wrap any streaming ASR into our interface.

## Time remapping¶

To simulate real-time CPU/GPU loading (and thus a realistic latency) we need to send audio in real time. However, this leads to time spans when both the sender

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
