# Поиск: GigaAM official streaming RNNT Vosk Russian speech recognition model hardware license weights documentation

Дата: 2026-11-17
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. File size: 645 Bytes — https://huggingface.co/alphacep/vosk-model-streaming-ru/blame/83bbf6f40059480e96251be8aed3d32bc7c80c33/README.md
   > File size: 645 Bytes

|  |  |  |
| --- | --- | --- |
| ``` 83bbf6f                                                                         ``` | ``` 1 ```  ``` 2 ```  ``` 3 ```  ``` 4 ```  ``` 5 ```  ``` 6 ```  ``` 7 ```  ``` 8 ```  ``` 9 ```  ``` 10 ```  ``` 11 ```  ``` 12 ```  ``` 13 ```  ``` 14 `
2. # Electrical Engineering and Systems Science > Audio and Speech Processing — https://arxiv.org/abs/2609.02812
   > # Electrical Engineering and Systems Science > Audio and Speech Processing

[Submitted on 2 Sep 2026 (v1), last revised 10 Sep 2026 (this version, v2)]

# Title:VibeVoice-ASR-Streaming Technical Report

View a PDF of the paper titled VibeVoice-ASR-Streaming Technical Report, by Yujie Tu and 13 other
3. nshmyrevgmail commited on — https://huggingface.co/alphacep/vosk-model-small-streaming-uz/commit/ead769744f9f71955db00a7b8685143e2f1b88c7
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
4. # Streaming evaluation¶ — https://sibnn.github.io/asr_eval/guide_streaming_evaluation.html
   > # Streaming evaluation¶

Streaming speech recognition system can be evaluated by a variety of parameters:

1. Final WER/CER.
2. Latency induced by calculations.
3. Latency induced by accumulating context, where the model refuses to emit a word until accumulates enough audio frames, even with infinit
5. # asreval: Algorithms and tools for multi-reference and streaming speech recognition evaluation — https://arcxiv.org/abs/2601.20992
   > # asreval: Algorithms and tools for multi-reference and streaming speech recognition evaluation

Oleg Sedukhin, Andrey Kostin

## Abstract

We propose several improvements to the speech recognition evaluation. First, we propose a string alignment algorithm that supports both multi-reference labeling
6. Papers — https://huggingface.co/papers/2609.02812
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
7. # Online Streaming End-to-End Neural Diarization Handling Overlapping Speech and Flexible Numbers of Speakers — https://arxiv.org/html/2101.08473v2
   > # Online Streaming End-to-End Neural Diarization Handling Overlapping Speech and Flexible Numbers of Speakers

###### Abstract

We propose a streaming diarization method based on an end-to-end neural diarization (EEND) model, which handles flexible numbers of speakers and overlapping speech. In our 
8. # The USTC-NERCSLIP Systems for the CHiME-8 MMCSG Challenge — https://arxiv.org/html/2410.05986v1
   > # The USTC-NERCSLIP Systems for the CHiME-8 MMCSG Challenge

###### Abstract

In the two-person conversation scenario with one wearing smart glasses, transcribing and displaying the speaker’s content in real-time is an intriguing application, providing a priori information for subsequent tasks such 
9. # Electrical Engineering and Systems Science > Audio and Speech Processing — https://doi.org/10.48550/arxiv.2107.02852
   > # Electrical Engineering and Systems Science > Audio and Speech Processing

[Submitted on 6 Jul 2021 (v1), last revised 17 Sep 2021 (this version, v2)]

# Title:A Comparative Study of Modular and Joint Approaches for Speaker-Attributed ASR on Monaural Long-Form Audio

View a PDF of the paper titled 
10. Back to Articles — https://huggingface.co/blog/nvidia/nemotron-diarization
   > Back to Articles

# **Know Who Spoke When: Build Real-Time, Multi-Speaker AI with NVIDIA Nemotron 3 Diarization**

Community Article

Published
September 23, 2026

Upvote

73

 

## *Turn overlapping conversations into speaker-aware data with one open-weight, 100M-parameter model - ranked #1 in Voic

## Фрагменты страниц

### https://huggingface.co/alphacep/vosk-model-small-streaming-uz/commit/ead769744f9f71955db00a7b8685143e2f1b88c7

nshmyrevgmail commited on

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
| 1 | --- |
|  |
|  |
| 2 | license: apache-2.0 |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
| 3 | --- |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |
|  |

|  |
| --- |
|  |
| 1 | --- |
| 2 | + language: |
| 3 | + - uz |
| 4 | license: apache-2.0 |
| 5 | + tags: |
| 6 | + - audio |
| 7 | + - automatic-speech-recognition |
| 8 | + - speech |
| 9 | + - sherpa-onnx |
| 10 | + - vosk |
| 11 | + datasets: |
| 12 | + - issai/Uzbek\_Speech\_Corpus |
| 13 | + - fsicoli/common\_voice\_22\_0 |
| 14 | + - DavronSherbaev/uzbekvoice |
| 15 | + metrics: |
| 16 | + - wer |
| 17 | + pipeline\_tag: automatic-speech-recognition |
| 18 | + model-index: |
| 19 | + - name: Vosk Uzbek Small Speech Recognition Model |
| 20 | + results: |
| 21 | + - task: |
| 22 | + type: automatic-speech-recognition |
| 23 | + name: Automatic Speech Recognition |
| 24 | + dataset: |
| 25 | + name: FLEURS Uzbek |
| 26 | + type: google/fleurs |
| 27 | + config: uz\_uz |
| 28 | + split: test |
| 29 | + metrics: |
| 30 | + - type: wer |
| 31 | + value: 31.02 |
| 32 | + name: Test WER |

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
