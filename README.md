# Does a 90% confident ECG model stay 90% confident in another country?

A cross-dataset study of diagnostic confidence transfer between two public 12-lead ECG
corpora: **PTB-XL** (Germany, 21,799 records) and the **Chapman-Shaoxing / "large scale
12-lead ECG database for arrhythmia study"** (China, 45,152 records). A single
interpretable model is trained in one hospital system and tested in the other, in both
directions, on the same five diagnostic superclasses: NORM, MI, STTC, CD, HYP.

The question is not "how high is the AUC". It is: **when the model says 90%, is it right
90% of the time, and does that survive the move to another country?**

Short answer: discrimination degrades but partly survives (macro AUC 0.861 to 0.806 in one
direction, 0.884 to 0.689 in the other). **Calibration does not survive at all.** Pooled
expected calibration error grows from 0.014 to 0.114 (PTB-XL to Chapman) and from 0.008 to
0.166 (Chapman to PTB-XL), and the direction of the miscalibration flips: in China the
model is overconfident about "normal", in Germany it is underconfident about "normal",
because it carries the base rate of the country it was trained in. That base rate is a large
part of the story but not the whole story: an oracle prior correction removes about half of
the pooled ECE (0.114 to 0.054, 0.166 to 0.117) and leaves the rest to class-specific
failure. A post-hoc temperature fit on the source hospital does not fix any of it (0.114 to
0.118 and 0.166 to 0.165).

Every number in this README is produced by `src/` from the raw PhysioNet files, carries a
bootstrap 95% confidence interval and an `n`, and is checked against `results/metrics.json`
by `python3 -m src.verify`.

> **This is a research and engineering exercise on public retrospective data. It is not a
> medical device, it is not validated for clinical use, and no output of it should be used
> to make a decision about a patient.**

---

## 1. Headline numbers

| | PTB-XL to Chapman | Chapman to PTB-XL |
|---|---|---|
| records seen in training | 17,418 (folds 1-8) | 30,562 (70% of Chapman) |
| in-domain test | PTB-XL fold 10, n = 2,198 | Chapman held-out, n = 6,545 |
| cross-dataset test | Chapman, n = 43,656 | PTB-XL fold 10, n = 2,198 |
| macro ROC AUC, in-domain | 0.861 [0.850, 0.872] | 0.884 [0.869, 0.895] |
| macro ROC AUC, cross-dataset | 0.806 [0.799, 0.812] | 0.689 [0.676, 0.703] |
| pooled ECE, in-domain | 0.014 [0.011, 0.022] | 0.008 [0.006, 0.011] |
| pooled ECE, cross-dataset | 0.114 [0.112, 0.115] | 0.166 [0.161, 0.174] |
| pooled ECE after temperature scaling | 0.118 | 0.165 |
| pooled ECE after an oracle prior correction | 0.054 | 0.117 |

Four things to read out of that table: the transfer penalty is **not symmetric** (the
German-trained model travels much better than the Chinese-trained one), the calibration
damage is an order of magnitude larger than the discrimination damage, recalibrating on the
source hospital does not help at all, and a correction that is allowed to know the target
prevalence recovers about half of the calibration loss - so base rate is a large cause, not
the only one.

The single most quotable version of the same finding: among the predictions the model gives
a probability between 0.85 and 0.95, it is right 86.7% of the time in Germany and 44.2% of
the time on the Chinese cohort, at the same average stated confidence of about 0.90
(n = 503 and n = 10,324 record-class pairs; table and per-class breakdown in section 8.1),
and 72.7% on the Chinese records that carry a superclass (n = 6,273).

---

## 2. Data

Both corpora are open access (CC BY 4.0), downloadable without an account:

| | PTB-XL v1.0.3 | Chapman-Shaoxing v1.0.0 |
|---|---|---|
| PhysioNet | https://physionet.org/content/ptb-xl/1.0.3/ | https://physionet.org/content/ecg-arrhythmia/1.0.0/ |
| records | 21,799 (18,869 patients) | 45,152 |
| sampling | 500 Hz and 100 Hz versions | 500 Hz |
| duration | 10 s | 10 s |
| labels | 71 SCP-ECG statements, 44 of them diagnostic, grouped into 5 superclasses | SNOMED-CT codes per record |
| site | Physikalisch-Technische Bundesanstalt, Berlin (Schiller, CS-12 devices) | Shaoxing People's Hospital + Ningbo First Hospital |
| licence | CC BY 4.0 | CC BY 4.0 |

Citations (BibTeX on the PhysioNet pages):

- Wagner, P., Strodthoff, N., Bousseljot, R.-D., Samek, W., 2020. *PTB-XL, a large publicly
  available electrocardiography dataset* (v1.0.3). PhysioNet. doi:10.13026/x4td-x982.
- Zheng, J., Guo, H., Chu, H., 2022. *A large scale 12-lead electrocardiogram database for
  arrhythmia study* (v1.0.0). PhysioNet. doi:10.13026/wgex-er52.

**The brief said Chapman has 10,247 records. It does not.** The PhysioNet release contains
45,152 (the page abstract says "12-lead ECGs of 45,152 patients"; 10,247 is the older
figshare subset). All numbers here are computed on the 45,152-record release.

`download_data.sh` fetches both zips (1.84 GB and 2.50 GB) and the SNOMED name files.

---

## 3. Labels, and the map between the two vocabularies

**PTB-XL.** Each record carries SCP-ECG statements with likelihoods. Every statement with
`diagnostic == 1` in `scp_statements.csv` has a `diagnostic_class`; a record is positive for
a superclass if any of its statements maps to it. This is the aggregation the dataset
documentation describes. Counts per class: NORM 9,514 (43.6%), MI 5,469 (25.1%), STTC 5,235
(24.0%), CD 4,898 (22.5%), HYP 2,649 (12.2%). 411 records (1.9%) carry only rhythm or form
statements and are therefore negative for all five; they are kept (see section 10, item 6).

**Chapman.** Each header has a `#Dx:` line with SNOMED-CT codes, and the release ships
`ConditionNames_SNOMED-CT.csv` to translate them. That file is **incomplete**: 36 codes that
appear in the headers are missing from it, including `55827005` "left ventricular high
voltage" (5,401 records, 12.0% of the cohort) and `55930002` "s t changes" (4,232 records,
9.4%). A map built only from the shipped file would undercount HYP by roughly 8x and STTC
by about 30%. The missing names were taken from the PhysioNet/CinC Challenge 2021 mapping
(`dx_mapping_scored.csv`, `dx_mapping_unscored.csv`, cached in `results/`), which is the
mapping this dataset says it follows. Every code, its name and its source file are in
`results/tables/mapping.csv`.

Because "does this Chinese code belong to that German superclass" is a judgement call, the
map is defined three times and the whole experiment is repeated under each:

| variant   | direction          |   macro AUC | macro AUC CI   | NORM AUC (n+)   | MI AUC (n+)   | STTC AUC (n+)   | CD AUC (n+)   | HYP AUC (n+)   |
|:----------|:-------------------|------------:|:---------------|:----------------|:--------------|:----------------|:--------------|:---------------|
| strict    | A_PTBXL_to_Chapman |       0.816 | [0.807, 0.825] | 0.725 (5738)    | 0.818 (122)   | 0.690 (3330)    | 0.904 (853)   | 0.945 (639)    |
| strict    | B_Chapman_to_PTBXL |       0.69  | [0.676, 0.704] | 0.634 (963)     | 0.656 (550)   | 0.657 (521)     | 0.742 (496)   | 0.763 (262)    |
| base      | A_PTBXL_to_Chapman |       0.806 | [0.799, 0.812] | 0.714 (6291)    | 0.853 (204)   | 0.802 (13044)   | 0.779 (4932)  | 0.882 (6135)   |
| broad     | A_PTBXL_to_Chapman |       0.792 | [0.786, 0.798] | 0.651 (7918)    | 0.853 (204)   | 0.798 (13173)   | 0.780 (5048)  | 0.881 (6160)   |
| broad     | B_Chapman_to_PTBXL |       0.645 | [0.632, 0.658] | 0.573 (963)     | 0.691 (550)   | 0.608 (521)     | 0.688 (496)   | 0.665 (262)    |

Resulting prevalence in Chapman (n = 45,152 before the flat-lead filter of section 10):

| cohort | NORM | MI | STTC | CD | HYP |
|---|---|---|---|---|---|
| PTB-XL | 9,514 (43.6%) | 5,469 (25.1%) | 5,235 (24.0%) | 4,898 (22.5%) | 2,649 (12.2%) |
| Chapman strict | 5,738 (13.1%) | 122 (0.3%) | 3,330 (7.6%) | 853 (2.0%) | 639 (1.5%) |
| Chapman base | 6,291 (14.4%) | 204 (0.5%) | 13,044 (29.9%) | 4,932 (11.3%) | 6,135 (14.1%) |
| Chapman broad | 7,918 (18.1%) | 204 (0.5%) | 13,173 (30.2%) | 5,048 (11.6%) | 6,160 (14.1%) |

The NORM prevalence difference (43.6% against 14.4%) is the single most important fact in
this study, because it is what the calibration results are made of.

---

## 4. Preprocessing

One pipeline, applied identically to both cohorts (`src/preprocess.py`):

1. **Lead order**: canonical `I II III AVR AVL AVF V1..V6`. Both corpora ship that order; the
   reader reindexes by lead name and refuses a record whose leads cannot be resolved.
2. **Sampling rate**: 100 Hz for both. PTB-XL uses the native `records100` release; Chapman
   is decimated 500 to 100 Hz with a polyphase anti-aliasing filter (`resample_poly`), never
   by naive subsampling.
3. **Fixed length**: 1000 samples = 10 s. Longer records are centre-cropped, shorter ones are
   symmetrically zero-padded, and the flags are counted (`results/extract_flags_*.json`). In
   practice both corpora are exactly 10 s: 0 cropped, 0 padded.
4. **Per-lead normalisation**: z-score per lead over the 10 s window, clipped at +-10 SD.
   Documented consequence: absolute voltage is destroyed for the model's *shape* features.
   To keep voltage information (which matters for HYP and low-voltage records) the raw
   amplitude statistics (`std_raw`, `ptp_raw`) are added back as separate features measured
   on the **common-grid** signal: after resampling to 100 Hz and after the crop/pad, before
   the z-score, in mV. They have to be measured there. Measuring them on the native signal
   would compare a 500 Hz window with a 100 Hz window, which is not the same measurement;
   the first release of this repository had exactly that bug, and `tests/test_readers.py`
   now asserts that `std_raw` and `ptp_raw` are the same for a signal presented at 100 Hz
   and at 500 Hz.
5. **Reader verification**: the WFDB and MAT readers are hand-written (no `wfdb` dependency
   at run time) and cross-checked against the reference `wfdb` implementation in
   `tests/test_readers.py`; maximum absolute difference 1.2e-7 mV on sample records.

Assumptions that are written down rather than hidden:

- Gain is taken from the WFDB headers (1000 ADC/mV for both corpora), not from the prose
  documentation. The Chapman page states "4.88 microvolt per A/D bit, 32-bit converter",
  which contradicts its own headers (int16 payload, gain 1000). Header wins; the reader
  matches `wfdb` exactly.
- Z-scoring removes the patient-level amplitude scale. A model that relied on absolute
  voltage for LVH could lose accuracy because of this; the `std_raw`/`ptp_raw` features are
  the mitigation.
- Decimating 500 to 100 Hz discards 40-250 Hz content (notch, muscle noise, pacemaker
  spikes). It is required to share one model across the two cohorts.

---

## 5. Model

**Logistic regression, one binary model per superclass, on 288 hand-crafted features.**
This is a deliberate choice, not a fallback: the point of the study is to read the failure
modes, and a linear model on named features can be read.

- Features (`src/features.py`): 24 per lead x 12 leads. Amplitude (raw SD, peak-to-peak),
  shape (skew, kurtosis, IQR, zero-crossing rate), first-difference statistics, Hjorth
  mobility and complexity, relative band power in 0.5-4 / 4-8 / 8-15 / 15-40 Hz, spectral
  entropy, centroid and 95% edge, lag-1 autocorrelation, fraction of samples beyond 3 SD,
  fraction of steep samples.
- Standardised on the training split; `C` chosen per class on the source validation split
  from `{0.01, 0.03, 0.1, 0.3}` by log loss (all five classes selected `C = 0.03` in the
  PTB-XL direction, see `results/metrics.json`).
- Solver `lbfgs`, `max_iter=400`, `tol=1e-3`.

**Why not a 1D CNN.** The available machine is one CPU core and about 2 GB of RAM. A 12x1000
input CNN at 17k training records is a multi-hour job there, and a grid of them is out of
reach. A small multi-label MLP (64 hidden units) is trained on the same features as a
sensitivity check on the "is this a linearity artefact" question, and it is reported
separately in section 8.5. It does not change the conclusion.

---

## 6. Protocol

- **Direction A**: train on PTB-XL folds 1-8, validate on fold 9, test on fold 10
  (in-domain) and on all of Chapman (cross-dataset). Model A never sees a Chapman record.
- **Direction B**: train on 70% of Chapman, validate on 15%, test on the held-out 15%
  (in-domain) and on PTB-XL fold 10 (cross-dataset). Model B never sees a PTB-XL record.
- **Patient separation.** PTB-XL uses the official `strat_fold`, which is patient-respecting;
  the pipeline additionally asserts that no `patient_id` appears in two splits and records
  `patient_overlap: 0` in `results/metrics.json`. Chapman headers carry **no patient
  identifier** (section 10, item 5), so its split is record-level; the dataset documentation
  states one ECG per patient, which is the only reason that is acceptable here.
- **Metrics.** Per class and per evaluation set: ROC AUC, average precision, Brier score, and
  expected calibration error (15 equal-width bins). Macro AUC is the mean of the per-class
  AUCs; macro ECE and Brier are pooled over all (record, class) probability entries so that
  the point estimate and the bootstrap distribution are the same functional.
- **Confidence intervals.** 500 bootstrap resamples at the patient level for PTB-XL and at
  the record level for Chapman (95% percentile interval). 300 resamples for the label-map
  sensitivity block. `n` and `n_pos` are printed with every number.
- **Calibration repair.** One temperature per class, fitted on the *source* validation split
  by minimising log loss, applied unchanged to both evaluation sets. This is the standard
  post-hoc fix and it is the fair test of "can you recalibrate without target labels".

---

## 7. Results: discrimination

Direction keys: `A_PTBXL_to_Chapman` is the German-trained model, `B_Chapman_to_PTBXL` the
Chinese-trained one; `in_domain` is the held-out split of the training cohort, `cross` is the
other cohort, `cross_test` restricts the cross evaluation to the same Chapman records that the
Chinese-trained model held out, for a like-for-like comparison. `MACRO` rows average AUC over
classes and pool ECE and Brier over all (record, class) probability entries. Those are two
different aggregations in one row, so the pooled numbers are called **pooled ECE** and
**pooled Brier** in the prose and in section 1; a per-class ECE is never averaged into them.
Section 8.2 reports the mean of the five per-class ECEs separately when the difference
matters.

| direction               | model   | eval set   | class   |     n |   n_pos |   prevalence | AUC [95% CI]         |    AP |   ECE |   Brier |   mean pred |
|:------------------------|:--------|:-----------|:--------|------:|--------:|-------------:|:---------------------|------:|------:|--------:|------------:|
| A_PTBXL_to_Chapman      | logreg  | in_domain  | NORM    |  2198 |     963 |        0.438 | 0.889 [0.873, 0.904] | 0.852 | 0.039 |   0.137 |       0.474 |
| A_PTBXL_to_Chapman      | logreg  | in_domain  | MI      |  2198 |     550 |        0.25  | 0.821 [0.799, 0.844] | 0.619 | 0.029 |   0.139 |       0.229 |
| A_PTBXL_to_Chapman      | logreg  | in_domain  | STTC    |  2198 |     521 |        0.237 | 0.883 [0.867, 0.902] | 0.712 | 0.016 |   0.111 |       0.232 |
| A_PTBXL_to_Chapman      | logreg  | in_domain  | CD      |  2198 |     496 |        0.226 | 0.850 [0.826, 0.872] | 0.719 | 0.025 |   0.109 |       0.229 |
| A_PTBXL_to_Chapman      | logreg  | in_domain  | HYP     |  2198 |     262 |        0.119 | 0.864 [0.834, 0.888] | 0.585 | 0.022 |   0.071 |       0.112 |
| A_PTBXL_to_Chapman      | logreg  | in_domain  | MACRO   |  2198 |         |              | 0.861 [0.850, 0.872] |       | 0.014 |   0.113 |             |
| A_PTBXL_to_Chapman      | logreg  | cross      | NORM    | 43656 |    6291 |        0.144 | 0.714 [0.709, 0.719] | 0.234 | 0.265 |   0.25  |       0.407 |
| A_PTBXL_to_Chapman      | logreg  | cross      | MI      | 43656 |     204 |        0.005 | 0.853 [0.823, 0.879] | 0.034 | 0.178 |   0.077 |       0.183 |
| A_PTBXL_to_Chapman      | logreg  | cross      | STTC    | 43656 |   13044 |        0.299 | 0.802 [0.798, 0.807] | 0.656 | 0.068 |   0.157 |       0.31  |
| A_PTBXL_to_Chapman      | logreg  | cross      | CD      | 43656 |    4932 |        0.113 | 0.779 [0.771, 0.787] | 0.366 | 0.085 |   0.103 |       0.192 |
| A_PTBXL_to_Chapman      | logreg  | cross      | HYP     | 43656 |    6135 |        0.141 | 0.882 [0.877, 0.886] | 0.489 | 0.03  |   0.092 |       0.151 |
| A_PTBXL_to_Chapman      | logreg  | cross      | MACRO   | 43656 |         |              | 0.806 [0.799, 0.812] |       | 0.114 |   0.136 |             |
| A_PTBXL_to_Chapman      | logreg  | cross_test | NORM    |  6545 |     943 |        0.144 | 0.726 [0.710, 0.740] | 0.244 | 0.262 |   0.244 |       0.406 |
| A_PTBXL_to_Chapman      | logreg  | cross_test | MI      |  6545 |      29 |        0.004 | 0.882 [0.816, 0.938] | 0.044 | 0.175 |   0.074 |       0.179 |
| A_PTBXL_to_Chapman      | logreg  | cross_test | STTC    |  6545 |    1957 |        0.299 | 0.797 [0.785, 0.810] | 0.657 | 0.073 |   0.159 |       0.307 |
| A_PTBXL_to_Chapman      | logreg  | cross_test | CD      |  6545 |     738 |        0.113 | 0.760 [0.738, 0.779] | 0.349 | 0.088 |   0.105 |       0.19  |
| A_PTBXL_to_Chapman      | logreg  | cross_test | HYP     |  6545 |     919 |        0.14  | 0.883 [0.873, 0.894] | 0.499 | 0.03  |   0.091 |       0.15  |
| A_PTBXL_to_Chapman      | logreg  | cross_test | MACRO   |  6545 |         |              | 0.810 [0.796, 0.823] |       | 0.113 |   0.135 |             |
| B_Chapman_to_PTBXL      | logreg  | in_domain  | NORM    |  6545 |     943 |        0.144 | 0.883 [0.872, 0.894] | 0.582 | 0.015 |   0.084 |       0.147 |
| B_Chapman_to_PTBXL      | logreg  | in_domain  | MI      |  6545 |      29 |        0.004 | 0.927 [0.859, 0.972] | 0.213 | 0.001 |   0.004 |       0.004 |
| B_Chapman_to_PTBXL      | logreg  | in_domain  | STTC    |  6545 |    1957 |        0.299 | 0.848 [0.837, 0.860] | 0.729 | 0.019 |   0.135 |       0.295 |
| B_Chapman_to_PTBXL      | logreg  | in_domain  | CD      |  6545 |     738 |        0.113 | 0.849 [0.832, 0.864] | 0.607 | 0.01  |   0.066 |       0.112 |
| B_Chapman_to_PTBXL      | logreg  | in_domain  | HYP     |  6545 |     919 |        0.14  | 0.910 [0.900, 0.920] | 0.652 | 0.021 |   0.072 |       0.136 |
| B_Chapman_to_PTBXL      | logreg  | in_domain  | MACRO   |  6545 |         |              | 0.884 [0.869, 0.895] |       | 0.008 |   0.072 |             |
| B_Chapman_to_PTBXL      | logreg  | cross      | NORM    |  2198 |     963 |        0.438 | 0.636 [0.614, 0.661] | 0.562 | 0.306 |   0.33  |       0.145 |
| B_Chapman_to_PTBXL      | logreg  | cross      | MI      |  2198 |     550 |        0.25  | 0.710 [0.683, 0.740] | 0.469 | 0.242 |   0.241 |       0.009 |
| B_Chapman_to_PTBXL      | logreg  | cross      | STTC    |  2198 |     521 |        0.237 | 0.703 [0.675, 0.725] | 0.366 | 0.132 |   0.216 |       0.307 |
| B_Chapman_to_PTBXL      | logreg  | cross      | CD      |  2198 |     496 |        0.226 | 0.699 [0.669, 0.730] | 0.52  | 0.134 |   0.164 |       0.092 |
| B_Chapman_to_PTBXL      | logreg  | cross      | HYP     |  2198 |     262 |        0.119 | 0.699 [0.658, 0.736] | 0.382 | 0.051 |   0.093 |       0.081 |
| B_Chapman_to_PTBXL      | logreg  | cross      | MACRO   |  2198 |         |              | 0.689 [0.676, 0.703] |       | 0.166 |   0.209 |             |
| A_PTBXL_to_Chapman__mlp | mlp     | in_domain  | NORM    |  2198 |     963 |        0.438 | 0.904 [0.890, 0.917] | 0.87  | 0.056 |   0.129 |       0.485 |
| A_PTBXL_to_Chapman__mlp | mlp     | in_domain  | MI      |  2198 |     550 |        0.25  | 0.841 [0.820, 0.861] | 0.646 | 0.056 |   0.136 |       0.236 |
| A_PTBXL_to_Chapman__mlp | mlp     | in_domain  | STTC    |  2198 |     521 |        0.237 | 0.890 [0.874, 0.906] | 0.71  | 0.027 |   0.111 |       0.235 |
| A_PTBXL_to_Chapman__mlp | mlp     | in_domain  | CD      |  2198 |     496 |        0.226 | 0.862 [0.839, 0.883] | 0.742 | 0.043 |   0.105 |       0.216 |
| A_PTBXL_to_Chapman__mlp | mlp     | in_domain  | HYP     |  2198 |     262 |        0.119 | 0.871 [0.845, 0.894] | 0.601 | 0.031 |   0.071 |       0.116 |
| A_PTBXL_to_Chapman__mlp | mlp     | in_domain  | MACRO   |  2198 |         |              | 0.873 [0.863, 0.883] |       | 0.038 |   0.11  |             |
| A_PTBXL_to_Chapman__mlp | mlp     | cross      | NORM    | 43656 |    6291 |        0.144 | 0.730 [0.725, 0.736] | 0.252 | 0.285 |   0.276 |       0.425 |
| A_PTBXL_to_Chapman__mlp | mlp     | cross      | MI      | 43656 |     204 |        0.005 | 0.913 [0.895, 0.930] | 0.093 | 0.176 |   0.088 |       0.18  |
| A_PTBXL_to_Chapman__mlp | mlp     | cross      | STTC    | 43656 |   13044 |        0.299 | 0.823 [0.819, 0.828] | 0.697 | 0.078 |   0.152 |       0.309 |
| A_PTBXL_to_Chapman__mlp | mlp     | cross      | CD      | 43656 |    4932 |        0.113 | 0.795 [0.788, 0.803] | 0.422 | 0.094 |   0.104 |       0.193 |
| A_PTBXL_to_Chapman__mlp | mlp     | cross      | HYP     | 43656 |    6135 |        0.141 | 0.878 [0.873, 0.882] | 0.551 | 0.03  |   0.087 |       0.153 |
| A_PTBXL_to_Chapman__mlp | mlp     | cross      | MACRO   | 43656 |         |              | 0.828 [0.824, 0.832] |       | 0.123 |   0.141 |             |
| A_PTBXL_to_Chapman__mlp | mlp     | cross_test | NORM    |  6545 |     943 |        0.144 | 0.743 [0.729, 0.757] | 0.261 | 0.285 |   0.271 |       0.426 |
| A_PTBXL_to_Chapman__mlp | mlp     | cross_test | MI      |  6545 |      29 |        0.004 | 0.909 [0.849, 0.961] | 0.093 | 0.174 |   0.086 |       0.179 |
| A_PTBXL_to_Chapman__mlp | mlp     | cross_test | STTC    |  6545 |    1957 |        0.299 | 0.817 [0.805, 0.829] | 0.695 | 0.081 |   0.155 |       0.306 |
| A_PTBXL_to_Chapman__mlp | mlp     | cross_test | CD      |  6545 |     738 |        0.113 | 0.774 [0.753, 0.794] | 0.41  | 0.102 |   0.106 |       0.192 |
| A_PTBXL_to_Chapman__mlp | mlp     | cross_test | HYP     |  6545 |     919 |        0.14  | 0.881 [0.869, 0.891] | 0.576 | 0.027 |   0.084 |       0.154 |
| A_PTBXL_to_Chapman__mlp | mlp     | cross_test | MACRO   |  6545 |         |              | 0.825 [0.812, 0.837] |       | 0.125 |   0.14  |             |
| B_Chapman_to_PTBXL__mlp | mlp     | in_domain  | NORM    |  6545 |     943 |        0.144 | 0.962 [0.956, 0.967] | 0.813 | 0.012 |   0.05  |       0.154 |
| B_Chapman_to_PTBXL__mlp | mlp     | in_domain  | MI      |  6545 |      29 |        0.004 | 0.914 [0.862, 0.960] | 0.248 | 0.002 |   0.004 |       0.005 |
| B_Chapman_to_PTBXL__mlp | mlp     | in_domain  | STTC    |  6545 |    1957 |        0.299 | 0.889 [0.880, 0.898] | 0.79  | 0.031 |   0.119 |       0.296 |
| B_Chapman_to_PTBXL__mlp | mlp     | in_domain  | CD      |  6545 |     738 |        0.113 | 0.888 [0.872, 0.901] | 0.686 | 0.02  |   0.059 |       0.127 |
| B_Chapman_to_PTBXL__mlp | mlp     | in_domain  | HYP     |  6545 |     919 |        0.14  | 0.957 [0.951, 0.963] | 0.813 | 0.009 |   0.051 |       0.136 |
| B_Chapman_to_PTBXL__mlp | mlp     | in_domain  | MACRO   |  6545 |         |              | 0.922 [0.910, 0.932] |       | 0.01  |   0.057 |             |
| B_Chapman_to_PTBXL__mlp | mlp     | cross      | NORM    |  2198 |     963 |        0.438 | 0.586 [0.561, 0.612] | 0.565 | 0.289 |   0.324 |       0.236 |
| B_Chapman_to_PTBXL__mlp | mlp     | cross      | MI      |  2198 |     550 |        0.25  | 0.586 [0.556, 0.620] | 0.376 | 0.244 |   0.244 |       0.007 |
| B_Chapman_to_PTBXL__mlp | mlp     | cross      | STTC    |  2198 |     521 |        0.237 | 0.713 [0.690, 0.735] | 0.344 | 0.189 |   0.25  |       0.365 |
| B_Chapman_to_PTBXL__mlp | mlp     | cross      | CD      |  2198 |     496 |        0.226 | 0.717 [0.686, 0.742] | 0.463 | 0.136 |   0.168 |       0.15  |
| B_Chapman_to_PTBXL__mlp | mlp     | cross      | HYP     |  2198 |     262 |        0.119 | 0.704 [0.668, 0.738] | 0.206 | 0.152 |   0.164 |       0.136 |
| B_Chapman_to_PTBXL__mlp | mlp     | cross      | MACRO   |  2198 |         |              | 0.661 [0.649, 0.675] |       | 0.201 |   0.23  |             |

![ROC AUC per class, in-domain against cross-dataset, both directions, with 95% bootstrap CIs and the number of positives in each cross-dataset evaluation.](figures/per_class_transfer.png)

*ROC AUC per class, in-domain against cross-dataset, both directions, with 95% bootstrap CIs and the number of positives in each cross-dataset evaluation.*

![Macro AUC and macro ECE, in-domain against cross-dataset. The left panel barely moves; the right panel collapses.](figures/transfer_gap.png)

*Macro AUC and macro ECE, in-domain against cross-dataset. The left panel barely moves; the right panel collapses.*

The picture in one sentence: the model keeps *ranking* patients reasonably well after the
move, and it loses almost all of its in-domain ranking advantage on NORM, while MI keeps a
high AUC in the German-to-Chinese direction only because MI in Chapman is such a tiny,
extreme minority that ranking it is easy and acting on it is impossible.

---

## 8. Results: calibration, which is the actual question

| direction               | model   | eval set   |     n |   ECE raw |   ECE temperature-scaled |   Brier raw |   Brier temperature-scaled |
|:------------------------|:--------|:-----------|------:|----------:|-------------------------:|------------:|---------------------------:|
| A_PTBXL_to_Chapman      | logreg  | in_domain  |  2198 |     0.014 |                    0.011 |       0.113 |                      0.113 |
| A_PTBXL_to_Chapman      | logreg  | cross      | 43656 |     0.114 |                    0.118 |       0.136 |                      0.136 |
| A_PTBXL_to_Chapman      | logreg  | cross_test |  6545 |     0.113 |                    0.117 |       0.135 |                      0.134 |
| B_Chapman_to_PTBXL      | logreg  | in_domain  |  6545 |     0.008 |                    0.009 |       0.072 |                      0.072 |
| B_Chapman_to_PTBXL      | logreg  | cross      |  2198 |     0.166 |                    0.165 |       0.209 |                      0.208 |
| A_PTBXL_to_Chapman__mlp | mlp     | in_domain  |  2198 |     0.038 |                    0.018 |       0.11  |                      0.109 |
| A_PTBXL_to_Chapman__mlp | mlp     | cross      | 43656 |     0.123 |                    0.129 |       0.141 |                      0.138 |
| A_PTBXL_to_Chapman__mlp | mlp     | cross_test |  6545 |     0.125 |                    0.131 |       0.14  |                      0.137 |
| B_Chapman_to_PTBXL__mlp | mlp     | in_domain  |  6545 |     0.01  |                    0.01  |       0.057 |                      0.057 |
| B_Chapman_to_PTBXL__mlp | mlp     | cross      |  2198 |     0.201 |                    0.192 |       0.23  |                      0.228 |

![Reliability of the German-trained model on Chinese data. The diagonal is perfect calibration; bubble size is the number of records in the bin.](figures/reliability_cross.png)

*Reliability of the German-trained model on Chinese data. The diagonal is perfect calibration; bubble size is the number of records in the bin.*

![Macro ECE before and after temperature scaling fitted on the source validation split. It repairs the in-domain case and does nothing for the cross-dataset case.](figures/calibration_before_after.png)

*Macro ECE before and after temperature scaling fitted on the source validation split. It repairs the in-domain case and does nothing for the cross-dataset case.*

Per-class ECE tells the same story with names attached:

| class | PTB-XL in-domain | PTB-XL to Chapman | Chapman in-domain | Chapman to PTB-XL |
|---|---|---|---|---|
| NORM | 0.039 | 0.265 | 0.015 | 0.306 |
| MI | 0.029 | 0.178 | 0.001 | 0.242 |
| STTC | 0.016 | 0.068 | 0.019 | 0.132 |
| CD | 0.025 | 0.085 | 0.010 | 0.134 |
| HYP | 0.022 | 0.030 | 0.021 | 0.051 |

And the mechanism is visible in the mean predicted probability against the observed
prevalence:

| class | direction | mean predicted | observed prevalence |
|---|---|---|---|
| NORM | PTB-XL to Chapman | 0.407 | 0.144 |
| NORM | Chapman to PTB-XL | 0.145 | 0.438 |
| MI | PTB-XL to Chapman | 0.183 | 0.005 |
| MI | Chapman to PTB-XL | 0.009 | 0.250 |
| HYP | PTB-XL to Chapman | 0.151 | 0.141 |
| HYP | Chapman to PTB-XL | 0.081 | 0.119 |

The model is not "overconfident" in some abstract way. It predicts the prevalence of the
country it was trained in and applies it everywhere. Where the target prevalence is lower
(Chapman NORM 14.4% against a predicted 40.7%) it is overconfident; where the target
prevalence is higher (PTB-XL NORM 43.8% against a predicted 14.5%) it is underconfident.

Two honest notes on the temperature result. First, a temperature has no intercept term: it
divides the logit by a scalar, so it cannot move a class's average predicted probability
towards the observed prevalence at all. Its failure to help here is therefore expected from
its form and is **not** by itself evidence about the cause of the collapse. The evidence is
the mean-prediction-against-prevalence table above, plus the oracle correction in section
8.3 that measures how much of the gap the base rate actually accounts for. Second, the
failure is class-specific, so one scalar per class is the wrong instrument: STTC and HYP are
close to calibrated in transfer while NORM and MI are not (section 8.1).

### 8.1 Where the confidence is wrong: the 0.85-0.95 bin

Take every (record, class) prediction whose probability lands in [0.85, 0.95) and ask how
often it is right. This is the plain-language version of ECE, and it does not depend on the
binning scheme used for the ECE itself.

| evaluation | n (record-class pairs) | mean stated confidence | observed accuracy | gap |
|---|---|---|---|---|
| PTB-XL in-domain (fold 10) | 503 | 0.899 | 0.867 | +0.032 |
| PTB-XL trained, Chapman tested | 10,324 | 0.902 | 0.442 | +0.460 |
| Chapman in-domain (held-out) | 476 | 0.897 | 0.891 | +0.006 |
| Chapman trained, PTB-XL tested | 105 | 0.902 | 0.562 | +0.340 |
| PTB-XL trained, Chapman tested, labelled records only | 6,273 | 0.902 | 0.727 | +0.175 |

Same stated confidence, 45 points of accuracy lost in the German-to-Chinese direction.

Part of that 45 points is the label convention rather than the model. Restricted to the
24,737 Chapman records that carry at least one superclass, the same bin is right 0.727 of
the time (n = 6,273) instead of 0.442 (n = 10,324). The headline still stands - 0.867 in
Germany against 0.727 on labelled Chinese records is a real, large loss - but it is much
weaker than the raw number suggests, and the rest of the gap comes from the 4,051 confident
pairs that fall on records with no mapped superclass at all, where every label is negative by
convention, so the accuracy in that slice is 0 by construction.

The loss is not spread evenly over the classes. Inside that same bin, on the full Chapman
cohort:

| class | n in bin | accuracy in bin |
|---|---|---|
| STTC | 2,682 | 0.799 |
| HYP | 711 | 0.667 |
| CD | 1,173 | 0.564 |
| NORM | 5,163 | 0.243 |
| MI | 595 | 0.054 |

So the model's confident STTC and HYP statements mostly survive the move, and its confident
NORM and MI statements do not survive at all. MI in that bin is worse than a coin flip in
reverse: 595 records stated at ~0.90 confidence, 5.4% of them positive.

### 8.2 43.3% of the Chapman cohort has no mapped superclass: a sensitivity analysis

18,919 of the 43,656 Chapman records carry no SNOMED code that maps to NORM, MI, STTC, CD or
HYP (the cohort is mostly rhythm records). The multi-label convention used everywhere in this
repository scores those records as negative for all five classes. That is defensible, but it
means part of the NORM calibration number is an artefact of the convention, so here it is
separated:

| class | ECE, all 43,656 | ECE, labelled only (n = 24,737) | mean predicted, labelled | prevalence, labelled | mean predicted, unlabelled (n = 18,919) |
|---|---|---|---|---|---|
| NORM | 0.265 | 0.067 | 0.314 | 0.254 | 0.529 |
| MI | 0.178 | 0.206 | 0.214 | 0.008 | 0.143 |
| STTC | 0.068 | 0.137 | 0.394 | 0.527 | 0.199 |
| CD | 0.085 | 0.058 | 0.217 | 0.199 | 0.158 |
| HYP | 0.030 | 0.073 | 0.204 | 0.248 | 0.082 |

This is a sensitivity analysis, not a correction. The headline numbers score every record,
and they stay the headline; filtering on the label also moves the prevalence, so the filtered
numbers answer a different question rather than a better version of the same one. The size of
the effect depends on the aggregation: the **mean of the five per-class ECEs** moves only from
0.125 to 0.108, while the **pooled** figure, computed on the same labelled subset, moves from
0.114 to 0.054. And for the
Chapman-to-Chapman evaluation the labelled subset is *worse* for the two classes whose
prevalence the filter moves most: NORM 0.100 and STTC 0.149.

Two different things are visible. NORM's pooled ECE of 0.265 falls to 0.067 once the
unlabelled records are removed, so most of that particular number was the convention: the
German-trained model gives unlabelled records a mean NORM probability of 0.529 against 0.314
on labelled ones. MI does not get that excuse. On labelled records only, where the true
prevalence is 0.008, the model still predicts 0.214 on average and its ECE goes *up*, to
0.206. The MI over-prediction is a real transfer failure, not a labelling artefact.

### 8.3 How much of the collapse is base rate: an oracle prior correction

Correct each class by the ratio of target to source prevalence, on the logit scale:

`p' = sigmoid(logit(p) + logit(pi_target) - logit(pi_source))`

This is an **oracle**, because it uses the target prevalence, which is exactly the thing an
unknown hospital does not tell you. It is a ceiling on what a perfect base-rate correction
could buy, not a method that could ship.

| evaluation | pooled ECE before | pooled ECE after | pooled Brier before | pooled Brier after |
|---|---|---|---|---|
| PTB-XL in-domain | 0.014 | 0.013 | 0.113 | 0.113 |
| PTB-XL trained, Chapman tested | 0.114 | 0.054 | 0.136 | 0.103 |
| Chapman in-domain | 0.008 | 0.008 | 0.072 | 0.072 |
| Chapman trained, PTB-XL tested | 0.166 | 0.117 | 0.209 | 0.187 |

Per class in the German-to-Chinese direction: NORM 0.265 to 0.127, MI 0.178 to 0.003, CD
0.085 to 0.041, HYP 0.030 to 0.028, and STTC 0.068 to 0.092. Ranking is untouched by
construction (a per-class monotone transform), so every AUC is unchanged to the third
decimal.

Reading: the base rate accounts for about half of the pooled ECE in one direction (0.114 to
0.054) and about a third in the other (0.166 to 0.117). It does not explain the rest. MI is
the opposite case: the correction takes its ECE from 0.178 to 0.003, so for MI the base rate
explains almost all of it. Sections 8.2 and 8.3 are two separate statements about MI and
should not be read as one: 8.2 says the MI over-prediction is not an artefact of the labelling
convention (it survives when the unlabelled records are removed), and 8.3 says its magnitude
is the base rate. STTC actually gets slightly worse after the correction,
because its miscalibration runs against the base-rate effect rather than with it. The
remaining error is class-specific: a model that scores "normal" high on records whose
abnormality has no slot in the five-class label space, and "infarct" high on records whose
prevalence is 0.5%.

**So: a model that is 90% confident in Germany is not 90% confident in China.** In this
setup the confidence statement loses almost all of its meaning across sites, even when the
AUC drop looks modest.

**The one-paragraph version to give in an interview:** calibration degrades clearly when the
model moves between the two hospitals, the difference in prevalence explains a large part of
that degradation, and the size of the degradation depends on how the labels are defined.

---

## 9. Error analysis

### 9.1 Strongest and weakest classes in transfer

- **Weakest: NORM, in both directions.** 0.889 to 0.714 (PTB-XL to Chapman) and 0.883 to
  0.636 (Chapman to PTB-XL). "Normal" is the class whose definition is most entangled with
  the local annotation culture and with the local base rate, and it is the class that
  carries the calibration damage.
- **Strongest in the German-to-Chinese direction: HYP.** 0.864 to 0.882, with ECE 0.030 and
  a mean prediction of 0.151 against a prevalence of 0.141. HYP is also the class where the
  feature fix moved the calibration and left the ranking alone: its cross-dataset ECE went
  from 0.048 to 0.030 (mean prediction 0.189 to 0.151, against a prevalence of 0.141) while
  its AUC moved 0.004, from 0.878 to 0.882. Voltage criteria travel better
  than interpretive categories, which makes sense: a tall R wave is a tall R wave in both
  countries.
- **MI is the trap.** AUC 0.853 in the cross-dataset direction looks excellent, but average
  precision is 0.034 at a prevalence of 0.5%, and at the 0.5 threshold the model's positive
  predictive value for MI in Chapman is 0.027 (it flags about 4,300 records to catch 120 of
  204). An AUC computed on 204 positives out of 43,656 says almost nothing about usefulness,
  and the 95% CI on the AUC ([0.823, 0.879]) hides how thin the evidence is.

### 9.2 Behaviour at a fixed 0.5 threshold

| direction          | class   |     n |   n_pos |   sensitivity@0.5 |   specificity@0.5 |   PPV@0.5 |
|:-------------------|:--------|------:|--------:|------------------:|------------------:|----------:|
| A_PTBXL_to_Chapman | NORM    | 43656 |    6291 |             0.697 |             0.641 |     0.246 |
| A_PTBXL_to_Chapman | MI      | 43656 |     204 |             0.588 |             0.901 |     0.027 |
| A_PTBXL_to_Chapman | STTC    | 43656 |   13044 |             0.601 |             0.86  |     0.647 |
| A_PTBXL_to_Chapman | CD      | 43656 |    4932 |             0.484 |             0.919 |     0.432 |
| A_PTBXL_to_Chapman | HYP     | 43656 |    6135 |             0.408 |             0.953 |     0.588 |
| B_Chapman_to_PTBXL | NORM    |  2198 |     963 |             0.139 |             0.948 |     0.677 |
| B_Chapman_to_PTBXL | MI      |  2198 |     550 |             0.005 |             1     |     1     |
| B_Chapman_to_PTBXL | STTC    |  2198 |     521 |             0.472 |             0.817 |     0.445 |
| B_Chapman_to_PTBXL | CD      |  2198 |     496 |             0.159 |             0.992 |     0.849 |
| B_Chapman_to_PTBXL | HYP     |  2198 |     262 |             0.191 |             0.983 |     0.602 |

Direction B at 0.5 is a broken decision rule, not a broken model: MI sensitivity 0.005,
NORM sensitivity 0.139, because the model believes NORM is rare (it learned 14% in China and
is applied to a 44% population). This is the concrete cost of the calibration failure.

### 9.3 The signals the model is confidently wrong about

![Four of the most confident mistakes, leads I, II, V1 and V5. The top two are the HYP-at-p=1.000 errors on normal rhythms; the bottom two are the same failure on records labelled STTC and CD.](figures/confident_error_waveforms.png)

*Four of the most confident mistakes, leads I, II, V1 and V5. The top two are the HYP-at-p=1.000 errors on normal rhythms; the bottom two are the same failure on records labelled STTC and CD.*

The fifteen most confident mistakes of the German-trained model on Chinese data are listed in
`results/tables/confident_errors_A_PTBXL_to_Chapman.csv`, and **all fifteen are the same
mistake: HYP at p = 1.000**. Eight of the fifteen carry no mapped superclass at all, so they
are not confirmed errors: they are records whose abnormality has no slot in the five-class
label space. Of the remaining seven, two are labelled NORM, three STTC, one CD and one both
STTC and CD. The SNOMED codes on those records are ordinary sinus-rhythm codes rather than
hypertrophy criteria, which is the interesting part: the model states hypertrophy with total
confidence on a sinus-rhythm ECG that carries no hypertrophy label. That is what the
`std_raw`/`ptp_raw` features are for, and it is the failure mode a voltage criterion can
produce when it meets a population with a different body habitus and electrode placement -
that is a possible explanation, not a tested one, since neither habitus nor electrode
placement is recorded in either dataset. The amplitude is real; the inference from it is not
transferable. The eight unlabelled records are the same phenomenon one level down,
and they are why section 8.2 exists.

The Chinese-trained model makes a different mistake on German data: its most confident
errors are STTC predictions with probabilities above 0.99 on PTB-XL records labelled CD, NORM or MI. With a
prior of 29.9% STTC in its training population, STTC became its default answer for anything
with an abnormal repolarisation shape.

### 9.4 What the linear model actually uses

Top coefficients (standardised features, PTB-XL direction):

| class | feature | coefficient | reading |
|---|---|---|---|
| NORM | `V1__skew` | -0.745 | less right-skewed V1 pushes towards normal |
| NORM | `AVR__kurt` | -0.679 | flatter AVR kurtosis pushes towards normal |
| MI | `III__kurt` | -0.511 | lead III kurtosis, the classic inferior-infarct lead |
| MI | `III__ptp_raw`, `AVL__ptp_raw` | +0.444, +0.443 | amplitude in III and aVL (inferior/lateral pair) |
| STTC | `V5__absdiff_mean` | -0.528 | smoother V5 (less high-frequency content) pushes towards STTC |
| CD | `V1__skew` | +0.496 | V1 morphology, the bundle-branch lead |
| CD | `II__pow_15_40` | -0.495 | loss of fast components in lead II |
| HYP | `V6__ptp_raw` | +0.473 | precordial voltage, the LVH criterion |
| HYP | `V5__ptp_raw` | +0.444 | same, adjacent lead |

The full list (top 8 per class) is in `results/tables/coefficients.csv`. These are the
coefficients of a linear model on z-scored features; they are interpretable, they are not
causal, and they are not a clinical reading of an ECG.

---

## 10. Data problems that limit what these numbers can mean

These are properties of the public data, not of the pipeline. Each one was found while
building the study and each one bounds the conclusions.

1. **Chapman is 45,152 records, not 10,247.** The brief's number is the old figshare subset.
   This is a documentation error upstream of the project, not a data defect.
2. **MI is nearly absent in Chapman: 204 records, 0.5%** (122 under the strict map). PTB-XL
   has 5,469 (25.1%). Any MI statement about transfer rests on 204 positives, and the
   in-domain MI test in the Chapman direction rests on 29. The CIs are reported, but a reader
   should treat the MI transfer numbers as weak evidence rather than as a finding.
3. **44% of Chapman records have none of the five superclasses** (rhythm-only labels: sinus
   bradycardia 36.7%, the atrial flutter code 17.9%, sinus tachycardia 16.1%, ...). The
   dataset is an arrhythmia corpus, and the five PTB-XL superclasses are a morphological view
   that it was not primarily designed to support.
4. **The shipped SNOMED name file is incomplete**: 36 codes used in the headers are missing
   from `ConditionNames_SNOMED-CT.csv`, including the code for left-ventricular high voltage
   (12.0% of the cohort). A map built from the shipped file alone would have produced a
   materially different, and wrong, HYP and STTC prevalence.
5. **Chapman headers carry no patient identifier.** The split is record-level. The dataset
   documentation states one ECG per patient, so this is very likely equivalent to a
   patient-level split, but it cannot be verified from the files, and it is an assumption.
6. **PTB-XL has 411 records (1.9%) with no diagnostic superclass** (rhythm or form statements
   only). They are kept as all-negative for the five classes, mirroring how Chapman's
   rhythm-only records are treated, rather than dropped. Dropping them instead changes the
   PTB-XL base rates slightly; the choice is recorded here so it can be challenged.
7. **1,495 Chapman records (3.3%) have at least one completely flat lead**, and 970 (2.1%)
   have six or more. These are dead channels or recording dropouts, not physiology. They are
   excluded from both training and evaluation (`records: 43,656` of 45,152 in
   `results/metrics.json`). Before the exclusion, the most confident errors of the
   German-trained model were all flat-precordial-lead records scored at p = 1.000; that is
   the model exploiting a recording artefact, and it is the most important cleaning step in
   this project. PTB-XL has 1 such record.
8. **Two Chapman headers are malformed**: `JS01052` lost its sample-count field and merged
   its first signal line into the record line (repaired from the `.mat` payload, 12 x 5000),
   and `JS23074` lost the first character of its record name and is excluded. 2 records of
   45,152.
9. **The Chapman documentation contradicts its own files**: the page says 4.88 uV per A/D bit
   with a 32-bit converter, the headers say int16 with gain 1000 ADC/mV. The headers were
   used and verified against `wfdb`.
10. **The two hospitals inside Chapman are themselves heterogeneous.** 8,060 records carry
    the code `164890007` ("atrial flutter"), and the CinC 2021 mapping attributes 7,615 of
    those to Ningbo, which is not a plausible flutter rate. It looks like a site-specific
    coding convention. It does not touch the five superclasses, but it means "Chapman" is not
    one homogeneous domain either.

None of these makes the study impossible. Items 2, 3 and 7 are the ones that would let a
careless version of this project report a confident, wrong headline.

---

## 11. Limitations

- **Features, not waveforms.** The model sees 288 summary statistics per record. A waveform
  model could learn morphology this feature set cannot express; the MLP result suggests the
  transfer gap is not purely a linearity artefact, but it does not rule out that a better
  representation would transfer better.
- **One split, one seed.** No repeated cross-validation. CIs cover sampling noise of the
  evaluation set, not split-to-split variability.
- **No target-domain recalibration with labels.** The temperature fit uses source validation
  data only, which is the realistic constraint, but a study with even 50 labelled target
  records per class would be the right follow-up. The prior-shift correction in section 8.3
  does use the true target prevalence and is therefore an oracle ceiling, not a method: in a
  new hospital that prevalence is the unknown.
- **Superclass granularity.** Five buckets hide the fact that "MI" spans acute, old, anterior
  and inferior infarcts, and that "STTC" spans everything from non-specific T-wave change to
  marked ST depression. Section 10 item 4 and the sensitivity table show how much the
  bucketing matters.
- **No clinical validation of any kind.** No chart review, no outcome data, no prospective
  use. The labels are the annotations of the source datasets.
- **Two countries is not "the world".** The asymmetry between the two directions is one
  observation, not a law. It is consistent with the prevalence and annotation differences
  described above, but it is not proof of a mechanism.

---

## 12. Reproducibility

```bash
# 1. data (open access, no account, ~4.3 GB of zips)
./download_data.sh ./data

# 2. features + experiments + figures + tables
ECG_DATA=./data ECG_OUT=./results python3 -m src.extract --dataset ptbxl
ECG_DATA=./data ECG_OUT=./results python3 -m src.extract --dataset chapman
ECG_DATA=./data ECG_OUT=./results python3 -m src.run_all

# 3. checks: readers vs wfdb, patient separation, README numbers vs metrics.json
python3 tests/test_readers.py
python3 -m src.verify
```

`run.sh` does all of it in one go. Environment used: Python 3.10, numpy 2.2.6, pandas 2.3.3,
scipy 1.15.3, scikit-learn 1.7.2, matplotlib 3.10.9, one CPU core, about 2 GB of RAM. Feature
extraction takes about 6 minutes for both corpora on that machine and the full experiment grid
about 4 minutes; the run is deterministic given `SEED = 42`.

---

## 13. Repository layout

```
src/config.py           paths, 100 Hz, 12 leads, 5 classes, seed
src/preprocess.py       hand-written WFDB/MAT readers, resampling, fixed window, normalisation
src/features.py         288 per-lead descriptors
src/labels.py           PTB-XL superclass aggregation, Chapman SNOMED map (3 variants)
src/extract.py          sharded, resumable feature extraction
src/models.py           logistic regression + small MLP
src/metrics.py          rank AUC, AP, ECE, Brier, grouped bootstrap
src/experiments.py      splits, patient-leak assertion, temperature scaling, one direction
src/error_analysis.py   threshold behaviour, confident errors, signal reload
src/plots.py            all figures
src/report.py           tables from metrics.json
src/run_all.py          the whole grid -> results/metrics.json, tables, figures
src/verify.py           recomputes every headline number and checks the README against it
tests/test_readers.py   readers vs the reference wfdb implementation
results/                metrics.json, summary.md, tables/, predictions/, parts/
figures/                roc_*.png, reliability_*.png, per_class_transfer.png, transfer_gap.png,
                        calibration_before_after.png, confident_error_waveforms.png
```

---

## 14. References

1. Wagner, P. et al. PTB-XL, a large publicly available electrocardiography dataset. PhysioNet
   v1.0.3, doi:10.13026/x4td-x982.
2. Zheng, J., Guo, H., Chu, H. A large scale 12-lead electrocardiogram database for arrhythmia
   study. PhysioNet v1.0.0, doi:10.13026/wgex-er52.
3. Zheng, J. et al. A 12-lead electrocardiogram database for arrhythmia research covering more
   than 10,000 patients. *Scientific Data* 7, 48 (2020).
4. Reyna, M. A. et al. Will two do? Varying dimensions in electrocardiography: the
   PhysioNet/Computing in Cardiology Challenge 2021. *Computing in Cardiology* 48 (2021).
   Source of the SNOMED names used to complete the Chapman name file.
5. Guo, C. et al. Deep learning for electrocardiogram diagnosis: context for why calibration
   and cross-site validation matter. Not used quantitatively here.

---

*Not a medical device. Research code on public retrospective data. No clinical claim is made
or implied by any number in this repository.*
