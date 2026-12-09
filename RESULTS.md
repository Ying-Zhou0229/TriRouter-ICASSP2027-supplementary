# Supplementary Results

## Reading the tables

Every mean first averages seeds 7, 13, and 42 within each subject and then averages subjects with equal weight. The reported ± value is the sample standard deviation across these subject means. A difference is target minus reference, calculated before rounding. An equal-rate average gives each listed missingness level equal weight within each subject. Detailed definitions and protocol scope appear in [PROTOCOL.md](PROTOCOL.md).

Paired p values use exact two-sided subject-level sign flips after averaging training seeds within each subject. Holm correction is applied across the individual missingness levels within each comparison. Average rows are separate exploratory, unadjusted comparisons; the correction does not extend across the entire collection of experiments.

For BNCI2014-001, nominal 0%, 25%, 50%, and 75% correspond to 0, 6, 11, and 16 missing electrodes out of 22. The router uses the actual mask-derived fraction. For PhysioNet they correspond to 0, 16, 32, and 48 out of 64. Low-channel results use exact numbers removed out of three.

## 1. Missingness-dependent routing versus fixed fusion

Both conditions use the same trained branches and shared test masks. For each subject and seed, fixed fusion uses one validation-tuned weight vector across all test missingness levels, whereas adaptive routing uses a validation-calibrated weight template conditioned on the missing fraction.

| Setting | Fixed fusion (%) | Adaptive routing (%) | Difference (pp) | Subjects improved | Paired p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0% | 64.24 ± 10.09 | 66.37 ± 12.76 | +2.13 | 7/9 | 0.0977 | 0.2930 |
| 25% | 57.96 ± 10.30 | 61.43 ± 12.45 | +3.47 | 8/9 | 0.0078 | 0.0312 |
| 50% | 51.30 ± 9.20 | 50.73 ± 10.26 | -0.57 | 2/9 | 0.2070 | 0.4141 |
| 75% | 43.31 ± 6.70 | 44.53 ± 7.95 | +1.22 | 7/9 | 0.3594 | 0.4141 |
| Equal-rate average | 54.20 ± 8.88 | 55.77 ± 10.76 | +1.57 | 6/9 | 0.0820 | — |

Adaptive routing improves accuracy by 3.47 percentage points at 25% nominal missingness, with gains in eight of nine subjects and Holm-adjusted p = 0.03125. Across rates, its equal-weight mean is 55.77% versus 54.20% for fixed fusion (difference +1.57 points; unadjusted p = 0.0820). The 50% condition favors fixed fusion by 0.57 points, identifying a condition where adapting the weights offers no gain.

### Prior weights, calibrated weights, and branch accuracy

The following triplets are ordered as discriminative preservation / mask robustness / latent compensation. Weights are evaluated at actual mask fractions and grouped under the nominal labels.

| Nominal rate | Prior weights (%) | Calibrated weights (%) | Branch accuracy (%) |
| --- | --- | --- | --- |
| 0% | 95.00 / 4.00 / 1.00 | 94.30 / 4.55 / 1.15 | 66.05 / 60.04 / 58.78 |
| 25% | 74.09 / 19.09 / 6.82 | 70.94 / 21.09 / 7.97 | 59.39 / 54.22 / 52.55 |
| 50% | 15.00 / 30.00 / 55.00 | 11.82 / 27.47 / 60.71 | 43.84 / 45.14 / 49.07 |
| 75% | 4.09 / 13.64 / 82.27 | 2.94 / 10.86 / 86.20 | 33.94 / 36.50 / 44.34 |

![Routing profiles](figures/routing_profiles.png)

The compensation branch has the highest standalone accuracy at 50% and 75% in this evaluation. Its mean weight increases from 55.00% to 60.71% at 50% and from 82.27% to 86.20% at 75%. These profiles describe allocation; the fixed-fusion experiment tests the effect on decoding. A comparison against an uncalibrated predefined-prior fusion would be needed to isolate the accuracy benefit of calibration itself.

Sources: [routing runs](data/routing_runs.csv), [routing comparison](tables/routing_comparison.csv), [routing profiles](tables/routing_profiles.csv).

## 2. Auxiliary log-bandpower loss

We retained the compensation architecture and reconstruction head and compared loss weights λ = 0 and λ = 0.05. Each variant was trained for 500 epochs for nine subjects and three seeds, giving 54 runs. Checkpoints were selected using validation accuracy averaged across the four missingness levels. This ablation evaluates **standalone compensation-branch decoding**.

| Setting | Without bandpower loss (%) | With bandpower loss (%) | Difference (pp) | Subjects improved | Paired p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0% | 57.24 ± 10.90 | 58.86 ± 11.80 | +1.62 | 6/9 | 0.1523 | 0.4688 |
| 25% | 51.14 ± 9.66 | 52.35 ± 9.93 | +1.21 | 7/9 | 0.1172 | 0.4688 |
| 50% | 48.75 ± 8.71 | 48.55 ± 9.62 | -0.21 | 2/9 | 0.6484 | 1.0000 |
| 75% | 43.96 ± 7.22 | 43.84 ± 7.81 | -0.12 | 4/9 | 0.8828 | 1.0000 |
| Equal-rate average | 50.27 ± 8.96 | 50.90 ± 9.69 | +0.63 | 5/9 | 0.2617 | — |
| 50% / 75% average | 46.35 ± 7.94 | 46.19 ± 8.64 | -0.16 | 4/9 | 0.6719 | — |

Mean classification accuracy changes by +1.62, +1.21, −0.21, and −0.12 percentage points across the four rates. The equal-rate mean difference is +0.63 points (paired p = 0.2617), while the 50%/75% mean difference is −0.16 points (p = 0.6719). The following reconstruction measurements clarify the contribution of the auxiliary objective as spectral supervision.

### Reconstruction quality

| Nominal rate | MAE without loss | MAE with loss | Pearson r without loss | Pearson r with loss |
| --- | ---: | ---: | ---: | ---: |
| 25% | 1.172 | 0.358 | 0.082 | 0.909 |
| 50% | 1.165 | 0.358 | 0.083 | 0.920 |
| 75% | 1.161 | 0.384 | 0.088 | 0.920 |

![Auxiliary-loss reconstruction and classification results](figures/bandpower_diagnostic.png)

Pearson's r is calculated by pooling predicted and target log-bandpower across trials, missing electrodes, and frequency bands within each subject/seed/rate evaluation. This measures spectral agreement and can be influenced by shared spectral structure and the electrodes included at each rate. The classification ablation separately measures the effect of the loss on decoding. A direct test of classification from reconstructed features would be needed to assess their class-discriminative information.

The λ = 0 reconstruction head receives no direct bandpower supervision. Consequently, this comparison measures the effect of spectral supervision on the reconstruction readout; it does not quantify all spectral information available in the latent representation.

Sources: [classification runs](data/bandpower_classification_runs.csv), [reconstruction runs](data/bandpower_quality_runs.csv), [classification table](tables/bandpower_classification_comparison.csv), [quality table](tables/bandpower_quality.csv).

## 3. Regional missingness: DSF-CTNet versus TriRouter

We evaluated TriRouter and DSF-CTNet using shared sensorimotor-region masks and their existing trained weights. TriRouter's routing template was calibrated on validation data using the corresponding regional missingness conditions.

| Setting | DSF-CTNet (%) | TriRouter (%) | Difference (pp) | Subjects improved | Paired p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 25% | 65.77 ± 11.61 | 61.74 ± 12.23 | -4.03 | 0/9 | 0.0039 | 0.0117 |
| 50% | 49.91 ± 8.03 | 51.89 ± 8.99 | +1.98 | 5/9 | 0.4492 | 0.4492 |
| 75% | 37.95 ± 5.95 | 43.78 ± 7.66 | +5.83 | 6/9 | 0.0586 | 0.1172 |
| Equal-rate average | 51.21 ± 7.69 | 52.47 ± 9.45 | +1.26 | 5/9 | 0.5078 | — |

TriRouter has higher mean accuracy at 50% and 75%, with differences of +1.98 and +5.83 points. The 75% comparison has Holm-adjusted p = 0.1172. At 25%, DSF-CTNet leads by 4.03 points across all nine subject means. The equal-rate mean difference is +1.26 points (paired p = 0.5078), illustrating how relative performance changes with the severity of regional loss.

Sources: [regional runs](data/regional_runs.csv), [regional table](tables/regional_comparison.csv).

## 4. Low-channel evaluation on BNCI2014-004

| Setting | DSF-CTNet (%) | TriRouter (%) | Difference (pp) | Subjects improved | Paired p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 / 3 removed | 84.67 ± 9.27 | 83.01 ± 9.48 | -1.66 | 1/9 | 0.0156 | 0.0312 |
| 1 / 3 removed | 75.95 ± 8.12 | 77.63 ± 9.30 | +1.68 | 7/9 | 0.1133 | 0.1133 |
| 2 / 3 removed | 52.80 ± 2.42 | 62.20 ± 5.92 | +9.40 | 9/9 | 0.0039 | 0.0117 |
| Equal-rate average | 71.14 ± 6.16 | 74.28 ± 7.74 | +3.14 | 9/9 | 0.0039 | — |

With one electrode remaining, TriRouter reaches 62.20% versus 52.80%, a 9.40-point gain across all nine subject means (Holm-adjusted p = 0.01171875). The binary uniform-guess reference is 50%. The equal-rate mean favors TriRouter by 3.14 points, while complete-input accuracy favors DSF-CTNet by 1.66 points.

Sources: [BNCI2014-004 runs](data/bnci004_runs.csv), [BNCI2014-004 table](tables/bnci004_comparison.csv).

## 5. PhysioNet EEGMMIDB subset

The additional evaluation uses subjects S001–S012, 64 electrodes, and four motor-imagery classes. Runs R04/R06/R08/R10 form the 60-trial training/validation pool per subject; R12/R14 provide 30 held-out test trials. The input window is four seconds. The release includes the original [file and split manifest](metadata/physionet_mi_manifest.json).

| Setting | DSF-CTNet (%) | TriRouter (%) | Difference (pp) | Subjects improved | Paired p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0% | 46.57 ± 12.56 | 47.41 ± 13.48 | +0.83 | 6/12 | 0.4551 | 1.0000 |
| 25% | 43.06 ± 13.94 | 44.26 ± 10.68 | +1.20 | 5/12 | 0.4902 | 1.0000 |
| 50% | 41.85 ± 12.67 | 41.39 ± 12.15 | -0.46 | 5/12 | 0.8555 | 1.0000 |
| 75% | 36.20 ± 8.63 | 38.06 ± 13.09 | +1.85 | 6/12 | 0.4878 | 1.0000 |
| Equal-rate average | 41.92 ± 11.23 | 42.78 ± 11.36 | +0.86 | 6/12 | 0.5020 | — |

This evaluation extends the comparison to a second multichannel dataset using dataset-specific training on subjects S001–S012. Mean accuracy across the four rates is 42.78% for TriRouter and 41.92% for DSF-CTNet (difference +0.86 points; unadjusted paired p = 0.5020). The additional dataset broadens the evaluation scope, with no statistically significant overall difference on the tested subset.

Sources: [PhysioNet runs](data/physionet_runs.csv), [PhysioNet table](tables/physionet_comparison.csv), [dataset](https://physionet.org/content/eegmmidb/1.0.0/).

## 6. Nearest-neighbor interpolation

Each missing electrode was estimated by the equal-weight mean of its three nearest observed electrodes, using standard 10–20 coordinates. Zero filling and interpolation used the same CTNet checkpoint, and all methods shared the test masks.

| Setting | CTNet + nearest-neighbor interpolation (%) | TriRouter (%) | Difference (pp) | Subjects improved | Paired p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0% | 66.05 ± 12.81 | 66.37 ± 12.76 | +0.32 | 8/9 | 0.0508 | 0.1016 |
| 25% | 64.42 ± 12.97 | 61.43 ± 12.45 | -2.98 | 0/9 | 0.0039 | 0.0156 |
| 50% | 58.95 ± 10.60 | 50.73 ± 10.26 | -8.22 | 0/9 | 0.0039 | 0.0156 |
| 75% | 43.42 ± 5.51 | 44.53 ± 7.95 | +1.12 | 5/9 | 0.6562 | 0.6562 |
| Equal-rate average | 58.21 ± 9.82 | 55.77 ± 10.76 | -2.44 | 2/9 | 0.0156 | — |

Three-neighbor interpolation provides a strong baseline at moderate channel loss: its accuracy is 64.42% and 58.95% at 25% and 50%, compared with 61.43% and 50.73% for TriRouter. At 75%, TriRouter reaches 44.53% versus 43.42% (difference +1.12 points; paired p = 0.6563). The equal-rate means are 58.21% for interpolation and 55.77% for TriRouter. These results identify the conditions in which spatial interpolation is particularly effective.

### Interpolation versus zero filling

| Setting | CTNet + zero filling (%) | CTNet + nearest-neighbor interpolation (%) | Difference (pp) | Subjects improved | Paired p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0% | 66.05 ± 12.81 | 66.05 ± 12.81 | +0.00 | 0/9 | 1.0000 | 1.0000 |
| 25% | 59.39 ± 12.89 | 64.42 ± 12.97 | +5.03 | 9/9 | 0.0039 | 0.0156 |
| 50% | 43.84 ± 7.69 | 58.95 ± 10.60 | +15.11 | 9/9 | 0.0039 | 0.0156 |
| 75% | 33.94 ± 4.85 | 43.42 ± 5.51 | +9.48 | 9/9 | 0.0039 | 0.0156 |
| Equal-rate average | 50.80 ± 8.45 | 58.21 ± 9.82 | +7.40 | 9/9 | 0.0039 | — |

The missing-channel improvements from interpolation are +5.03, +15.11, and +9.48 percentage points. The same underlying checkpoint isolates the effect of this input treatment within the recorded evaluation protocol.

Sources: [interpolation runs](data/interpolation_runs.csv), [interpolation comparisons](tables/interpolation_comparison.csv).

## 7. Electrode location and interpretation

The routing weights depend on the missing fraction and subject/seed calibration, while retained electrode locations affect branch inputs and predictions. Thus, two masks with the same missing fraction receive the same gate weights but can produce different predictions. The regional experiment examines this spatial sensitivity. Explicit conditioning of the gate on electrode identity is a direction for future work.
