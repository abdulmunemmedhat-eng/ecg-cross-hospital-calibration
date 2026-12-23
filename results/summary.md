# Generated tables

All numbers below come from `results/metrics.json` (bootstrap 95% CIs, 1000 resamples; 300 for the sensitivity block).

## cohorts

| cohort               |   NORM n |   NORM % |   MI n |   MI % |   STTC n |   STTC % |   CD n |   CD % |   HYP n |   HYP % |
|:---------------------|---------:|---------:|-------:|-------:|---------:|---------:|-------:|-------:|--------:|--------:|
| PTB-XL (all records) |     9514 |     43.6 |   5469 |   25.1 |     5235 |     24   |   4898 |   22.5 |    2649 |    12.2 |
| Chapman (strict)     |     5738 |     13.1 |    122 |    0.3 |     3330 |      7.6 |    853 |    2   |     639 |     1.5 |
| Chapman (base)       |     6291 |     14.4 |    204 |    0.5 |    13044 |     29.9 |   4932 |   11.3 |    6135 |    14.1 |
| Chapman (broad)      |     7918 |     18.1 |    204 |    0.5 |    13173 |     30.2 |   5048 |   11.6 |    6160 |    14.1 |

## main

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

## calibration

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

## sensitivity

| variant   | direction          |   macro AUC | macro AUC CI   | NORM AUC (n+)   | MI AUC (n+)   | STTC AUC (n+)   | CD AUC (n+)   | HYP AUC (n+)   |
|:----------|:-------------------|------------:|:---------------|:----------------|:--------------|:----------------|:--------------|:---------------|
| strict    | A_PTBXL_to_Chapman |       0.816 | [0.807, 0.825] | 0.725 (5738)    | 0.818 (122)   | 0.690 (3330)    | 0.904 (853)   | 0.945 (639)    |
| strict    | B_Chapman_to_PTBXL |       0.69  | [0.676, 0.704] | 0.634 (963)     | 0.656 (550)   | 0.657 (521)     | 0.742 (496)   | 0.763 (262)    |
| base      | A_PTBXL_to_Chapman |       0.806 | [0.799, 0.812] | 0.714 (6291)    | 0.853 (204)   | 0.802 (13044)   | 0.779 (4932)  | 0.882 (6135)   |
| broad     | A_PTBXL_to_Chapman |       0.792 | [0.786, 0.798] | 0.651 (7918)    | 0.853 (204)   | 0.798 (13173)   | 0.780 (5048)  | 0.881 (6160)   |
| broad     | B_Chapman_to_PTBXL |       0.645 | [0.632, 0.658] | 0.573 (963)     | 0.691 (550)   | 0.608 (521)     | 0.688 (496)   | 0.665 (262)    |

## errors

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

## coefficients

| class   |   rank | feature          |   coef |
|:--------|-------:|:-----------------|-------:|
| NORM    |      1 | V1__skew         | -0.745 |
| NORM    |      2 | AVR__kurt        | -0.679 |
| NORM    |      3 | II__kurt         | -0.511 |
| NORM    |      4 | V1__absdiff_mean | -0.488 |
| NORM    |      5 | V2__pow_4_8      | -0.432 |
| NORM    |      6 | AVL__kurt        |  0.372 |
| NORM    |      7 | V1__pow_0.5_4    | -0.361 |
| NORM    |      8 | V6__pow_0.5_4    | -0.358 |
| MI      |      1 | III__kurt        | -0.511 |
| MI      |      2 | III__ptp_raw     |  0.444 |
| MI      |      3 | AVL__ptp_raw     |  0.443 |
| MI      |      4 | I__kurt          |  0.438 |
| MI      |      5 | V6__pow_8_15     |  0.419 |
| MI      |      6 | II__pow_8_15     | -0.416 |
| MI      |      7 | II__pow_15_40    |  0.397 |
| MI      |      8 | III__pow_8_15    |  0.372 |
| STTC    |      1 | V5__absdiff_mean | -0.528 |
| STTC    |      2 | AVR__skew        | -0.403 |
| STTC    |      3 | I__kurt          |  0.402 |
| STTC    |      4 | I__zero_cross    |  0.396 |
| STTC    |      5 | AVR__zero_cross  |  0.38  |
| STTC    |      6 | V6__absdiff_mean | -0.374 |
| STTC    |      7 | V3__pow_0.5_4    | -0.366 |
| STTC    |      8 | I__iqr           |  0.358 |
| CD      |      1 | V1__skew         |  0.496 |
| CD      |      2 | II__pow_15_40    | -0.495 |
| CD      |      3 | II__skew         | -0.458 |
| CD      |      4 | V1__pow_15_40    |  0.379 |
| CD      |      5 | II__pow_8_15     |  0.377 |
| CD      |      6 | V1__absdiff_mean |  0.364 |
| CD      |      7 | V6__hjorth_comp  | -0.355 |
| CD      |      8 | I__hjorth_comp   | -0.344 |
| HYP     |      1 | V6__ptp_raw      |  0.473 |
| HYP     |      2 | V5__ptp_raw      |  0.444 |
| HYP     |      3 | I__kurt          |  0.411 |
| HYP     |      4 | V5__spec_edge95  |  0.382 |
| HYP     |      5 | V4__max          | -0.376 |
| HYP     |      6 | V4__ptp_raw      |  0.355 |
| HYP     |      7 | V1__skew         |  0.347 |
| HYP     |      8 | III__ptp_raw     |  0.341 |

## mapping

| variant   | class   |         snomed | abbrev   | name                                      | name_source                  |
|:----------|:--------|---------------:|:---------|:------------------------------------------|:-----------------------------|
| base      | CD      |        6374002 | BBB      | bundle branch block                       | dx_scored.csv                |
| broad     | CD      |        6374002 | BBB      | bundle branch block                       | dx_scored.csv                |
| base      | CD      |       27885002 | 3AVB     | 3 degree atrioventricular block           | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |       27885002 | 3AVB     | 3 degree atrioventricular block           | ConditionNames_SNOMED-CT.csv |
| base      | CD      |       28189009 | 2AVB2    | 2 degree atrioventricular block(Type two) | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |       28189009 | 2AVB2    | 2 degree atrioventricular block(Type two) | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |       50799005 | AVD      | atrioventricular dissociation             | dx_unscored.csv              |
| base      | CD      |       54016002 | 2AVB1    | 2 degree atrioventricular block(Type one) | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |       54016002 | 2AVB1    | 2 degree atrioventricular block(Type one) | ConditionNames_SNOMED-CT.csv |
| base      | CD      |       59118001 | RBBB     | right bundle branch block                 | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |       59118001 | RBBB     | right bundle branch block                 | ConditionNames_SNOMED-CT.csv |
| strict    | CD      |       59118001 | RBBB     | right bundle branch block                 | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |       74390002 | WPW      | WPW                                       | ConditionNames_SNOMED-CT.csv |
| base      | CD      |      164909002 | LFBBB    | left front bundle branch block            | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |      164909002 | LFBBB    | left front bundle branch block            | ConditionNames_SNOMED-CT.csv |
| strict    | CD      |      164909002 | LFBBB    | left front bundle branch block            | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |      164942001 | FQRS     | fQRS Wave                                 | ConditionNames_SNOMED-CT.csv |
| base      | CD      |      195042002 | 2AVB     | 2 degree atrioventricular block           | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |      195042002 | 2AVB     | 2 degree atrioventricular block           | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |      195060002 | VPE      | ventricular preexcitation                 | ConditionNames_SNOMED-CT.csv |
| base      | CD      |      233917008 | AVB      | atrioventricular block                    | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |      233917008 | AVB      | atrioventricular block                    | ConditionNames_SNOMED-CT.csv |
| base      | CD      |      270492004 | 1AVB     | 1 degree atrioventricular block           | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |      270492004 | 1AVB     | 1 degree atrioventricular block           | ConditionNames_SNOMED-CT.csv |
| base      | CD      |      445118002 | LAnFB    | left anterior fascicular block            | dx_scored.csv                |
| broad     | CD      |      445118002 | LAnFB    | left anterior fascicular block            | dx_scored.csv                |
| base      | CD      |      698252002 | IVB      | Intraventricular block                    | ConditionNames_SNOMED-CT.csv |
| broad     | CD      |      698252002 | IVB      | Intraventricular block                    | ConditionNames_SNOMED-CT.csv |
| base      | CD      |      713426002 | IRBBB    | incomplete right bundle branch block      | dx_scored.csv                |
| broad     | CD      |      713426002 | IRBBB    | incomplete right bundle branch block      | dx_scored.csv                |
| base      | CD      |      713427006 | CRBBB    | complete right bundle branch block        | dx_scored.csv                |
| broad     | CD      |      713427006 | CRBBB    | complete right bundle branch block        | dx_scored.csv                |
| base      | CD      |      733534002 | CLBBB    | complete left bundle branch block         | dx_scored.csv                |
| broad     | CD      |      733534002 | CLBBB    | complete left bundle branch block         | dx_scored.csv                |
| base      | HYP     |       55827005 | LVHV     | left ventricular high voltage             | dx_unscored.csv              |
| broad     | HYP     |       55827005 | LVHV     | left ventricular high voltage             | dx_unscored.csv              |
| base      | HYP     |       89792004 | RVH      | right ventricle hypertrophy               | ConditionNames_SNOMED-CT.csv |
| broad     | HYP     |       89792004 | RVH      | right ventricle hypertrophy               | ConditionNames_SNOMED-CT.csv |
| base      | HYP     |      164873001 | LVH      | left ventricle hypertrophy                | ConditionNames_SNOMED-CT.csv |
| broad     | HYP     |      164873001 | LVH      | left ventricle hypertrophy                | ConditionNames_SNOMED-CT.csv |
| strict    | HYP     |      164873001 | LVH      | left ventricle hypertrophy                | ConditionNames_SNOMED-CT.csv |
| base      | HYP     |      446358003 | RAH      | right atrial hypertrophy                  | ConditionNames_SNOMED-CT.csv |
| broad     | HYP     |      446358003 | RAH      | right atrial hypertrophy                  | ConditionNames_SNOMED-CT.csv |
| broad     | HYP     | 67751000119106 | RAHV     | right atrial  high voltage                | dx_unscored.csv              |
| base      | MI      |       54329005 | AnMI     | anterior myocardial infarction            | dx_unscored.csv              |
| broad     | MI      |       54329005 | AnMI     | anterior myocardial infarction            | dx_unscored.csv              |
| base      | MI      |       57054005 | AMI      | acute myocardial infarction               | dx_unscored.csv              |
| broad     | MI      |       57054005 | AMI      | acute myocardial infarction               | dx_unscored.csv              |
| base      | MI      |      164865005 | MISW     | Myocardial infraction in the side wall    | ConditionNames_SNOMED-CT.csv |
| broad     | MI      |      164865005 | MISW     | Myocardial infraction in the side wall    | ConditionNames_SNOMED-CT.csv |
| strict    | MI      |      164865005 | MISW     | Myocardial infraction in the side wall    | ConditionNames_SNOMED-CT.csv |
| base      | STTC    |       55930002 | STC      | s t changes                               | dx_unscored.csv              |
| broad     | STTC    |       55930002 | STC      | s t changes                               | dx_unscored.csv              |
| base      | STTC    |       59931005 | TWO      | T wave opposite                           | ConditionNames_SNOMED-CT.csv |
| broad     | STTC    |       59931005 | TWO      | T wave opposite                           | ConditionNames_SNOMED-CT.csv |
| base      | STTC    |      164930006 | STE      | ST extension                              | ConditionNames_SNOMED-CT.csv |
| broad     | STTC    |      164930006 | STE      | ST extension                              | ConditionNames_SNOMED-CT.csv |
| strict    | STTC    |      164930006 | STE      | ST extension                              | ConditionNames_SNOMED-CT.csv |
| base      | STTC    |      164931005 | STTU     | ST tilt up                                | ConditionNames_SNOMED-CT.csv |
| broad     | STTC    |      164931005 | STTU     | ST tilt up                                | ConditionNames_SNOMED-CT.csv |
| strict    | STTC    |      164931005 | STTU     | ST tilt up                                | ConditionNames_SNOMED-CT.csv |
| base      | STTC    |      164934002 | TWC      | T wave Change                             | ConditionNames_SNOMED-CT.csv |
| broad     | STTC    |      164934002 | TWC      | T wave Change                             | ConditionNames_SNOMED-CT.csv |
| broad     | STTC    |      164937009 | UW       | U wave                                    | ConditionNames_SNOMED-CT.csv |
| broad     | STTC    |      428417006 | ERV      | Early repolarization of the ventricles    | ConditionNames_SNOMED-CT.csv |
| base      | STTC    |      428750005 | STTC     | ST-T Change                               | ConditionNames_SNOMED-CT.csv |
| broad     | STTC    |      428750005 | STTC     | ST-T Change                               | ConditionNames_SNOMED-CT.csv |
| strict    | STTC    |      428750005 | STTC     | ST-T Change                               | ConditionNames_SNOMED-CT.csv |
| base      | STTC    |      429622005 | STDD     | ST drop down                              | ConditionNames_SNOMED-CT.csv |
| broad     | STTC    |      429622005 | STDD     | ST drop down                              | ConditionNames_SNOMED-CT.csv |
| strict    | STTC    |      429622005 | STDD     | ST drop down                              | ConditionNames_SNOMED-CT.csv |

## confidence_bins

| direction               | eval set   | class   |     n | mean conf   | accuracy   | gap    |
|:------------------------|:-----------|:--------|------:|:------------|:-----------|:-------|
| A_PTBXL_to_Chapman      | in_domain  | ALL     |   503 | 0.899       | 0.867      | 0.032  |
| A_PTBXL_to_Chapman      | in_domain  | NORM    |   324 | 0.900       | 0.861      | 0.038  |
| A_PTBXL_to_Chapman      | in_domain  | MI      |    38 | 0.896       | 0.895      | 0.001  |
| A_PTBXL_to_Chapman      | in_domain  | STTC    |    45 | 0.897       | 0.911      | -0.014 |
| A_PTBXL_to_Chapman      | in_domain  | CD      |    79 | 0.897       | 0.861      | 0.036  |
| A_PTBXL_to_Chapman      | in_domain  | HYP     |    17 | 0.902       | 0.824      | 0.078  |
| A_PTBXL_to_Chapman      | cross      | ALL     | 10324 | 0.902       | 0.442      | 0.460  |
| A_PTBXL_to_Chapman      | cross      | NORM    |  5163 | 0.904       | 0.243      | 0.661  |
| A_PTBXL_to_Chapman      | cross      | MI      |   595 | 0.897       | 0.054      | 0.843  |
| A_PTBXL_to_Chapman      | cross      | STTC    |  2682 | 0.899       | 0.799      | 0.100  |
| A_PTBXL_to_Chapman      | cross      | CD      |  1173 | 0.902       | 0.564      | 0.338  |
| A_PTBXL_to_Chapman      | cross      | HYP     |   711 | 0.901       | 0.667      | 0.235  |
| A_PTBXL_to_Chapman      | cross_test | ALL     |  1530 | 0.902       | 0.439      | 0.463  |
| A_PTBXL_to_Chapman      | cross_test | NORM    |   783 | 0.903       | 0.232      | 0.671  |
| A_PTBXL_to_Chapman      | cross_test | MI      |    73 | 0.894       | 0.068      | 0.826  |
| A_PTBXL_to_Chapman      | cross_test | STTC    |   409 | 0.899       | 0.795      | 0.104  |
| A_PTBXL_to_Chapman      | cross_test | CD      |   165 | 0.903       | 0.521      | 0.382  |
| A_PTBXL_to_Chapman      | cross_test | HYP     |   100 | 0.904       | 0.730      | 0.174  |
| B_Chapman_to_PTBXL      | in_domain  | ALL     |   476 | 0.897       | 0.891      | 0.006  |
| B_Chapman_to_PTBXL      | in_domain  | NORM    |    35 | 0.893       | 0.829      | 0.064  |
| B_Chapman_to_PTBXL      | in_domain  | MI      |     1 | 0.894       | 1.000      | -0.106 |
| B_Chapman_to_PTBXL      | in_domain  | STTC    |   277 | 0.896       | 0.892      | 0.005  |
| B_Chapman_to_PTBXL      | in_domain  | CD      |    85 | 0.899       | 0.906      | -0.007 |
| B_Chapman_to_PTBXL      | in_domain  | HYP     |    78 | 0.900       | 0.897      | 0.002  |
| B_Chapman_to_PTBXL      | cross      | ALL     |   105 | 0.902       | 0.562      | 0.340  |
| B_Chapman_to_PTBXL      | cross      | NORM    |    12 | 0.901       | 0.250      | 0.651  |
| B_Chapman_to_PTBXL      | cross      | MI      |     1 | 0.852       | 1.000      | -0.148 |
| B_Chapman_to_PTBXL      | cross      | STTC    |    67 | 0.903       | 0.493      | 0.411  |
| B_Chapman_to_PTBXL      | cross      | CD      |    16 | 0.903       | 0.875      | 0.028  |
| B_Chapman_to_PTBXL      | cross      | HYP     |     9 | 0.899       | 0.889      | 0.011  |
| A_PTBXL_to_Chapman__mlp | in_domain  | ALL     |   537 | 0.904       | 0.799      | 0.105  |
| A_PTBXL_to_Chapman__mlp | in_domain  | NORM    |   262 | 0.906       | 0.794      | 0.112  |
| A_PTBXL_to_Chapman__mlp | in_domain  | MI      |    85 | 0.903       | 0.729      | 0.173  |
| A_PTBXL_to_Chapman__mlp | in_domain  | STTC    |    86 | 0.906       | 0.826      | 0.080  |
| A_PTBXL_to_Chapman__mlp | in_domain  | CD      |    69 | 0.903       | 0.855      | 0.048  |
| A_PTBXL_to_Chapman__mlp | in_domain  | HYP     |    35 | 0.888       | 0.829      | 0.060  |
| A_PTBXL_to_Chapman__mlp | cross      | ALL     | 11133 | 0.905       | 0.442      | 0.463  |
| A_PTBXL_to_Chapman__mlp | cross      | NORM    |  5026 | 0.907       | 0.258      | 0.648  |
| A_PTBXL_to_Chapman__mlp | cross      | MI      |   922 | 0.900       | 0.049      | 0.851  |
| A_PTBXL_to_Chapman__mlp | cross      | STTC    |  2988 | 0.904       | 0.751      | 0.153  |
| A_PTBXL_to_Chapman__mlp | cross      | CD      |  1312 | 0.904       | 0.533      | 0.371  |
| A_PTBXL_to_Chapman__mlp | cross      | HYP     |   885 | 0.904       | 0.715      | 0.188  |
| A_PTBXL_to_Chapman__mlp | cross_test | ALL     |  1677 | 0.906       | 0.451      | 0.455  |
| A_PTBXL_to_Chapman__mlp | cross_test | NORM    |   759 | 0.909       | 0.300      | 0.609  |
| A_PTBXL_to_Chapman__mlp | cross_test | MI      |   126 | 0.901       | 0.032      | 0.869  |
| A_PTBXL_to_Chapman__mlp | cross_test | STTC    |   474 | 0.903       | 0.707      | 0.196  |
| A_PTBXL_to_Chapman__mlp | cross_test | CD      |   181 | 0.906       | 0.519      | 0.387  |
| A_PTBXL_to_Chapman__mlp | cross_test | HYP     |   137 | 0.897       | 0.693      | 0.203  |
| B_Chapman_to_PTBXL__mlp | in_domain  | ALL     |   910 | 0.906       | 0.856      | 0.050  |
| B_Chapman_to_PTBXL__mlp | in_domain  | NORM    |   261 | 0.906       | 0.839      | 0.067  |
| B_Chapman_to_PTBXL__mlp | in_domain  | MI      |     1 | 0.886       | 0.000      | 0.886  |
| B_Chapman_to_PTBXL__mlp | in_domain  | STTC    |   411 | 0.907       | 0.856      | 0.050  |
| B_Chapman_to_PTBXL__mlp | in_domain  | CD      |    85 | 0.904       | 0.847      | 0.057  |
| B_Chapman_to_PTBXL__mlp | in_domain  | HYP     |   152 | 0.905       | 0.895      | 0.010  |
| B_Chapman_to_PTBXL__mlp | cross      | ALL     |   295 | 0.906       | 0.576      | 0.329  |
| B_Chapman_to_PTBXL__mlp | cross      | NORM    |   123 | 0.910       | 0.618      | 0.293  |
| B_Chapman_to_PTBXL__mlp | cross      | MI      |     0 | n/a         | n/a        | n/a    |
| B_Chapman_to_PTBXL__mlp | cross      | STTC    |    93 | 0.904       | 0.570      | 0.334  |
| B_Chapman_to_PTBXL__mlp | cross      | CD      |    42 | 0.901       | 0.690      | 0.210  |
| B_Chapman_to_PTBXL__mlp | cross      | HYP     |    37 | 0.900       | 0.324      | 0.576  |

## labeled_only

| direction               | eval set   | class   |   n_labeled |   n_unlabeled |   n_pos |   prevalence_labeled |   mean pred labeled |   ECE labeled |   Brier labeled |   AUC labeled |   mean pred unlabeled |
|:------------------------|:-----------|:--------|------------:|--------------:|--------:|---------------------:|--------------------:|--------------:|----------------:|--------------:|----------------------:|
| A_PTBXL_to_Chapman      | in_domain  | NORM    |        2158 |            40 |     963 |                0.446 |               0.481 |         0.038 |           0.138 |         0.886 |                 0.118 |
| A_PTBXL_to_Chapman      | in_domain  | MI      |        2158 |            40 |     550 |                0.255 |               0.226 |         0.033 |           0.137 |         0.828 |                 0.392 |
| A_PTBXL_to_Chapman      | in_domain  | STTC    |        2158 |            40 |     521 |                0.241 |               0.233 |         0.016 |           0.112 |         0.884 |                 0.181 |
| A_PTBXL_to_Chapman      | in_domain  | CD      |        2158 |            40 |     496 |                0.23  |               0.226 |         0.022 |           0.106 |         0.855 |                 0.386 |
| A_PTBXL_to_Chapman      | in_domain  | HYP     |        2158 |            40 |     262 |                0.121 |               0.112 |         0.021 |           0.072 |         0.864 |                 0.104 |
| A_PTBXL_to_Chapman      | cross      | NORM    |       24737 |         18919 |    6291 |                0.254 |               0.314 |         0.067 |           0.14  |         0.853 |                 0.529 |
| A_PTBXL_to_Chapman      | cross      | MI      |       24737 |         18919 |     204 |                0.008 |               0.214 |         0.206 |           0.097 |         0.828 |                 0.143 |
| A_PTBXL_to_Chapman      | cross      | STTC    |       24737 |         18919 |   13044 |                0.527 |               0.394 |         0.137 |           0.202 |         0.797 |                 0.199 |
| A_PTBXL_to_Chapman      | cross      | CD      |       24737 |         18919 |    4932 |                0.199 |               0.217 |         0.058 |           0.128 |         0.781 |                 0.158 |
| A_PTBXL_to_Chapman      | cross      | HYP     |       24737 |         18919 |    6135 |                0.248 |               0.204 |         0.073 |           0.138 |         0.856 |                 0.082 |
| A_PTBXL_to_Chapman      | cross_test | NORM    |        3707 |          2838 |     943 |                0.254 |               0.317 |         0.069 |           0.136 |         0.861 |                 0.521 |
| A_PTBXL_to_Chapman      | cross_test | MI      |        3707 |          2838 |      29 |                0.008 |               0.207 |         0.199 |           0.091 |         0.862 |                 0.142 |
| A_PTBXL_to_Chapman      | cross_test | STTC    |        3707 |          2838 |    1957 |                0.528 |               0.389 |         0.143 |           0.205 |         0.793 |                 0.199 |
| A_PTBXL_to_Chapman      | cross_test | CD      |        3707 |          2838 |     738 |                0.199 |               0.211 |         0.063 |           0.131 |         0.765 |                 0.162 |
| A_PTBXL_to_Chapman      | cross_test | HYP     |        3707 |          2838 |     919 |                0.248 |               0.203 |         0.075 |           0.137 |         0.857 |                 0.081 |
| B_Chapman_to_PTBXL      | in_domain  | NORM    |        3707 |          2838 |     943 |                0.254 |               0.154 |         0.1   |           0.114 |         0.927 |                 0.139 |
| B_Chapman_to_PTBXL      | in_domain  | MI      |        3707 |          2838 |      29 |                0.008 |               0.005 |         0.004 |           0.007 |         0.926 |                 0.003 |
| B_Chapman_to_PTBXL      | in_domain  | STTC    |        3707 |          2838 |    1957 |                0.528 |               0.379 |         0.149 |           0.184 |         0.844 |                 0.186 |
| B_Chapman_to_PTBXL      | in_domain  | CD      |        3707 |          2838 |     738 |                0.199 |               0.143 |         0.056 |           0.103 |         0.844 |                 0.071 |
| B_Chapman_to_PTBXL      | in_domain  | HYP     |        3707 |          2838 |     919 |                0.248 |               0.184 |         0.071 |           0.112 |         0.901 |                 0.073 |
| B_Chapman_to_PTBXL      | cross      | NORM    |        2158 |            40 |     963 |                0.446 |               0.147 |         0.313 |           0.336 |         0.63  |                 0.033 |
| B_Chapman_to_PTBXL      | cross      | MI      |        2158 |            40 |     550 |                0.255 |               0.008 |         0.247 |           0.246 |         0.716 |                 0.02  |
| B_Chapman_to_PTBXL      | cross      | STTC    |        2158 |            40 |     521 |                0.241 |               0.305 |         0.129 |           0.216 |         0.705 |                 0.374 |
| B_Chapman_to_PTBXL      | cross      | CD      |        2158 |            40 |     496 |                0.23  |               0.091 |         0.14  |           0.166 |         0.703 |                 0.137 |
| B_Chapman_to_PTBXL      | cross      | HYP     |        2158 |            40 |     262 |                0.121 |               0.082 |         0.052 |           0.094 |         0.697 |                 0.05  |
| A_PTBXL_to_Chapman__mlp | in_domain  | NORM    |        2158 |            40 |     963 |                0.446 |               0.492 |         0.056 |           0.13  |         0.902 |                 0.113 |
| A_PTBXL_to_Chapman__mlp | in_domain  | MI      |        2158 |            40 |     550 |                0.255 |               0.234 |         0.056 |           0.134 |         0.846 |                 0.366 |
| A_PTBXL_to_Chapman__mlp | in_domain  | STTC    |        2158 |            40 |     521 |                0.241 |               0.237 |         0.027 |           0.111 |         0.891 |                 0.174 |
| A_PTBXL_to_Chapman__mlp | in_domain  | CD      |        2158 |            40 |     496 |                0.23  |               0.214 |         0.04  |           0.103 |         0.866 |                 0.347 |
| A_PTBXL_to_Chapman__mlp | in_domain  | HYP     |        2158 |            40 |     262 |                0.121 |               0.116 |         0.032 |           0.072 |         0.872 |                 0.077 |
| A_PTBXL_to_Chapman__mlp | cross      | NORM    |       24737 |         18919 |    6291 |                0.254 |               0.311 |         0.074 |           0.132 |         0.879 |                 0.575 |
| A_PTBXL_to_Chapman__mlp | cross      | MI      |       24737 |         18919 |     204 |                0.008 |               0.218 |         0.21  |           0.112 |         0.893 |                 0.131 |
| A_PTBXL_to_Chapman__mlp | cross      | STTC    |       24737 |         18919 |   13044 |                0.527 |               0.406 |         0.134 |           0.195 |         0.816 |                 0.181 |
| A_PTBXL_to_Chapman__mlp | cross      | CD      |       24737 |         18919 |    4932 |                0.199 |               0.226 |         0.081 |           0.129 |         0.792 |                 0.149 |
| A_PTBXL_to_Chapman__mlp | cross      | HYP     |       24737 |         18919 |    6135 |                0.248 |               0.216 |         0.062 |           0.133 |         0.847 |                 0.07  |
| A_PTBXL_to_Chapman__mlp | cross_test | NORM    |        3707 |          2838 |     943 |                0.254 |               0.317 |         0.077 |           0.129 |         0.886 |                 0.569 |
| A_PTBXL_to_Chapman__mlp | cross_test | MI      |        3707 |          2838 |      29 |                0.008 |               0.216 |         0.208 |           0.111 |         0.891 |                 0.13  |
| A_PTBXL_to_Chapman__mlp | cross_test | STTC    |        3707 |          2838 |    1957 |                0.528 |               0.399 |         0.142 |           0.197 |         0.815 |                 0.184 |
| A_PTBXL_to_Chapman__mlp | cross_test | CD      |        3707 |          2838 |     738 |                0.199 |               0.223 |         0.088 |           0.131 |         0.77  |                 0.151 |
| A_PTBXL_to_Chapman__mlp | cross_test | HYP     |        3707 |          2838 |     919 |                0.248 |               0.217 |         0.058 |           0.128 |         0.853 |                 0.072 |
| B_Chapman_to_PTBXL__mlp | in_domain  | NORM    |        3707 |          2838 |     943 |                0.254 |               0.214 |         0.044 |           0.064 |         0.968 |                 0.076 |
| B_Chapman_to_PTBXL__mlp | in_domain  | MI      |        3707 |          2838 |      29 |                0.008 |               0.007 |         0.002 |           0.007 |         0.899 |                 0.003 |
| B_Chapman_to_PTBXL__mlp | in_domain  | STTC    |        3707 |          2838 |    1957 |                0.528 |               0.41  |         0.119 |           0.158 |         0.881 |                 0.147 |
| B_Chapman_to_PTBXL__mlp | in_domain  | CD      |        3707 |          2838 |     738 |                0.199 |               0.17  |         0.037 |           0.089 |         0.884 |                 0.07  |
| B_Chapman_to_PTBXL__mlp | in_domain  | HYP     |        3707 |          2838 |     919 |                0.248 |               0.205 |         0.047 |           0.077 |         0.951 |                 0.046 |
| B_Chapman_to_PTBXL__mlp | cross      | NORM    |        2158 |            40 |     963 |                0.446 |               0.24  |         0.294 |           0.33  |         0.583 |                 0.03  |
| B_Chapman_to_PTBXL__mlp | cross      | MI      |        2158 |            40 |     550 |                0.255 |               0.006 |         0.249 |           0.248 |         0.589 |                 0.024 |
| B_Chapman_to_PTBXL__mlp | cross      | STTC    |        2158 |            40 |     521 |                0.241 |               0.362 |         0.185 |           0.247 |         0.718 |                 0.526 |
| B_Chapman_to_PTBXL__mlp | cross      | CD      |        2158 |            40 |     496 |                0.23  |               0.148 |         0.137 |           0.168 |         0.72  |                 0.252 |
| B_Chapman_to_PTBXL__mlp | cross      | HYP     |        2158 |            40 |     262 |                0.121 |               0.133 |         0.15  |           0.162 |         0.707 |                 0.275 |

## prior_shift

| direction               | eval set   | class   |   pi source |   pi target (oracle) |   mean pred before |   mean pred after |   ECE before |   ECE after |   Brier before |   Brier after |   AUC before |   AUC after |
|:------------------------|:-----------|:--------|------------:|---------------------:|-------------------:|------------------:|-------------:|------------:|---------------:|--------------:|-------------:|------------:|
| A_PTBXL_to_Chapman      | in_domain  | NORM    |       0.436 |                0.438 |              0.474 |             0.475 |        0.039 |       0.039 |          0.137 |         0.137 |        0.889 |       0.889 |
| A_PTBXL_to_Chapman      | in_domain  | MI      |       0.251 |                0.25  |              0.229 |             0.228 |        0.029 |       0.028 |          0.139 |         0.139 |        0.821 |       0.821 |
| A_PTBXL_to_Chapman      | in_domain  | STTC    |       0.24  |                0.237 |              0.232 |             0.23  |        0.016 |       0.018 |          0.111 |         0.111 |        0.883 |       0.883 |
| A_PTBXL_to_Chapman      | in_domain  | CD      |       0.224 |                0.226 |              0.229 |             0.229 |        0.025 |       0.025 |          0.109 |         0.109 |        0.85  |       0.85  |
| A_PTBXL_to_Chapman      | in_domain  | HYP     |       0.122 |                0.119 |              0.112 |             0.111 |        0.022 |       0.021 |          0.071 |         0.071 |        0.864 |       0.864 |
| A_PTBXL_to_Chapman      | in_domain  | MACRO   |             |                      |                    |                   |        0.014 |       0.013 |          0.113 |         0.113 |              |             |
| A_PTBXL_to_Chapman      | cross      | NORM    |       0.436 |                0.144 |              0.407 |             0.233 |        0.265 |       0.127 |          0.25  |         0.164 |        0.714 |       0.714 |
| A_PTBXL_to_Chapman      | cross      | MI      |       0.251 |                0.005 |              0.183 |             0.008 |        0.178 |       0.003 |          0.077 |         0.006 |        0.853 |       0.853 |
| A_PTBXL_to_Chapman      | cross      | STTC    |       0.24  |                0.299 |              0.31  |             0.345 |        0.068 |       0.092 |          0.157 |         0.163 |        0.802 |       0.802 |
| A_PTBXL_to_Chapman      | cross      | CD      |       0.224 |                0.113 |              0.192 |             0.126 |        0.085 |       0.041 |          0.103 |         0.089 |        0.779 |       0.779 |
| A_PTBXL_to_Chapman      | cross      | HYP     |       0.122 |                0.141 |              0.151 |             0.164 |        0.03  |       0.028 |          0.092 |         0.092 |        0.882 |       0.882 |
| A_PTBXL_to_Chapman      | cross      | MACRO   |             |                      |                    |                   |        0.114 |       0.054 |          0.136 |         0.103 |              |             |
| A_PTBXL_to_Chapman      | cross_test | NORM    |       0.436 |                0.144 |              0.406 |             0.231 |        0.262 |       0.117 |          0.244 |         0.16  |        0.726 |       0.726 |
| A_PTBXL_to_Chapman      | cross_test | MI      |       0.251 |                0.004 |              0.179 |             0.007 |        0.175 |       0.003 |          0.074 |         0.005 |        0.882 |       0.882 |
| A_PTBXL_to_Chapman      | cross_test | STTC    |       0.24  |                0.299 |              0.307 |             0.342 |        0.073 |       0.092 |          0.159 |         0.164 |        0.797 |       0.797 |
| A_PTBXL_to_Chapman      | cross_test | CD      |       0.224 |                0.113 |              0.19  |             0.124 |        0.088 |       0.046 |          0.105 |         0.092 |        0.76  |       0.76  |
| A_PTBXL_to_Chapman      | cross_test | HYP     |       0.122 |                0.14  |              0.15  |             0.163 |        0.03  |       0.033 |          0.091 |         0.091 |        0.883 |       0.883 |
| A_PTBXL_to_Chapman      | cross_test | MACRO   |             |                      |                    |                   |        0.113 |       0.054 |          0.135 |         0.102 |              |             |
| B_Chapman_to_PTBXL      | in_domain  | NORM    |       0.144 |                0.144 |              0.147 |             0.147 |        0.015 |       0.015 |          0.084 |         0.084 |        0.883 |       0.883 |
| B_Chapman_to_PTBXL      | in_domain  | MI      |       0.005 |                0.004 |              0.004 |             0.004 |        0.001 |       0.001 |          0.004 |         0.004 |        0.927 |       0.927 |
| B_Chapman_to_PTBXL      | in_domain  | STTC    |       0.299 |                0.299 |              0.295 |             0.295 |        0.019 |       0.019 |          0.135 |         0.135 |        0.848 |       0.848 |
| B_Chapman_to_PTBXL      | in_domain  | CD      |       0.113 |                0.113 |              0.112 |             0.112 |        0.01  |       0.01  |          0.066 |         0.066 |        0.849 |       0.849 |
| B_Chapman_to_PTBXL      | in_domain  | HYP     |       0.141 |                0.14  |              0.136 |             0.136 |        0.021 |       0.022 |          0.072 |         0.072 |        0.91  |       0.91  |
| B_Chapman_to_PTBXL      | in_domain  | MACRO   |             |                      |                    |                   |        0.008 |       0.008 |          0.072 |         0.072 |              |             |
| B_Chapman_to_PTBXL      | cross      | NORM    |       0.144 |                0.438 |              0.145 |             0.286 |        0.306 |       0.228 |          0.33  |         0.298 |        0.636 |       0.636 |
| B_Chapman_to_PTBXL      | cross      | MI      |       0.005 |                0.25  |              0.009 |             0.195 |        0.242 |       0.102 |          0.241 |         0.177 |        0.71  |       0.71  |
| B_Chapman_to_PTBXL      | cross      | STTC    |       0.299 |                0.237 |              0.307 |             0.275 |        0.132 |       0.14  |          0.216 |         0.215 |        0.703 |       0.703 |
| B_Chapman_to_PTBXL      | cross      | CD      |       0.113 |                0.226 |              0.092 |             0.152 |        0.134 |       0.08  |          0.164 |         0.152 |        0.699 |       0.699 |
| B_Chapman_to_PTBXL      | cross      | HYP     |       0.141 |                0.119 |              0.081 |             0.072 |        0.051 |       0.053 |          0.093 |         0.093 |        0.699 |       0.699 |
| B_Chapman_to_PTBXL      | cross      | MACRO   |             |                      |                    |                   |        0.166 |       0.117 |          0.209 |         0.187 |              |             |
| A_PTBXL_to_Chapman__mlp | in_domain  | NORM    |       0.436 |                0.438 |              0.485 |             0.486 |        0.056 |       0.056 |          0.129 |         0.129 |        0.904 |       0.904 |
| A_PTBXL_to_Chapman__mlp | in_domain  | MI      |       0.251 |                0.25  |              0.236 |             0.235 |        0.056 |       0.055 |          0.136 |         0.136 |        0.841 |       0.841 |
| A_PTBXL_to_Chapman__mlp | in_domain  | STTC    |       0.24  |                0.237 |              0.235 |             0.234 |        0.027 |       0.027 |          0.111 |         0.111 |        0.89  |       0.89  |
| A_PTBXL_to_Chapman__mlp | in_domain  | CD      |       0.224 |                0.226 |              0.216 |             0.217 |        0.043 |       0.044 |          0.105 |         0.105 |        0.862 |       0.862 |
| A_PTBXL_to_Chapman__mlp | in_domain  | HYP     |       0.122 |                0.119 |              0.116 |             0.114 |        0.031 |       0.029 |          0.071 |         0.071 |        0.871 |       0.871 |
| A_PTBXL_to_Chapman__mlp | in_domain  | MACRO   |             |                      |                    |                   |        0.038 |       0.036 |          0.11  |         0.111 |              |             |
| A_PTBXL_to_Chapman__mlp | cross      | NORM    |       0.436 |                0.144 |              0.425 |             0.283 |        0.285 |       0.178 |          0.276 |         0.197 |        0.73  |       0.73  |
| A_PTBXL_to_Chapman__mlp | cross      | MI      |       0.251 |                0.005 |              0.18  |             0.011 |        0.176 |       0.006 |          0.088 |         0.006 |        0.913 |       0.913 |
| A_PTBXL_to_Chapman__mlp | cross      | STTC    |       0.24  |                0.299 |              0.309 |             0.338 |        0.078 |       0.092 |          0.152 |         0.157 |        0.823 |       0.823 |
| A_PTBXL_to_Chapman__mlp | cross      | CD      |       0.224 |                0.113 |              0.193 |             0.135 |        0.094 |       0.058 |          0.104 |         0.089 |        0.795 |       0.795 |
| A_PTBXL_to_Chapman__mlp | cross      | HYP     |       0.122 |                0.141 |              0.153 |             0.164 |        0.03  |       0.032 |          0.087 |         0.088 |        0.878 |       0.878 |
| A_PTBXL_to_Chapman__mlp | cross      | MACRO   |             |                      |                    |                   |        0.123 |       0.071 |          0.141 |         0.107 |              |             |
| A_PTBXL_to_Chapman__mlp | cross_test | NORM    |       0.436 |                0.144 |              0.426 |             0.283 |        0.285 |       0.17  |          0.271 |         0.19  |        0.743 |       0.743 |
| A_PTBXL_to_Chapman__mlp | cross_test | MI      |       0.251 |                0.004 |              0.179 |             0.011 |        0.174 |       0.007 |          0.086 |         0.006 |        0.909 |       0.909 |
| A_PTBXL_to_Chapman__mlp | cross_test | STTC    |       0.24  |                0.299 |              0.306 |             0.335 |        0.081 |       0.094 |          0.155 |         0.159 |        0.817 |       0.817 |
| A_PTBXL_to_Chapman__mlp | cross_test | CD      |       0.224 |                0.113 |              0.192 |             0.133 |        0.102 |       0.062 |          0.106 |         0.09  |        0.774 |       0.774 |
| A_PTBXL_to_Chapman__mlp | cross_test | HYP     |       0.122 |                0.14  |              0.154 |             0.165 |        0.027 |       0.033 |          0.084 |         0.085 |        0.881 |       0.881 |
| A_PTBXL_to_Chapman__mlp | cross_test | MACRO   |             |                      |                    |                   |        0.125 |       0.07  |          0.14  |         0.106 |              |             |
| B_Chapman_to_PTBXL__mlp | in_domain  | NORM    |       0.144 |                0.144 |              0.154 |             0.154 |        0.012 |       0.012 |          0.05  |         0.05  |        0.962 |       0.962 |
| B_Chapman_to_PTBXL__mlp | in_domain  | MI      |       0.005 |                0.004 |              0.005 |             0.005 |        0.002 |       0.001 |          0.004 |         0.004 |        0.914 |       0.914 |
| B_Chapman_to_PTBXL__mlp | in_domain  | STTC    |       0.299 |                0.299 |              0.296 |             0.296 |        0.031 |       0.031 |          0.119 |         0.119 |        0.889 |       0.889 |
| B_Chapman_to_PTBXL__mlp | in_domain  | CD      |       0.113 |                0.113 |              0.127 |             0.127 |        0.02  |       0.02  |          0.059 |         0.059 |        0.888 |       0.888 |
| B_Chapman_to_PTBXL__mlp | in_domain  | HYP     |       0.141 |                0.14  |              0.136 |             0.136 |        0.009 |       0.009 |          0.051 |         0.051 |        0.957 |       0.957 |
| B_Chapman_to_PTBXL__mlp | in_domain  | MACRO   |             |                      |                    |                   |        0.01  |       0.01  |          0.057 |         0.057 |              |             |
| B_Chapman_to_PTBXL__mlp | cross      | NORM    |       0.144 |                0.438 |              0.236 |             0.328 |        0.289 |       0.303 |          0.324 |         0.333 |        0.586 |       0.585 |
| B_Chapman_to_PTBXL__mlp | cross      | MI      |       0.005 |                0.25  |              0.007 |             0.101 |        0.244 |       0.179 |          0.244 |         0.211 |        0.586 |       0.583 |
| B_Chapman_to_PTBXL__mlp | cross      | STTC    |       0.299 |                0.237 |              0.365 |             0.342 |        0.189 |       0.195 |          0.25  |         0.25  |        0.713 |       0.713 |
| B_Chapman_to_PTBXL__mlp | cross      | CD      |       0.113 |                0.226 |              0.15  |             0.197 |        0.136 |       0.119 |          0.168 |         0.167 |        0.717 |       0.717 |
| B_Chapman_to_PTBXL__mlp | cross      | HYP     |       0.141 |                0.119 |              0.136 |             0.131 |        0.152 |       0.15  |          0.164 |         0.163 |        0.704 |       0.704 |
| B_Chapman_to_PTBXL__mlp | cross      | MACRO   |             |                      |                    |                   |        0.201 |       0.187 |          0.23  |         0.225 |              |             |

