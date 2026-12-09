# TriRouter: Supplementary Evaluation Results

Supplementary material for **TriRouter: Sparse-to-Dense Electrode-Space Routing for Robust EEG Motor Imagery Decoding**.

We examine how missingness-dependent routing and spectral supervision contribute to decoding, and compare TriRouter with fixed fusion, DSF-CTNet, and spatial interpolation across random, regional, and low-channel conditions. An additional evaluation uses 64-channel PhysioNet EEGMMIDB data.

## Key results

| Experiment | Key result |
| --- | --- |
| Missingness-dependent routing | Adaptive routing improves over validation-tuned fixed fusion by 3.47 percentage points at 25% nominal missingness, with gains in eight of nine subjects (Holm-adjusted p = 0.031). Across the four rates, differences are +2.13, +3.47, −0.57, and +1.22 points; the equal-rate mean gain is +1.57 (p = 0.082). |
| Low-channel decoding | With one of three electrodes remaining, TriRouter achieves 62.20% versus 52.80% for DSF-CTNet, improving all nine subject means (Holm-adjusted p = 0.012). DSF-CTNet performs better with complete inputs. |
| Regional channel loss | TriRouter has higher mean accuracy at 50% and 75% missingness, with gains of 1.98 and 5.83 points. DSF-CTNet leads by 4.03 points at 25%; the 75% mean difference has Holm-adjusted p = 0.117. |
| Additional multichannel evaluation | On PhysioNet subjects S001–S012, mean accuracy across four rates is 42.78% for TriRouter and 41.92% for DSF-CTNet (paired p = 0.502). The evaluation uses dataset-specific training and held-out test runs. |
| Bandpower supervision | At 50% missingness, the auxiliary loss reduces reconstruction MAE from 1.165 to 0.358 and raises Pearson's r from 0.083 to 0.920. Standalone decoding changes by −0.21 and −0.12 percentage points at 50% and 75%. |
| Spatial interpolation | Three-neighbor interpolation exceeds TriRouter at 25% and 50% missingness. At 75%, TriRouter achieves 44.53% versus 43.42%, a 1.12-point mean difference (paired p = 0.656). |

## Results and methods

- [Complete results and interpretation](RESULTS.md)
- [Evaluation protocols and statistical definitions](PROTOCOL.md)
- [Subject/seed evaluation records](data/)
- [Summary tables and subject means](tables/)
- [Source provenance and checksums](PROVENANCE.json)
- [Evaluation configurations](metadata/evaluation_configs.json)
- [PhysioNet file and split manifest](metadata/physionet_mi_manifest.json)

![Predefined and calibrated routing weights, and individual branch accuracy](figures/routing_profiles.png)

![Paired accuracy differences across supplementary experiments](figures/accuracy_differences.png)

The figures summarize the supplementary evaluations. Error bars in the accuracy-difference plot are sample standard deviations across subject-level paired differences after averaging seeds; they are not confidence intervals.

## Reproduce the tables and figures

From the repository root, run:

```bash
python scripts/reproduce_tables.py
```

The aggregation script uses the Python standard library and writes the summary CSV files to `tables/`. To regenerate the figures in a Python environment with Matplotlib, run:

```bash
python scripts/plot_results.py
```

## Data release

The release contains 900 condition-level evaluation records from 252 per-run CSV files, retaining seeds 7, 13, and 42 for each subject and condition. Source filenames and SHA256 checksums are recorded in `PROVENANCE.json`. The scripts regenerate summary statistics and figures from these records. Model-training code, model checkpoints, and raw EEG are outside the scope of this results release.

Accuracy is reported as a percentage and differences as percentage points. Statistical analyses use subjects as the independent units after averaging training seeds. Each table reports all missingness levels evaluated in its experiment.
