"""Dissertation numbers from rescore.py output: accuracy, recall range and range width per model on ISL's 8,707,
Wilson intervals, McNemar against ISL, and every model without the six test-split training originals (8,701).

python -I analyse.py <repo_root> <run_dir>
"""
import csv
import json
import math
import os
import sys

import numpy as np
from scipy.stats import binomtest

EXCLUDED = "mnist_all/4/mnist_test_4_00059.png"
LEAKED = {"mnist_test_1_00746.png", "mnist_test_2_00529.png", "mnist_test_3_00312.png",
          "mnist_test_5_00328.png", "mnist_test_5_00738.png", "mnist_test_8_00466.png"}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return 100 * (centre - half), 100 * (centre + half)


def isl_correct(repo: str, names: list[str]) -> np.ndarray:
    wrong = set()
    with open(os.path.join(repo, "experiments", "run_20260630_235356", "incorrect_results.csv"), newline="") as f:
        for row in csv.DictReader(f):
            wrong.add(os.path.basename(row["image_path"]))
    return np.array([n not in wrong for n in names])


def main() -> None:
    repo, run = sys.argv[1], sys.argv[2]
    npz = np.load(os.path.join(run, "predictions.npz"))
    summary = json.load(open(os.path.join(run, "rescore_8707.json")))
    paths = [str(p) for p in npz["paths"]]
    keep = np.array([p != EXCLUDED for p in paths])
    names = [os.path.basename(p) for p, k in zip(paths, keep) if k]
    y = npz["y_true"][keep]
    isl = isl_correct(repo, names)
    clean = np.array([n not in LEAKED for n in names])
    n = len(y)
    print(f"ISL 8707: {100 * isl.mean():.2f} CI {wilson(int(isl.sum()), n)}; 8701: {100 * isl[clean].mean():.2f}")
    for key in summary["models"]:
        preds = npz[key][:, keep]
        r = summary["models"][key]["isl_8707"]
        acc_clean = [100 * (p[clean] == y[clean]).mean() for p in preds]
        line = (f"{key:26s} acc {r['accuracy']:.2f} sd {r['accuracy_sd']} recall {r['recall_min']:.2f}-{r['recall_max']:.2f} "
                f"dR {r['recall_max'] - r['recall_min']:.2f} | 8701 {np.mean(acc_clean):.2f} | epochs {summary['epochs'].get(key)}")
        if preds.shape[0] == 1:
            ok = preds[0] == y
            b, c = int((isl & ~ok).sum()), int((~isl & ok).sum())
            p = binomtest(b, b + c, 0.5).pvalue
            chi2 = (abs(b - c) - 1) ** 2 / (b + c)
            line += f" | CI {tuple(round(v, 2) for v in wilson(int(ok.sum()), n))} | McNemar ISL-only {b} model-only {c} chi2 {chi2:.1f} p {p:.1e}"
        print(line)
        print("   per-class recall", [round(v, 2) for v in r["per_class_recall"]])


main()
