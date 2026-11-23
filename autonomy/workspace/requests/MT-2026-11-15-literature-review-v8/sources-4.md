# Поиск: streaming speaker attributed speech recognition t-SOT SURT serialized output training original paper

Дата: 2026-11-16
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. arxiv.org/pdf/2202.00842v2 — https://arxiv.org/pdf/2202.00842v2
   > This paper proposes a token-level serialized output training (t-
SOT), a novel framework for streaming multi-talker automatic
speech recognition (ASR). Unlike existing streaming multi-
talker ASR
2. arxiv.org/pdf/2202.00842.pdf — https://arxiv.org/pdf/2202.00842.pdf
   > This paper proposes a token-level serialized output training (t-
SOT), a novel framework for streaming multi-talker automatic
speech recognition (ASR). Unlike existing streaming multi-
talker ASR
3. Streaming Multi-Talker ASR with Token-Level Serialized Output Training — https://arxiv.org/html/2202.00842v1
   > This paper proposes a token-level serialized output training (t-SOT), a novel framework for streaming multi-talker automatic speech recognition (ASR). Unlike existing streaming multi-talker ASR models
4. Streaming Multi-Talker ASR with Token-Level Serialized Output Training — https://doi.org/10.48550/arxiv.2202.00842
   > This paper proposes a token-level serialized output training (t-SOT), a novel framework for streaming multi-talker automatic speech recognition (ASR). Unlike existing streaming multi-talker ASR models
5. Streaming Multi-Talker ASR with Token-Level Serialized Output Training — https://arcxiv.org/abs/2202.00842
   > Takuya Yoshioka
## Abstract
This paper proposes a token-level serialized output training (t-SOT), a novel framework for streaming multi-talker automatic speech recognition (ASR). Unlike existing
6. Streaming Multi-Talker ASR with Token-Level Serialized ... — https://www.semanticscholar.org/paper/Streaming-Multi-Talker-ASR-with-Token-Level-Output-Kanda-Wu/ad22b49c950a8937d180f5d430e9bc5fc88133d2
   > This paper proposes a token-level serialized output training (t-SOT), a novel framework for streaming multi-talker automatic speech recognition (ASR) ...
7. arxiv.org/pdf/2401.15676 — https://arxiv.org/pdf/2401.15676
   > By modifying SOT to be performed
at the token-level (known as t-SOT), Kanda et al. [21] per-
formed streaming transcription of overlapping speech, which
was not feasible with utterance-level
8. Streaming Speaker-Attributed ASR with Token-Level Speaker Embeddings — https://arxiv.org/abs/2203.16685v1
   > what" with low latency even when multiple people are speaking simultaneously. Our model is based on token-level serialized output training (t-SOT) which was recently proposed to transcribe
9. arxiv.org/pdf/2203.16685v1 — https://arxiv.org/pdf/2203.16685v1
   > attention encoder-decoder architecture [21, 22, 23] with serial-
ized output training (SOT)-based ASR [24], which renders the
model usable only for offline (i.e. non-streaming) inference.
10. On Speaker Attribution with SURT — https://arxiv.org/html/2401.15676v1
   > short mixtures and long recordings. We achieve this by adding an auxiliary speaker branch to SURT, and synchronizing its label prediction with ASR token prediction through HAT-style blank

## Фрагменты страниц

### https://arxiv.org/pdf/2202.00842v2

Streaming Multi-Talker ASR with Token-Level Serialized Output Training
Naoyuki Kanda1, Jian Wu1, Yu Wu2, Xiong Xiao1, Zhong Meng1, Xiaofei Wang1, Yashesh Gaur1,
Zhuo Chen1, Jinyu Li1, Takuya Yoshioka1
1Microsoft Cloud+AI, USA 2Microsoft Research Asia, China
{nakanda,wujian,yuwu1,xioxiao,zhme,xiaofewa,yagaur,zhuc,jinyli,tayoshio}@microsoft.com
Abstract
This paper proposes a token-level serialized output training (t-
SOT), a novel framework for streaming multi-talker automatic
speech recognition (ASR). Unlike existing streaming multi-
talker ASR models using multiple output layers, the t-SOT
model has only a single output layer that generates recognition
tokens (e.g., words, subwords) of multiple speakers in chrono-
logical order based on their emission times. A special token that
indicates the change of “virtual” output channels is introduced
to keep track of the overlapping utterances. Compared to the
prior streaming multi-talker ASR models, the t-SOT model has
the advantages of less inference cost and a simpler model ar-
chitecture. Moreover, in our experiments with LibriSpeechMix
and LibriCSS datasets, the t-SOT-based transformer transducer
model achieves the state-of-the-art word error rates by a signiﬁ-
cant margin to the prior results. For non-overlapping speech, the
t-SOT model is on par with a single-talker ASR model in terms
of both accuracy and computational cost, opening the door for
deploying one model for both single- and multi-talker scenarios.
Index Terms: multi
