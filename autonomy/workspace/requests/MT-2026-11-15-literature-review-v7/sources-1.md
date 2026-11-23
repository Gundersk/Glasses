# Поиск: CHiME-8 MMCSG speaker attributed ASR online offline diarization cpWER WDER DER audio visual active speaker detection benchmark papers

Дата: 2026-11-15
Зачем: найти внешний ориентир для метрики проекта

Это источник, не измерение. Числа переносить в `docs/benchmarks.md`
только после проверки цитаты функцией `quote_in_page`.
Подсказки первоисточника — эвристика, не подтверждение первичности или достоверности.

## Найденные ссылки
1. Multi-modal conversations in smart glasses — https://www.semanticscholar.org/paper/The-CHiME-8-MMCSG-Challenge%3A-Multi-modal-in-smart-%C5%BDmol%C3%ADkov%C3%A1-Merello/ab00cf924a3ad2c5aea4924830530568aefff4a9
   > The CHiME-8 MMCSG Challenge: 8th International Workshop on Speech Processing in Everyday Environments. ASR phoneme mismatch is. Multi-Speaker Audio via ...
2. The USTC-NERCSLIP Systems for the CHiME-8 MMCSG ... — https://arxiv.org/html/2410.05986v1
   > In recent years, with the development of deep learning, automatic speech recognition (ASR) has made rapid progress [1] , especially end-to-end ( ...
3. Baseline System | CHiME Challenges and Workshops — https://www.chimechallenge.org/challenges/chime8/task2/baseline
   > Speaker Diarization: The task of the diarization module is to assign a speaker label to every word transcribed by the ASR module. Speaker labels are unique ...
4. The CHiME-8 MMCSG Challenge: Multi-modal ... — https://www.researchgate.net/publication/385154413_The_CHiME-8_MMCSG_Challenge_Multi-modal_conversations_in_smart_glasses
   > On the C-ASR task (formulated using the recently published MMCSG dataset [17] ), M-BEST-RQ achieves 20.1%/28.1% word error rate (WER) for self/other speaker ...
5. chimechallenge.org/workshops/chime2024/papers/19_poster.pdf — https://chimechallenge.org/workshops/chime2024/papers/19_poster.pdf
   > ➢Compared to our previously submitted system, a relative
WER improvement of 3.6% (Self) and 2.8% (Other) is
achieved on evaluation test set
6. STCON System for the CHiME-8 Challenge — https://arxiv.org/html/2410.13411
   > as well as Target Speaker Extraction (TSE) [[4](https://arxiv.org/html/2410.13411v1#bib.bib4)] are then used to extract each speaker’s utterances and recognize
7. THE WHU-ALIBABA AUDIO-VISUAL SPEAKER ... — https://mispchallenge.github.io/mispchallenge2022/papers/task1/Track1_WHU-ALIBABA.pdf
   > by M Cheng · Cited by 11 — The final system achieves a diarization error rate (DER) of 8.82% on the evaluation set of the competition database, which ranks 1st in the speaker diarization ...
8. The FOSAFER system for the CHiME-8 MMCSG Challenge — https://www.isca-archive.org/chime_2024/huang24c_chime.html
   > by S Huang · 2024 · Cited by 4 — This paper presents the system designed by FOSAFER for the CHiME-8 MMCSG challenge. Our system generates text transcriptions with speaker attributes from ...
9. arxiv.org/pdf/2410.13411 — https://arxiv.org/pdf/2410.13411
   > tcpWER, %
chime6 dipco mixer6 notsofar1 MacroAvg
Constrained LM track
22.79 28.96 10.14 19.07 20.24
Unconstrained LM track
22.47 28.41 9.85 18.72 19.86
10. CHiME-8 Task 3 - MMCSG — https://chimechallenge.org/challenges/chime8/task3/index
   > The CHiME-8 MMCSG task involves natural **conversations between two people** recorded with [**smart Aria glasses**](https://www.projectaria.com/). The goal is to obtain **speaker-attributed

## Фрагменты страниц

### https://mispchallenge.github.io/mispchallenge2022/papers/task1/Track1_WHU-ALIBABA.pdf

THEWHU-ALIBABAAUDIO-VISUALSPEAKERDIARIZATIONSYSTEMFORTHEMISP
2022CHALLENGE
MingCheng1,3,HaoxuWang1,3,ZitengWang2,QiangFu2,MingLi1,3†
1SchoolofComputerScience,WuhanUniversity,Wuhan,China2AlibabaGroup,China3DataScienceResearchCenter,DukeKunshanUniversity,Kunshan,China
ABSTRACT
ThispaperdescribesthesystemdevelopedbytheWHU-Alibaba
teamfortheMulti-modalInformationBasedSpeechProcessing
(MISP)2022Challenge.WeextendtheSequence-to-Sequence
Target-SpeakerVoiceActivityDetectionframeworktodetectmul-
tiplespeakers’voiceactivitiesfromaudio-visualsignalssimulta-
neously.Theﬁnalsystemachievesadiarizationerrorrate(DER)
of8.82%ontheevaluationsetofthecompetitiondatabase,which
ranks1stinthespeakerdiarizationtrackoftheMISP2022,ICASSP
SignalProcessingGrandChallenge.
IndexTerms—MISPChallenge,Audio-visualSpeakerDi-
arization
1.INTRODUCTION
Speakerdiarizationistheprocessofdetectingspeakers’voiceactiv-
itiesinconversationaldata.Manyclassicalmethodsareproposed,
includingclustering-based,end-to-endneuraldiarization,target-
speakervoiceactivitydetectionmethodsandfollowingmodiﬁca-
tions[1].Also,audio-visualmethodsareexploredtotakeadvantage
ofdifferentmodalities(e.g.,AVSD[2]).
ThispaperextendstheSeq2Seq-TSVAD[3]frameworktoan
audio-visualsystem,whichcanhandleaudioandvisuallip-motion
informationtodetectmultiplespeakers’voiceactivities.Ourpro-
posedsystemobtainsaDERof8.82%onthecompetitionevaluation
settowinﬁrstplaceinthespeakerdiarizationtrackoftheMISP
2022,ICASSPSignalProcessingGrandChallenge.
2.SYSTEMDESCRI
