"""Fit and validate retrieval models; write metrics and plots to results/.

Demo (synthetic data):
    python scripts/run_pipeline.py --input data/synthetic/SYNTHETIC_matchups_DEMO_ONLY.csv --demo

Real data (refuses synthetic files):
    python scripts/run_pipeline.py --input data/field/padma_s2_matchups.csv
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from s2turb import load_matchups, evaluate_models, SYNTHETIC_WARNING


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--targets", nargs="+", default=["turb_ntu", "tss_mgl"])
    ap.add_argument("--outdir", default="results")
    ap.add_argument("--demo", action="store_true",
                    help="Allow synthetic input; outputs are labeled DEMO.")
    a = ap.parse_args()

    out = Path(a.outdir)
    out.mkdir(exist_ok=True)
    tag = "DEMO_SYNTHETIC_" if a.demo else ""
    all_m = []
    for t in a.targets:
        df = load_matchups(a.input, t, require_real=not a.demo)
        m, preds = evaluate_models(df, t)
        all_m.append(m)
        fig, axes = plt.subplots(1, len(preds), figsize=(10, 4.5))
        for ax, (name, (obs, pred)) in zip(np.atleast_1d(axes), preds.items()):
            ax.scatter(obs, pred, alpha=0.7)
            lim = [min(obs.min(), pred.min()), max(obs.max(), pred.max())]
            ax.plot(lim, lim, "k--", lw=1)
            ax.set_xlabel(f"Measured {t}")
            ax.set_ylabel(f"Predicted {t}")
            ax.set_title(name, fontsize=10)
        if a.demo:
            fig.suptitle(SYNTHETIC_WARNING, color="red", fontsize=8)
        plt.tight_layout()
        plt.savefig(out / f"{tag}validation_{t}.png", dpi=200)
        plt.close()
    metrics = pd.concat(all_m, ignore_index=True)
    metrics.to_csv(out / f"{tag}metrics.csv", index=False)
    print(metrics.to_string(index=False))
    if a.demo:
        print("\n" + SYNTHETIC_WARNING)


if __name__ == "__main__":
    main()
