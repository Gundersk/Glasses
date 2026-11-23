# Поиск: audiovisual active speaker detection TalkNet Light-ASD AVA original papers captions

Дата: 2026-11-16
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. arxiv.org/pdf/1901.01342 — https://arxiv.org/pdf/1901.01342
   > We also present a joint audiovisual modeling approach for
the active speaker detection task, which reduces the errors
in visual-only approaches by 36%, and present an analysis
of model performance
2. Is Someone Speaking? Exploring Long-term Temporal Features for Audio-visual Active Speaker Detection — https://ui.adsabs.harvard.edu/abs/2021arXiv210706592T/abstract
   > 3.5% and 2.2% improvement over the state-of-the-art systems on the AVA-ActiveSpeaker dataset and Columbia ASD dataset, respectively. Code has been made available at:
3. Is Someone Speaking? Exploring Long-term Temporal Features for Audio-visual Active Speaker Detection — https://arxiv.org/abs/2107.06592v2
   > 3.5% and 2.2% improvement over the state-of-the-art systems on the AVA-ActiveSpeaker dataset and Columbia ASD dataset, respectively. Code has been made available at: [this https
4. Target Active Speaker Detection with Audio-visual Cues — https://arxiv.org/html/2305.12831v3
   > The recent work, TalkNet [21], incorporated long-term temporal information and demonstrated strong performance on the ASD task.
5. isca-archive.org/interspeech_2023/jiang23c_interspeech.pdf — https://isca-archive.org/interspeech_2023/jiang23c_interspeech.pdf
   > The recent work,
TalkNet [21], incorporated long-term temporal information and
demonstrated strong performance on the ASD task.
6. An Efficient and Streaming Audio Visual Active Speaker ... — https://machinelearning.apple.com/research/efficient-streaming-audio-visual
   > This paper delves into the challenging task of Active Speaker Detection (ASD), where the system needs to determine in real-time whether a person is speaking
7. Ensembling Synchronisation-Based and Face–Voice Association Paradigms for Robust Active Speaker Detection in Egocentric Recordings — https://arxiv.org/html/2508.10580
   > This pipeline—embodied by architectures such as TalkNet[30] and Light-ASD[22]—relies fundamentally on audiovisual synchrony, requiring high-quality lip motion and clean audio to be consistently
8. GitHub - TaoRuijie/TalkNet-ASD: ACM MM 2021: 'Is Someone Speaking? Exploring Long-term Temporal Features for Audio-visual Active Speaker Detection' — https://github.com/TaoRuijie/TalkNet-ASD/tree/main
   > code for our ACM MM 2021 paper (oral), TalkNet, an active speaker detection model to detect 'whether the face in the screen is speaking or not?'. [[Paper](https://arxiv.org/pdf/2107.06592.pdf)]
9. GitHub - DongKeon/TalkNet-ASD: ACM MM 2021: 'Is Someone Speaking? Exploring Long-term Temporal Features for Audio-visual Active Speaker Detection' — https://github.com/DongKeon/TalkNet-ASD
   > ACM MM 2021 paper (oral), TalkNet, an active speaker detection model to detect 'whether the face in the screen is speaking or not?'. [[Paper](https://arxiv.org/pdf/2107.06592.pdf)]
10. Improving audiovisual active speaker detection in egocentric recordings with the data-efficient image transformer — https://eprints.whiterose.ac.uk/id/eprint/204202/1/ASRU_AV-ASD_DeiT_cr.pdf
   > IMPROVING AUDIOVISUAL ACTIVE SPEAKER DETECTION
IN EGOCENTRIC RECORDINGS WITH THE DATA-EFFICIENT IMAGE TRANSFORMER
Jason Clarke, Yoshihiko Gotoh, and Stefan Goetze

## Фрагменты страниц

### https://arxiv.org/html/2508.10580

# Ensembling Synchronisation-Based and Face–Voice Association Paradigms for Robust Active Speaker Detection in Egocentric Recordings

###### Abstract

ASD (ASD) in egocentric recordings is challenged by frequent occlusions, motion blur, and audio interference, which undermine the discernability of temporal synchrony between lip movement and speech. Traditional synchronisation-based systems perform well under clean conditions but degrade sharply in first-person recordings. Conversely, FVA (FVA)-based methods forgo synchronisation modelling in favour of cross-modal biometric matching, exhibiting robustness to transient visual corruption but suffering when overlapping speech or front-end segmentation errors occur. In this paper, a simple yet effective ensemble approach is proposed to fuse synchronisation-dependent and synchronisation-agnostic model outputs via weighted averaging, thereby harnessing complementary cues without introducing complex fusion architectures. A refined preprocessing pipeline for the FVA-based component is also introduced to optimise ensemble integration. Experiments on the Ego4D-AVD validation set demonstrate that the ensemble attains % and % mAP (mAP) with TalkNet and Light-ASD backbones, respectively. A qualitative analysis stratified by face image quality and utterance masking prevalence further substantiates the complementary strengths of each component.

###### Keywords:

Face-voice association, Audiovisual active speaker detection, egocentric record

### https://github.com/TaoRuijie/TalkNet-ASD/tree/main

BranchesTags

## Latest commit

## History

45 Commits

## Folders and files

| Name | | Name | Last commit message | Last commit date |
| --- | --- | --- | --- | --- |

## Repository files navigation

## Is someone talking? TalkNet: Audio-visual active speaker detection Model

This repository contains the code for our ACM MM 2021 paper (oral), TalkNet, an active speaker detection model to detect 'whether the face in the screen is speaking or not?'. [Paper] [Video\_English] [Video\_Chinese].

### Updates:

A new demo page. Thanks the contribution from mvoodarla !

* **Awesome ASD**: Papers about active speaker detection in last years.
* **TalkNet in AVA-Activespeaker dataset**: The code to preprocess the AVA-ActiveSpeaker dataset, train TalkNet in AVA train set and evaluate it in AVA val/test set.
* **TalkNet in TalkSet and Columbia ASD dataset**: The code to generate TalkSet, an ASD dataset in the wild, based on VoxCeleb2 and LRS3, train TalkNet in TalkSet and evaluate it in Columnbia ASD dataset.
* **An ASD Demo with pretrained TalkNet model**: An end-to-end script to detect and mark the speaking face by the pretrained TalkNet model.

---

### Dependencies

Start from building the environment

```
conda create -n TalkNet python=3.7.9 anaconda
conda activate TalkNet
pip install -r requirement.txt
```

Start from the existing environment

```
pip install -r requirement.txt
```

---

## TalkNet in AVA-Activespeaker dataset

#### Data preparation

The following script can be us
