# Evaluation Protocols and Statistical Definitions

## Evaluation design and data release

We conducted supplementary evaluations of missingness-dependent routing, auxiliary bandpower supervision, regional channel loss, low-channel decoding, an additional multichannel dataset, and nearest-neighbor interpolation.

The release contains 900 condition-level records from 252 per-run CSV files. Each row specifies a subject, training seed, missingness condition, and measured outcomes; paired methods are recorded together where applicable. Source filenames and SHA256 checksums are provided in `PROVENANCE.json`. The evaluation configurations and PhysioNet manifest document model settings and the dataset partition.

## Datasets and conditions

| Evaluation | Dataset | Subjects | Channels | Classes | Conditions |
| --- | --- | ---: | ---: | ---: | --- |
| Routing and fixed fusion | BNCI2014-001 | 9 | 22 | 4 | 0 / 6 / 11 / 16 electrodes removed |
| Auxiliary-loss classification | BNCI2014-001 | 9 | 22 | 4 | 0 / 6 / 11 / 16 removed; λ = 0 or 0.05 |
| Auxiliary-loss reconstruction | BNCI2014-001 | 9 | 22 | 4 | 6 / 11 / 16 removed; λ = 0 or 0.05 |
| Regional DSF comparison | BNCI2014-001 | 9 | 22 | 4 | 6 / 11 / 16 removed under regional masking |
| Low-channel DSF comparison | BNCI2014-004 | 9 | 3 | 2 | 0 / 1 / 2 electrodes removed |
| Additional multichannel comparison | PhysioNet EEGMMIDB S001–S012 | 12 | 64 | 4 | 0 / 16 / 32 / 48 electrodes removed |
| Interpolation comparison | BNCI2014-001 | 9 | 22 | 4 | 0 / 6 / 11 / 16 removed |

Every subject and condition includes seeds 7, 13, and 42. For BNCI2014-001, nominal 0%, 25%, 50%, and 75% missingness remove 0, 6, 11, and 16 of 22 electrodes. The actual fractions for the 25% and 75% settings are therefore approximately 27.27% and 72.73%. The gate uses the mask-derived missing fraction. BNCI2014-004 uses exact counts of 0, 1, or 2 removed electrodes from its three-channel montage.

BNCI experiments use subject-specific training and test partitions, internal validation for model selection and routing calibration, and four-second input windows. The released tables contain subject-level outcomes; trial-level split indices are not included.

The additional PhysioNet EEGMMIDB evaluation uses S001–S012, 64 electrodes, and four imagery classes: left fist, right fist, both fists, and both feet. Each input comprises four seconds after the cue at 160 Hz. Per subject, R04/R06/R08/R10 form the 60-trial training/validation pool and R12/R14 provide 30 held-out test trials, for totals of 720 and 360. The manifest includes 72 EDF filenames and hashes. It specifies the training/validation pool and test runs without enumerating the internal validation subset. Both methods are trained within this dataset and evaluated at 0, 16, 32, and 48 missing electrodes.

## Comparison-specific details

### Adaptive routing versus fixed fusion

Both conditions use the same trained discriminative, mask-robust, and compensation branches and shared test masks. For each subject and seed, fixed fusion minimizes classification cross-entropy over validation logits pooled across four missingness rates, producing one weight vector reused at all test rates. Adaptive routing uses a validation-calibrated weight template conditioned on the missing fraction.

The released configurations include fixed weights, calibrated knots, and checkpoint identifiers. The evaluated gate mode is `validation_template`, with zero affine slopes and biases. Per-run records provide predefined prior weights, calibrated weights, fixed weights, and each standalone branch's test accuracy.

### Auxiliary bandpower loss

We retain the compensation network and reconstruction head and compare λ = 0 with λ = 0.05. Nine subjects, three seeds, and two variants give 54 training runs of 500 epochs each. Checkpoints are selected by validation accuracy averaged across the four missingness rates, and both variants use paired test masks. This ablation measures standalone compensation-branch decoding. These classifiers are retrained separately from the compensation checkpoints used in the routing comparison.

Reconstruction MAE, MSE, and Pearson correlation are measured at 25%, 50%, and 75% nominal missingness. For each subject, seed, and rate, Pearson correlation pools predicted and target log-bandpower values across test trials, missing electrodes, and frequency bands. Reconstruction quality and classification accuracy are reported separately.

### Regional and low-channel DSF comparisons

The regional experiment evaluates existing TriRouter and DSF-CTNet weights using shared sensorimotor-region masks. TriRouter's routing template is calibrated on validation data under the corresponding regional conditions at nominal 25%, 50%, and 75% missingness.

The low-channel comparison trains DSF-CTNet on the BNCI2014-004 training split and evaluates it with existing dataset-specific TriRouter branches under shared random test masks. The calibration and test conditions remove 0, 1, or 2 of the three electrodes.

### Nearest-neighbor interpolation

Each missing electrode is estimated by the equal-weight mean of its three nearest observed electrodes, using the `standard_1020` coordinate convention and k = 3. Interpolation is applied to standardized signals. Zero filling and interpolation use the same CTNet checkpoint, and all methods share the test masks.

## Aggregation and inference

1. For each method, subject, and missingness level, average the three seed accuracies.
2. Average those subject means with equal weight. Report the sample standard deviation across subjects (denominator n − 1).
3. Calculate paired subject differences before rounding. Accuracy is multiplied by 100 for display; differences are in percentage points.
4. For a rate-average comparison, first average rates equally within each subject and method, then form paired subject differences. The high-missingness average uses only 50% and 75%.
5. For an exact two-sided sign-flip test, enumerate all 2^n sign assignments to the subject differences and count absolute mean differences at least as large as the observed one. This is an exploratory paired analysis that relies on the sign-exchangeability assumption under the null; it does not add subjects by treating seeds as independent.
6. A tolerance of 1e-7 in accuracy units is used when counting boundary ties in the mean-difference statistic. This is 1e-5 percentage points and avoids float32 storage artifacts breaking theoretical ties. It does not round the reported means.
7. Apply Holm adjustment across the individual missingness levels in each named comparison. Routing and classification comparisons have four levels, regional and BNCI2014-004 comparisons have three. Interpolation-versus-zero and TriRouter-versus-interpolation are separate families. Reconstruction metrics are corrected separately across their three missingness levels. Average rows remain unadjusted exploratory summaries. No correction across the entire collection of experiments is claimed.

## Regeneration and release scope

Run `python scripts/reproduce_tables.py` to regenerate summary tables from the released run-level measurements. The script uses the Python standard library. Run `python scripts/plot_results.py` to regenerate the figures using Matplotlib.

These scripts reproduce result aggregation and visualization. Model training, inference, and per-trial metric computation require the corresponding model implementation and data; raw EEG, model checkpoints, and per-trial prediction tensors are outside the scope of this results release.
