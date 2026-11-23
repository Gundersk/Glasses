# Поиск: speech recognition diarization pretrained model weights code dataset licenses official documentation

Дата: 2026-11-16
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. pyannote/pyannote-audio: Neural building blocks for ... — https://github.com/pyannote/pyannote-audio
   > pyannote.audio is an open-source toolkit written in Python for speaker diarization. it comes with state-of-the-art pretrained models and pipelines,
2. DASHA: Diarization-Aware Speech-LLM ASR for ... — https://arxiv.org/html/2603.06373v2
   > An Open Source Dataset for Speech Enhancement, Separation, Recognition and Speaker Diarization in Conference Scenario.
3. README.md · OpenMOSS-Team/MOSS-Transcribe-Diarize at main — https://huggingface.co/OpenMOSS-Team/MOSS-Transcribe-Diarize/blob/main/README.md
   > The model weights and remote-code model files are loaded from this Hugging Face repository.

MOSS-Transcribe-Diarize 0.9B is licensed under the Apache License 2.0.
4. Best Open source Speech to text+ diarization models — https://www.reddit.com/r/LocalLLaMA/comments/1khs34q/best_open_source_speech_to_text_diarization_models/
   > Whisper + pyannote-audio. Popular combo where Whisper handles transcription and pyannote does diarization. Requires some setup and separate ...
5. Speaker Diarization: An Introductory Overview - Medium — https://lajavaness.medium.com/speaker-diarization-an-introductory-overview-c070a3bfea70
   > Speaker diarization is the process of automatically identifying and segmenting an audio recording into distinct speech segments, ...
6. Top 8 speaker diarization libraries and APIs in 2026 — https://www.assemblyai.com/blog/top-speaker-diarization-libraries-and-apis
   > Compare the 8 best speaker diarization APIs and open-source libraries on DER, cpWER, streaming support and price, with Nov 2026 benchmarks.
7. huggingface.co/BUT-FIT/diarizen-wavlm-large-s80-md-origin/raw/d76033d970fc8f3bcb9895d25b3f5057179c7ce1/README.md — https://huggingface.co/BUT-FIT/diarizen-wavlm-large-s80-md-origin/raw/d76033d970fc8f3bcb9895d25b3f5057179c7ce1/README.md
   > # load pre-trained model
diar_pipeline = DiariZenPipeline.from_pretrained("BUT-FIT/diarizen-wavlm-large-s80-md")
# apply diarization pipeline
diar_results = diar_pipeline('audio.wav')
8. huggingface.co/BUT-FIT/diarizen-wavlm-base-s80-md/raw/refs/pr/2/README.md — https://huggingface.co/BUT-FIT/diarizen-wavlm-base-s80-md/raw/refs%2Fpr%2F2/README.md
   > ## License
- **Source code**: MIT (see the [project’s GitHub repository](https://github.com/BUTSpeechFIT/DiariZen)).
- **Model weights**: CC BY-NC 4.0 (non-commercial).
- Rationale: some training
9. Speaker Diarization Using Pretrained AI Models — https://www.mathworks.com/help/audio/ug/speaker-diarization-using-pretrained-ai-models.html
   > Speaker diarization is the process of partitioning an audio signal into segments according to speaker identity. It answers the question "who spoke when?
10. pyannote/speaker-diarization — https://huggingface.co/pyannote/speaker-diarization
   > Automatic Speech Recognition model. Download, explore files and run it on Hugging Face. Instructions to use pyannote/speaker-diarization with libraries, ...

## Фрагменты страниц

### https://arxiv.org/html/2603.06373v2

# DASHA: Diarization-Aware Speech-LLM ASR for Healthcare in Code-Switched Indic Doctor-Patient Conversations

###### Abstract

Extracting patients’ medical conditions from recorded primary-care conversations requires knowing who said what, which is difficult when speech is far-field, spontaneous, overlapping and code-switched. We study this problem on DISPLACE-M, a corpus of Hindi–English (Hinglish) doctor–patient conversations, and propose DASHA, a modular cascade of diarization, speaker-attributed ASR (SA-ASR) and LLM-based extraction. An end-to-end neural diarization with vector clustering (EEND-VC) system built on a multilingual w2v-BERT 2.0 encoder reduces DER from 9.31% to 7.76%. A Qwen3-ASR model adapted to Hindi and the target domain, with Devanagari normalization, reduces tcpWER from 26.78% to 19.27%, and to 18.59% with optional LLM correction. A module-swap analysis shows that better diarization improves extraction only when paired with the adapted ASR. On code-switched words, the multilingual encoder roughly halves speaker confusion. DASHA sets a new state of the art for two-speaker, code-switched Hindi SA-ASR and ranked first among 25 participants in the DISPLACE-M challenge.

###### Index Terms:

speaker diarization, speaker-attributed ASR, code-switching, medical conversations, information extraction

## 1 Introduction

Automatic documentation of clinical encounters has progressed rapidly, but most work targets monolingual English interactions [5, 14] and often 

### https://huggingface.co/pyannote/speaker-diarization

### Instructions to use pyannote/speaker-diarization with libraries, inference providers, notebooks, and local apps. Follow these links to get started.

* Libraries
* pyannote.audio

  How to use pyannote/speaker-diarization with pyannote.audio:

  ```
  from pyannote.audio import Pipeline pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization") # inference on the whole file pipeline("file.wav") # inference on an excerpt from pyannote.core import Segment excerpt = Segment(start=2.0, end=5.0) from pyannote.audio import Audio waveform, sample_rate = Audio().crop("file.wav", excerpt) pipeline({"waveform": waveform, "sample_rate": sample_rate})
  ```
* Notebooks
* Google Colab
* Kaggle

## You need to agree to share your Hugging Face information to access this model

This repository is publicly accessible, but you have to accept the conditions to access its files and content.

The collected information will help acquire a better knowledge of pyannote.audio userbase and help its maintainers apply for grants to improve it further. If you are an academic researcher, please cite the relevant papers in your own publications using the model. If you work for a company, please consider contributing back to pyannote.audio development (e.g. through unrestricted gifts). We also provide scientific consulting services around speaker diarization and machine listening.

Log in or Sign Up to review the conditions and access this model content.

Using this open-source model in producti
