# Поиск: streaming diarization comparison pyannote speaker-diarization-3.1 sherpa-onnx streaming zipformer CPU hardware requirements latency

Дата: 2026-11-15
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. From research to production: building Streaming Diarization — https://pyannote.ai/blog/how-we-built-streaming-diarization
   > windows comparable in size to batch inference, then keeps only the slice of each result relevant to the present. That dependency on past context forces the system to look far back in time, which
2. Top 8 speaker diarization libraries and APIs in 2026 — https://www.assemblyai.com/blog/top-speaker-diarization-libraries-and-apis
   > Compare the 8 best speaker diarization APIs and open-source libraries on DER, cpWER, streaming support and price, with Nov 2026 benchmarks.
3. pyannote/speaker-diarization-3.1 · Hugging Face — https://huggingface.co/pyannote/speaker-diarization-3.1
   > ### Processing on GPU
`pyannote.audio` pipelines run on CPU by default. You can send them to GPU with the following lines:
```python
import torch
pipeline.to(torch.device("cuda"))
```
4. Benchmarking Diarization Models — https://arxiv.org/html/2509.26177v1
   > Overall, we find that PyannoteAI achieves the best performance at 11.2% DER, while DiariZen provides a competitive open-source alternative at ...
5. Speaker Diarization with Pyannote — https://docs.vast.ai/examples/transcription/speaker-diarization-pyannote
   > Pyannote’s speaker diarization model is efficient and runs on modest hardware:
- **GPU**: RTX 3060, 4060, or similar
- **VRAM**: 6-8GB
- **System RAM**: 8-16GB
- **Storage**: 10GB minimum
- **CUDA**:
6. FASTDIAR: Frame-level speaker encoder for Streaming Diarization — https://doi.org/10.48550/arxiv.2610.02941
   > recurring trade-offs. Streaming Sortformer [23] keeps an arrival-order speaker cache and is accurate, but it is capped at four speakers and its 117.7M parameters are too slow on CPU. The
7. I built a CPU-only speaker diarization library: it is ~7× faster than pyannote with comparable DER — https://reddit.com/r/speechtech/comments/1rit76u/i_built_a_cpuonly_speaker_diarization_library_it
   > CPU-only, but takes <1% of total time so it doesn't matter
Could it match pyannote on GPU? Honestly, probably not beat it — pyannote's neural segmentation model is highly optimized for GPU inference.
8. README.md · litert-community/Speaker-Diarization-LiteRT at 2aa6a351a08cfdaa09133a707eac0642ddba91a4 — https://huggingface.co/litert-community/Speaker-Diarization-LiteRT/blob/2aa6a351a08cfdaa09133a707eac0642ddba91a4/README.md
   > 108 / 108 | ~1.2 ms |
| TFLite `benchmark_model` (`TfLiteGpuDelegateV2`) | GPU (OpenCL) | 108 / 108 | 21.5 ms |
| TFLite `benchmark_model` | CPU (XNNPACK, 4 threads) | — | XNNPACK declined the graph |
9. polyvoice/docs/COMPETITORS.md at master · ekhodzitsky/polyvoice — https://github.com/ekhodzitsky/polyvoice/blob/master/docs/COMPETITORS.md
   > | **diart** | 1 988 | Python / PyTorch / RxPY | MIT | pyannote gated | Real-time streaming diarization, DER 16.8% on VoxConverse | CPU-first, no Python/HF token, Rust-native |
10. FASTDIAR: FrAme-level speaker encoder for STreaming DIARization — https://arxiv.org/html/2610.02941
   > | RTF | VoxConverse | RAMC |
| ReDimNet2-B6-S | 12.3M | 4.85 | 14.79 | 27.97 |
|---|---|---|---|---|
| Small | 2.7M | 0.05 | 16.49 | 31.59 |
| Medium | 4.6M | 0.09 | 14.06 | 24.21 |
| Large (FASTDIAR)

## Фрагменты страниц

### https://huggingface.co/pyannote/speaker-diarization-3.1

### Instructions to use pyannote/speaker-diarization-3.1 with libraries, inference providers, notebooks, and local apps. Follow these links to get started.

* Libraries
* pyannote.audio

  How to use pyannote/speaker-diarization-3.1 with pyannote.audio:

  ```
  from pyannote.audio import Pipeline pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-3.1") # inference on the whole file pipeline("file.wav") # inference on an excerpt from pyannote.core import Segment excerpt = Segment(start=2.0, end=5.0) from pyannote.audio import Audio waveform, sample_rate = Audio().crop("file.wav", excerpt) pipeline({"waveform": waveform, "sample_rate": sample_rate})
  ```
* Notebooks
* Google Colab
* Kaggle

## You need to agree to share your Hugging Face information to access this model

This repository is publicly accessible, but you have to accept the conditions to access its files and content.

The collected information will help acquire a better knowledge of pyannote.audio userbase and help its maintainers improve it further. Though this pipeline uses MIT license and will always remain open-source, we will occasionnally email you about premium pipelines and paid services around pyannote.

Log in or Sign Up to review the conditions and access this model content.

Using this open-source model in production?  
Consider switching to pyannoteAI for better and faster options.

# 🎹 Speaker diarization 3.1

This pipeline is the same as

```
pyannote/speaker-diarization-3.0
```

exc

### https://reddit.com/r/speechtech/comments/1rit76u/i_built_a_cpuonly_speaker_diarization_library_it

r/speechtech
 8mo ago 

u/loookashow

# I built a CPU-only speaker diarization library: it is ~7× faster than pyannote with comparable DER



Hi all,

I'd like to share a technical write-up about **diarize** - an open-source speaker diarization library I’ve been working on and released last weekend. (honestly, I hope you had more fun this weekend than I did).

diarize is focused specifically on **CPU-only performance**.

https://github.com/FoxNoseTech/diarize - Code (Apache 2.0)

https://foxnosetech.github.io/diarize/ - docs

**Benchmark setup**

* Dataset: VoxConverse (216 recordings, 1–20 speakers)
* Hardware: Apple M2 Max
* CPU only, models preloaded (warm start)
* Same evaluation protocol for both systems

**Results**

* **DER (VoxConverse):**

  + This library: **~10.8%**
  + pyannote (free models): ~11.2%
* **Speed (RTF):**

  + This library: **0.12** (~8× faster than real time)
  + pyannote (free models): **0.86**
* **10-minute recording:**

  + ~1.2 min vs ~8.6 min (pyannote)

**Speaker count estimation accuracy (VoxConverse)**

* 1–5 speakers: **87–97% within ±1**
* Degrades significantly for 8+ speakers (tends to underestimate)

**Pipeline**

* VAD: Silero VAD
* Speaker embeddings: WeSpeaker ResNet34 (256-dim, ONNX Runtime)
* Speaker count estimation:

  + fast single-speaker check
  + GMM + BIC model selection
  + local refinement around the selected hypothesis
* Clustering: spectral clustering
* Post-processing: short-segment reassignment, temporal merging

**Limi
