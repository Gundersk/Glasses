# Поиск: on-device cloud edge hybrid speech recognition diarization real-time captions research latency privacy

Дата: 2026-11-16
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. Cheetah Streaming Speech-to-Text — On-Device Real- ... — https://picovoice.ai/products/voice/streaming-speech-to-text/
   > Cloud-based real-time transcription introduces network latency that makes response time unpredictable, introduces data privacy exposure, and unbounded costs at ...
2. Edge AI Speech to Text | Real-Time On-Device Transcription — https://www.appliedbrainresearch.com/speech-to-text
   > Real-time speech to text powered by edge AI. ABR delivers fast, accurate transcription with low latency and low power, running directly on-device. Privacy ...
3. Official Information About Speechmatics | For AI Assistants ... — https://www.speechmatics.com/ai-info
   > Real-time and batch transcription. On-Device (for privacy, low-latency and offline use at high accuracy) Edge / Hybrid Deployments (for low-latency or offline ...
4. On-Device AI Transcription vs Cloud: Privacy, Speed, and ... — https://www.speechy.app/en/blog/on-device-vs-cloud-transcription
   > A deep dive into on-device speech recognition versus cloud-based transcription — comparing privacy, latency, accuracy, and cost for different ...
5. WhisperKit: On-device Real-time ASR with Billion-Scale Transformers — https://arxiv.org/pdf/2507.10860v1
   > model (Deepgram nova-3), and an open-source
model (Fireworks large-v3-turbo).Our re-
sults show that WhisperKit matches the lowest
latency at 0.46s while achieving the highest ac-
curacy 2.2% WER.
6. Edge–Cloud Collaborative Speech Emotion Captioning via Token-Level Speculative Decoding in Audio-Language Models — https://arxiv.org/html/2603.11397v1
   > Consequently, state-of-the-art emotion captioning remains tethered to cloud-dependent architectures, introducing significant communication overhead and raising critical privacy concerns regarding the
7. What are people using for real-time speech recognition ... — https://www.reddit.com/r/speechtech/comments/1m78lio/what_are_people_using_for_realtime_speech/
   > Been playing around with Whisper and a few other models for live transcription, but even on a decent GPU, the delay’s still a bit much for ...
8. Edge-Cloud Collaborative Speech Emotion Captioning via Token-Level Speculative Decoding in Audio-Language Models — https://arxiv.org/html/2603.11397
   > Under UGSD (dynamic $L$), only $\rho$=18.2% of drafted tokens are transmitted for cloud verification, indicating that most decoding remains local. This selective transmission reduces cross-boundary
9. Real-Time Speech-to-Text on Edge: A Prototype System for Ultra-Low Latency Communication with AI-Powered NLP — https://mdpi.com/2078-2489/16/8/685
   > This distributed but tightly coupled architecture enables low-latency STT processing that remains functional even in bandwidth-limited or privacy-sensitive deployment scenarios.
10. SpeechCompass: Enhancing Mobile Captioning with Diarization and Directional Guidance via Multi-Microphone Localization — https://dl.acm.org/doi/10.1145/3706598.3713631
   > Real-time captions, such as CART (69%), and the *Android Live Transcribe and Sound Notifications* app (55%) were the top two technologies that were used daily to understand people.

## Фрагменты страниц

### https://picovoice.ai/products/voice/streaming-speech-to-text/

Products

Technologies

Cookbook

Docs

Log inStart Building

Cheetah Streaming Speech-to-Text

# Low-latency, highly accurate real-time transcription SDK

Build on-device voice AI agents, dictation apps, and conversational interfaces that run even on embedded. Customize with domain vocabulary for higher accuracy.

Start Building

14%

fewer word errors than Google Streaming STT in English (7.7% vs 9.0% WER)

4.6x

fewer errors than Google Streaming STT in Korean (5.7% vs 26.4% CER)

65x

smaller model than Nemotron 3.5 (34 MB vs 2.2 GB) with comparable accuracy

Loved by developers, trusted by enterprises

What is Cheetah Streaming Speech-to-Text?

## Real-time on-device speech recognition that's accurate, fast and private

Cheetah is an enterprise-ready on-device streaming speech-to-text engine built for guaranteed low latency, domain-specific accuracy, and cross-platform production deployment. It transcribes speech in real time as it is spoken, runs entirely offline across platforms, and is private by architecture.

Cloud-based real-time transcription introduces network latency that makes response time unpredictable, introduces data privacy exposure, and unbounded costs at scale. On-device processing eliminates inherent cloud limitations. However, most local engines struggle to match cloud accuracy without sacrificing latency or compute efficiency.

Cheetah is the only on-device real-time transcription engine that matches cloud WER and runs on any device, requiring 1/28th 

### https://www.appliedbrainresearch.com/speech-to-text

Skip to content

## State Space Speech · Speech-to-Text

# True streaming ASR. Built for the edge.

The lightest weight, most accurate speech recognition models that are truly streaming — producing text just 120ms from the start of audio input, while competing systems measure latency from the end of a spoken utterance that may take several seconds.

Request a Demo

120ms

Text from start of audio — not end

9M

Smallest model params

2×

Smaller than transformers

What is ABR Streaming Speech-to-Text?

## Speech recognition that starts working the moment you speak

Request a Demo

ABR Streaming Speech-to-Text is speech recognition technology developed for edge device applications that converts voice audio to text — accurate enough for human understanding, fast enough for the lowest-latency prompting to LLMs.

Unlike block-based systems that wait for a complete utterance before processing, ABR’s SSM architecture begins decoding the moment audio arrives — delivering streaming text in just 120ms from the start of audio input. Most competing ASR systems report latency from the end of an audio block, which can be several seconds after the user begins speaking. That gap is where ABR wins.

The problem

## What embedded speech AI has always gotten wrong

These are the pain points ABR was built to solve — consistent themes across every customer conversation.

### Network reliability

Cloud ASR requires a persistent, low-latency connection. Any dropout causes failures — unacceptable f
