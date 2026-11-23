# Поиск: streaming ASR sherpa-onnx Vosk NVIDIA NeMo official documentation hardware requirements code model license

Дата: 2026-11-16
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. sherpa-onnx/scripts/nemo/nemotron-3.5-asr-streaming-0.6b/README.md at 32fa69e52bffe6c8b1e8c2285dc8150a614eb1fd · k2-fsa/sherpa-onnx — https://github.com/k2-fsa/sherpa-onnx/blob/32fa69e52bffe6c8b1e8c2285dc8150a614eb1fd/scripts/nemo/nemotron-3.5-asr-streaming-0.6b/README.md
   > so install NeMo from git main.
```
pip install Cython packaging
pip install "nemo_toolkit[asr] @ git+https://github.com/NVIDIA/NeMo.git@main"
pip install onnxruntime ipython
2. sherpa-onnx/scripts/nemo/nemotron-3.5-asr-streaming-0.6b/README.md at 116a44e72c5bb631dcdbdb9c176f0304f5fc6fb0 · k2-fsa/sherpa-onnx — https://github.com/k2-fsa/sherpa-onnx/blob/116a44e72c5bb631dcdbdb9c176f0304f5fc6fb0/scripts/nemo/nemotron-3.5-asr-streaming-0.6b/README.md
   > so install NeMo from git main.
```
pip install Cython packaging
pip install "nemo_toolkit[asr] @ git+https://github.com/NVIDIA/NeMo.git@main"
pip install onnxruntime ipython
3. Pushing the Limits of On-Device Streaming ASR — https://arxiv.org/html/2604.14493v1
   > In this report, we present a streaming ASR system optimized for on-device deployment via ONNX Runtime. Built on NVIDIA's Nemotron Speech and ...
4. Nemotron ASR Streaming — sherpa 1.3 documentation — https://k2-fsa.github.io/sherpa/onnx/nemo/nemotron-streaming.html
   > in [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx).
The model supports 4 different chunk sizes: 80ms, 160ms, 560ms, and
5. Automatic Speech Recognition (ASR) — https://docs.nvidia.com/nemo-framework/user-guide/latest/nemotoolkit/asr/intro.html
   > NeMo supports GPU-accelerated language model fusion for all major ASR model types, including CTC, RNN-T, TDT, and AED. Customization is ...
6. Speech Recognition (ASR) | Open LLM Vtuber — https://open-llm-vtuber.github.io/en/docs/user-guide/backend/asr/
   > sherpa-onnx supports both CPU and CUDA inference. While the default SenseVoiceSmall model performs well on CPU, if you have an NVIDIA GPU, you can enable CUDA ...
7. onnx-asr — https://pypi.org/project/onnx-asr/0.7.0/
   > The onnx-asr package supports many modern ASR models ・ with Nvidia GPUs ・ sherpa-onnx for Vosk models (github, docs) Hardware: Download model ...
8. k2-fsa/sherpa-onnx: Speech-to-text, text-to-speech, speaker diarization, speech enhancement, source separation, and VAD using next-gen Kaldi with onnxruntime without Internet connection. Support embedded systems, Android, iOS, HarmonyOS, Raspberry Pi, RISC-V, RK NPU, Axera NPU, Ascend NPU, x86_64 servers, websocket server/client, support 12 programming languages · GitHub — https://github.com/k2-fsa/sherpa-onnx
   > - Public, Apache License 2.0
- Website: https://k2-fsa.github.io/sherpa/onnx/index.html
9. README.md · hudaiapa88/sherpa-stt-onnx at main — https://huggingface.co/hudaiapa88/sherpa-stt-onnx/blob/main/README.md?code=true
   > | ### NeMo Models |
| | - **Source**: NVIDIA NeMo Toolkit |
| | - **Architecture**: Fast Conformer CTC |
| | - **Training Framework**: NeMo ASR |
10. Issue #3572 · k2-fsa/sherpa-onnx — https://github.com/k2-fsa/sherpa-onnx/issues/3572
   > The Nemotron model's transducer architecture is structurally similar to other streaming transducers sherpa-onnx already supports, so the ...

## Фрагменты страниц

### https://k2-fsa.github.io/sherpa/onnx/nemo/nemotron-streaming.html

# Nemotron ASR Streaming

This page describes how to use the nemotron-speech-streaming-en-0.6b
in sherpa-onnx.

The model supports 4 different chunk sizes: 80ms, 160ms, 560ms, and 1120ms.
For each chunk size, there is a corresponding ONNX model. The following table
lists the model for each chunk size:

|  |  |  |
| --- | --- | --- |
| Model | Chunk size | URL |
| `sherpa-onnx-nemotron-speech-streaming-en-0.6b-80ms-int8-2026-04-25.tar.bz2` | 80 ms | Download address |
| `sherpa-onnx-nemotron-speech-streaming-en-0.6b-160ms-int8-2026-04-25.tar.bz2` | 160 ms | Download address |
| `sherpa-onnx-nemotron-speech-streaming-en-0.6b-560ms-int8-2026-04-25.tar.bz2` | 560 ms | Download address |
| `sherpa-onnx-nemotron-speech-streaming-en-0.6b-1120ms-int8-2026-04-25.tar.bz2` | 1120 ms | Download address |

Hint

The larger the chunk size, the higher the accuracy.

The following figure is from https://huggingface.co/nvidia/nemotron-speech-streaming-en-0.6b.

The following shows how to use the model with chunk size `560ms`

## sherpa-onnx-nemotron-speech-streaming-en-0.6b-560ms-int8-2026-04-25 (English)

### Export to ONNX

In case you want to export the model by yourself, please see the export script at

For normal users, you don’t need to care about the export step. Just use the pre-exported model from us.

### Pre-built Android APK for real-time speech recognition

Please visit https://k2-fsa.github.io/sherpa/onnx/android/apk.html
and search for nemotron-speech-streaming-en-0.6b.

Fo

### https://pypi.org/project/onnx-asr/0.7.0/

# onnx-asr 0.7.0

Automatic Speech Recognition in Python using ONNX models

pip install onnx-asr==0.7.0

# ONNX ASR

**onnx-asr** is a Python package for Automatic Speech Recognition using ONNX models. The package is written in pure Python with minimal dependencies (no `pytorch` or `transformers`):

> [!TIP]
> Supports **Parakeet TDT 0.6B V2 (En)**, **Parakeet TDT 0.6B V3 (Multilingual)** and **GigaAM v2 (Ru)** models!

The **onnx-asr** package supports many modern ASR models and the following features:

* Works on a variety of devices, from IoT with Arm CPUs to servers with Nvidia GPUs (benchmarks).
* Loading models from hugging face or local folders (including quantized versions)
* Accepts wav files or NumPy arrays (built-in support for file reading and resampling)
* Batch processing
* (experimental) Longform recognition with VAD (Voice Activity Detection)
* (experimental) Returns token timestamps
* Simple CLI
* Online demo in HF Spaces

## Supported models architectures

The package supports the following modern ASR model architectures (comparison with original implementations):

* Nvidia NeMo Conformer/FastConformer/Parakeet (with CTC, RNN-T and TDT decoders)
* Kaldi Icefall Zipformer (with stateless RNN-T decoder) including Alpha Cephei Vosk 0.52+
* Sber GigaAM v2 (with CTC and RNN-T decoders)
* OpenAI Whisper

When saving these models in onnx format, usually only the encoder and decoder are saved. To run them, the corresponding preprocessor and decoding must be implemen
