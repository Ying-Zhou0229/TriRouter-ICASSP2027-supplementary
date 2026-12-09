#!/usr/bin/env python3
"""Recompute reported statistics from archived run-level results; no model training.

Python 3.9+ standard library only. Run from any working directory:
    python scripts/reproduce_tables.py
    python scripts/reproduce_tables.py --output-dir /path/to/new/tables

Accuracy inputs are proportions. Seeds are averaged within subject before
between-subject means, sample SDs, and paired tests. Exact two-sided sign-flip
tests enumerate every subject-level sign assignment. A 1e-7 absolute tolerance
in the original metric units is used when comparing test statistics and counting
subject-level ties; accuracy tests therefore use proportion units, not percent.
Holm correction is separate for each comparison's individual missingness rates.
Aggregate-rate comparisons are exploratory and unadjusted.
"""

import argparse
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parents[1]
TOL = 1e-7
SEEDS = {7, 13, 42}


def mean(values):
    return statistics.mean(values)


def read_data(name):
    with (ROOT / "data" / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def verify_inputs():
    manifest = json.loads((ROOT / "PROVENANCE.json").read_text(encoding="utf-8"))
    for item in manifest["normalized_data"] + manifest.get("metadata_files", []):
        path = ROOT / item["file"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("Input digest differs from provenance: " + item["file"])


def subject_means(rows, columns):
    """Return rate -> subject -> metric, giving all three seeds equal weight."""
    groups = {}
    for row in rows:
        key = (float(row["missing_rate"]), int(row["subject"]))
        seed = int(row["seed"])
        group = groups.setdefault(key, {})
        if seed in group:
            raise ValueError("Duplicate subject/rate/seed: " + str((key, seed)))
        group[seed] = row
    result = {}
    for (rate, subject), group in sorted(groups.items()):
        if set(group) != SEEDS:
            raise ValueError("Expected seeds 7, 13, 42: " + str((rate, subject)))
        result.setdefault(rate, {})[subject] = {
            column: mean(float(row[column]) for row in group.values())
            for column in columns
        }
    subjects = [set(group) for group in result.values()]
    if any(group != subjects[0] for group in subjects):
        raise ValueError("Different subjects at different missingness rates")
    return result


def exact_p(differences):
    observed = abs(mean(differences))
    count = 0
    total = 2 ** len(differences)
    for signs in itertools.product((-1, 1), repeat=len(differences)):
        statistic = abs(math.fsum(s * d for s, d in zip(signs, differences)) / len(differences))
        count += statistic >= observed - TOL
    return count / total


def holm(values):
    adjusted = [0.0] * len(values)
    running = 0.0
    for rank, index in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        running = max(running, (len(values) - rank) * values[index])
        adjusted[index] = min(1.0, running)
    return adjusted


def aggregate_rates(grouped, selected):
    return {
        subject: {
            column: mean(grouped[rate][subject][column] for rate in selected)
            for column in grouped[selected[0]][subject]
        }
        for subject in grouped[selected[0]]
    }


def comparison_tables(out, name, rows, comparisons, channels, include_high=False):
    columns = sorted({column for _, _, _, a, b in comparisons for column in (a, b)})
    grouped = subject_means(rows, columns)
    rates = sorted(grouped)
    summary, subjects = [], []
    for comparison, reference_name, target_name, reference_column, target_column in comparisons:
        items = [(str(rate), rate, grouped[rate]) for rate in rates]
        items.append(("avg_all", None, aggregate_rates(grouped, rates)))
        high = [rate for rate in rates if rate >= 0.5]
        if include_high:
            items.append(("avg_high", None, aggregate_rates(grouped, high)))
        family = []
        for rate_key, rate, values in items:
            reference = [values[s][reference_column] for s in sorted(values)]
            target = [values[s][target_column] for s in sorted(values)]
            differences = [b - a for a, b in zip(reference, target)]
            row = {
                "comparison": comparison,
                "rate_key": rate_key,
                "missing_rate": "" if rate is None else rate,
                "removed_channels": "" if rate is None else round(rate * channels),
                "total_channels": channels,
                "n_subjects": len(values),
                "seeds_per_subject": 3,
                "reference_method": reference_name,
                "target_method": target_name,
                "reference_accuracy_pct": 100 * mean(reference),
                "target_accuracy_pct": 100 * mean(target),
                "reference_subject_sd_pct": 100 * statistics.stdev(reference),
                "target_subject_sd_pct": 100 * statistics.stdev(target),
                "difference_pp": 100 * mean(differences),
                "subjects_improved": sum(d > TOL for d in differences),
                "subjects_tied": sum(abs(d) <= TOL for d in differences),
                "exact_p": exact_p(differences),
                "holm_p": "",
                "p_scope": "Holm across individual rates" if rate is not None else "unadjusted exploratory aggregate",
            }
            summary.append(row)
            if rate is not None:
                family.append(row)
            for subject, a, b in zip(sorted(values), reference, target):
                subjects.append({
                    "comparison": comparison, "rate_key": rate_key,
                    "missing_rate": "" if rate is None else rate,
                    "subject": subject, "reference_method": reference_name,
                    "target_method": target_name, "reference_accuracy_pct": 100 * a,
                    "target_accuracy_pct": 100 * b, "difference_pp": 100 * (b - a),
                })
        for row, adjusted in zip(family, holm([row["exact_p"] for row in family])):
            row["holm_p"] = adjusted
    write_csv(out / (name + "_comparison.csv"), summary)
    write_csv(out / (name + "_subject_means.csv"), subjects)


def paired_variants(rows, metrics):
    paired = {}
    for row in rows:
        key = (row["subject"], row["seed"], row["missing_rate"])
        target = paired.setdefault(key, {
            "subject": row["subject"], "seed": row["seed"], "missing_rate": row["missing_rate"]
        })
        suffix = {"without_loss": "without", "with_loss": "with"}[row["variant"]]
        for metric in metrics:
            column = metric + "_" + suffix
            if column in target:
                raise ValueError("Duplicate variant row: " + str(key))
            target[column] = row[metric]
    expected = {metric + "_" + suffix for metric in metrics for suffix in ("with", "without")}
    if any(not expected.issubset(row) for row in paired.values()):
        raise ValueError("Missing loss variant in a paired run")
    return list(paired.values())


def routing_profiles(out, rows):
    columns = [c for c in rows[0] if c.startswith(("gate_weight_", "prior_weight_", "fixed_weight_", "branch_accuracy_"))]
    grouped = subject_means(rows, columns)
    output = []
    for rate, subjects in grouped.items():
        for branch in ("clean", "mild", "severe"):
            row = {"missing_rate": rate, "removed_channels": round(22 * rate), "total_channels": 22, "branch": branch, "n_subjects": len(subjects)}
            for prefix in ("prior_weight", "gate_weight", "fixed_weight", "branch_accuracy"):
                values = [group[prefix + "_" + branch] for group in subjects.values()]
                row[prefix + "_pct"] = 100 * mean(values)
                row[prefix + "_subject_sd_pct"] = 100 * statistics.stdev(values)
            output.append(row)
    write_csv(out / "routing_profiles.csv", output)


def quality_tables(out, rows):
    metrics = ("mae", "mse", "corr")
    paired = paired_variants(rows, metrics)
    grouped = subject_means(paired, [m + "_" + s for m in metrics for s in ("with", "without")])
    output, subjects_out = [], []
    for metric in metrics:
        family = []
        for rate, values in grouped.items():
            before = [values[s][metric + "_without"] for s in sorted(values)]
            after = [values[s][metric + "_with"] for s in sorted(values)]
            differences = [b - a for a, b in zip(before, after)]
            row = {
                "metric": metric, "missing_rate": rate, "n_subjects": len(values),
                "without_loss_mean": mean(before), "with_loss_mean": mean(after),
                "without_loss_subject_sd": statistics.stdev(before),
                "with_loss_subject_sd": statistics.stdev(after),
                "with_minus_without": mean(differences),
                "subjects_improved": sum(d > TOL if metric == "corr" else d < -TOL for d in differences),
                "exact_p": exact_p(differences), "holm_p": "",
                "p_scope": "Holm across three rates separately for each metric",
            }
            output.append(row)
            family.append(row)
            for subject, a, b in zip(sorted(values), before, after):
                subjects_out.append({"metric": metric, "missing_rate": rate, "subject": subject,
                                     "without_loss": a, "with_loss": b, "with_minus_without": b - a})
        for row, adjusted in zip(family, holm([row["exact_p"] for row in family])):
            row["holm_p"] = adjusted
    write_csv(out / "bandpower_quality.csv", output)
    write_csv(out / "bandpower_quality_subject_means.csv", subjects_out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "tables")
    args = parser.parse_args()
    verify_inputs()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    routing = read_data("routing_runs.csv")
    comparison_tables(args.output_dir, "routing", routing,
                      [("adaptive_vs_fixed", "Fixed fusion", "Adaptive routing", "fixed_accuracy", "accuracy")], 22)
    routing_profiles(args.output_dir, routing)
    bandpower = paired_variants(read_data("bandpower_classification_runs.csv"), ["accuracy"])
    comparison_tables(args.output_dir, "bandpower_classification", bandpower,
                      [("with_vs_without_loss", "Without bandpower loss", "With bandpower loss", "accuracy_without", "accuracy_with")], 22, include_high=True)
    quality_tables(args.output_dir, read_data("bandpower_quality_runs.csv"))
    for name, channels in (("regional", 22), ("bnci004", 3), ("physionet", 64)):
        comparison_tables(args.output_dir, name, read_data(name + "_runs.csv"),
                          [("trirouter_vs_dsf", "DSF-CTNet", "TriRouter", "dsf_accuracy", "accuracy")], channels)
    comparison_tables(args.output_dir, "interpolation", read_data("interpolation_runs.csv"), [
        ("trirouter_vs_interpolation", "CTNet + nearest-neighbor interpolation", "TriRouter", "ctnet_interpolated_accuracy", "accuracy"),
        ("interpolation_vs_zero", "CTNet + zero filling", "CTNet + nearest-neighbor interpolation", "ctnet_zero_accuracy", "ctnet_interpolated_accuracy"),
    ], 22)
    print("Recomputed 15 CSV tables from seven archived run-level datasets.")
    print("No training, checkpoint inference, or raw EEG processing was performed.")


if __name__ == "__main__":
    main()
