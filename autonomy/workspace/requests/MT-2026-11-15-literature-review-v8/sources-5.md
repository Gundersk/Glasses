# Поиск: online offline speaker diarization EEND diart Sortformer speaker label stability original paper

Дата: 2026-11-16
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. Online End-To-End Neural Diarization with Speaker- ... — https://www.researchgate.net/publication/350395585_Online_End-To-End_Neural_Diarization_with_Speaker-Tracing_Buffer
   > This paper presents a streaming extension for the Sortformer speaker diarization framework, whose key property is the arrival-time ordering of output speakers.
2. End-to-end Online Speaker Diarization with Target ... — https://www.alphaxiv.org/abs/2310.08696
   > This paper proposes an online target speaker voice activity detection system for speaker diarization tasks, which does not require a priori ...
3. Streaming Sortformer: Speaker Cache-Based Online Speaker Diarization with Arrival-Time Ordering — https://arxiv.org/html/2507.18446v1
   > This paper presents a streaming extension for the Sortformer speaker diarization framework, whose key property is the arrival-time ordering of output speakers. The proposed approach employs an
4. arxiv.org/pdf/2006.02616v1 — http://arxiv.org/pdf/2006.02616v1
   > Online End-to-End Neural Diarization with Speaker-Tracing Buffer
5. arxiv.org/pdf/2006.02616v2 — https://arxiv.org/pdf/2006.02616v2
   > and Speech Processing, Johns Hopkins University
ABSTRACT
This paper proposes a novel online speaker diarization al-
gorithm based on a fully supervised self-attention mech-
anism (SA-EEND).
6. arxiv.org/pdf/2111.13803v1 — https://arxiv.org/pdf/2111.13803v1
   > ONLINE SPEAKER DIARIZATION WITH GRAPH-BASED LABEL GENERATION
Yucong Zhang1∗, Qinjian Lin2, Weiqing Wang1, Lin Yang2, Xuyang Wang2, Junjie Wang2, Ming Li1,3†
7. Models — NeMo-Speech — https://docs.nvidia.com/nemo/speech/3.0.0/asr/speaker_diarization/models.html
   > Sortformer is a Transformer encoder-based end-to-end speaker diarization model that generates predicted speaker labels directly from input audio clips. We ...
8. arxiv.org/pdf/2310.08696 — https://arxiv.org/pdf/2310.08696
   > a block-wise EEND-EDA (BW-EDA-EEND)
which uses hidden states in previous blocks to generate at-
tractors in a sequential manner. Another approach to tackle the
issue of speaker permutation
9. arxiv.org/pdf/2310.08696v1 — https://arxiv.org/pdf/2310.08696v1
   > a block-wise EEND-EDA (BW-EDA-EEND)
which uses hidden states in previous blocks to generate at-
tractors in a sequential manner. Another approach to tackle the
issue of speaker permutation
10. Implementing Speech-to-Text with Speaker Diarization — https://vast.ai/article/whisper-pyannote-sortformer-diarization-vast?srsltid=AYCX9vJUKy4cKQAYlSFS7e8aFC8ugJEoSIc8vMAX4WjSFYxqf4ZI8nRl
   > Today we'll explore two leading open source speaker diarization technologies: Pyannote Audio and NVIDIA's Sortformer.

## Фрагменты страниц

### https://arxiv.org/html/2507.18446v1

Medennikov Park Wang Huang Dhawan Wang Balam Ginsburg nocounter]NVIDIAUSA

# Streaming Sortformer: Speaker Cache-Based Online Speaker Diarization with Arrival-Time Ordering

###### Abstract

This paper presents a streaming extension for the Sortformer speaker diarization framework, whose key property is the arrival-time ordering of output speakers. The proposed approach employs an Arrival-Order Speaker Cache (AOSC) to store frame-level acoustic embeddings of previously observed speakers. Unlike conventional speaker-tracing buffers, AOSC orders embeddings by speaker index corresponding to their arrival time order, and is dynamically updated by selecting frames with the highest scores based on the model’s past predictions. Notably, the number of stored embeddings per speaker is determined dynamically by the update mechanism, ensuring efficient cache utilization and precise speaker tracking. Experiments on benchmark datasets confirm the effectiveness and flexibility of our approach, even in low-latency setups. These results establish Streaming Sortformer as a robust solution for real-time multi-speaker tracking and a foundation for streaming multi-talker speech processing.

###### keywords

streaming speaker diarization, EEND, speaker cache, Sortformer, arrival-time ordering

## 1 Introduction

As the accuracy of Automatic Speech Recognition (ASR) systems continues to improve, the demand for robust speaker diarization frameworks has grown significantly. This has spurred increasi
