# Поиск: Russian streaming speech recognition ASR benchmark WER latency dataset Vosk sherpa-onnx model code weights data licenses hardware official documentation

Дата: 2026-11-15
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. Vosk — Offline Speech Recognition Toolkit - AI/TLDR — https://ai-tldr.dev/tools/vosk/
   > Vosk is an offline open-source speech recognition toolkit: ~50 MB models, 20+ languages, streaming zero-latency output and bindings for Python, Java, ...
2. VOSK Models — https://alphacephei.com/vosk/models
   > Accurate speech recognition for Android, iOS, Raspberry Pi and servers with Python, Java, C#, Swift and Node. ASR project with Vosk models. Large Speech ...
3. Sherpa-ONNX - Learn AI - Miraheze — https://ai.miraheze.org/wiki/Sherpa-ONNX
   > Sherpa-ONNX is an open-source, on-device speech processing framework. Zipformer CTC streaming models cover Chinese and Russian, and T-one CTC ...
4. Russian - sherpa-onnx — https://k2-fsa.github.io/sherpa/onnx/pretrained_models/offline-ctc/nemo/russian.html
   > This page lists offline CTC models from NeMo for Russian. download it and use it with sherpa-onnx. Speech recognition from a microphone … we describe how to ...
5. Add model card, acoustic model checkpoint in safetensors format, ONNX model, tokenizer configs and KenLM model · t-tech/T-one at e23fc14 — https://huggingface.co/t-tech/T-one/commit/e23fc14248d965bef8a4d51f692a9fcb2366e91a
   > + ## 📜 License |
| 159 | + |
| 160 | + This project, including the code and pretrained models, is released under the **Apache 2.0 License**. |
6. Initial import · alphacep/vosk-model-small-streaming-uz at ead7697 — https://huggingface.co/alphacep/vosk-model-small-streaming-uz/commit/ead769744f9f71955db00a7b8685143e2f1b88c7
   > | 48 | + Uzbek automatic speech recognition (ASR) model for [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx). Architecture is non-streaming Zipformer2. |
7. onnx-asr — https://pypi.org/project/onnx-asr/0.7.0/
   > onnx-asr is a Python package for Automatic Speech Recognition using ONNX models. package supports many modern ASR models … sherpa-onnx for Vosk ...
8. sherpa-onnx — sherpa 1.3 documentation — https://k2-fsa.github.io/sherpa/onnx/
   > We support using onnx with onnxruntime to replace PyTorch for neural network computation. The code is put in a separate repository sherpa-onnx.
9. sherpa-onnx/README.md at master - k2-fsa — https://github.com/k2-fsa/sherpa-onnx/blob/master/README.md
   > Domia runs sherpa-onnx in-process for keyword spotting, voice activity detection, streaming and offline speech recognition, and text-to-speech. Speech engines ...
10. README.md · alphacep/vosk-model-streaming-ru at ... — https://huggingface.co/alphacep/vosk-model-streaming-ru/blame/83bbf6f40059480e96251be8aed3d32bc7c80c33/README.md
   > Automatic Speech Recognition ONNX Russian audio hf-asr-leaderboard speech Eval Results (legacy) Vosk Russian Model Streaming version. Automatic Speech ...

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

### https://huggingface.co/alphacep/vosk-model-streaming-ru/blame/83bbf6f40059480e96251be8aed3d32bc7c80c33/README.md

File size: 645 Bytes

|  |  |  |
| --- | --- | --- |
| ``` 83bbf6f                                                                         ``` | ``` 1 ```  ``` 2 ```  ``` 3 ```  ``` 4 ```  ``` 5 ```  ``` 6 ```  ``` 7 ```  ``` 8 ```  ``` 9 ```  ``` 10 ```  ``` 11 ```  ``` 12 ```  ``` 13 ```  ``` 14 ```  ``` 15 ```  ``` 16 ```  ``` 17 ```  ``` 18 ```  ``` 19 ```  ``` 20 ```  ``` 21 ```  ``` 22 ```  ``` 23 ```  ``` 24 ```  ``` 25 ```  ``` 26 ```  ``` 27 ```  ``` 28 ```  ``` 29 ```  ``` 30 ```  ``` 31 ```  ``` 32 ```  ``` 33 ```  ``` 34 ```  ``` 35 ```  ``` 36 ```  ``` 37 ```  ``` 38 ``` | ``` --- license: apache-2.0 language: - ru tags: - audio - automatic-speech-recognition - hf-asr-leaderboard - ru - speech model-index: - name: Vosk Russian Model Streaming version   results:   - task:       name: Automatic Speech Recognition       type: automatic-speech-recognition     dataset:       name: Common Voice ru       type: common_voice       args: ru     metrics:     - name: Test WER       type: wer       value: 11.3 ---  Zipformer2 model trained with k2-fsa/icefall on Russian data streaming version  Version 0.56  Links:  <https://alphacephei.com/vosk>  <https://github.com/k2-fsa/icefall>  <https://github.com/k2-fsa/sherpa-onnx> ``` |
