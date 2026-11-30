"""
Emometria, Study 2 print-ready black-and-white figures from the analysis CSVs.

Reads conditions.csv and primary.csv from a tables folder written by
study2_analysis.py and writes, per model, under <tables>/figures/:

  accuracy_by_condition_<model>.pdf/.png   grouped bars, one hatch pattern per condition
  primary_contrasts_<model>.pdf/.png       forest plot of the primary family with 95 percent
                                           and family-adjusted intervals

No colour is used (grey levels and hatching only); colour versions can be drawn later
from the same CSVs.

    python study2_figures.py --tables analysis_study2/S2-2026
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

CODES = ("s2a", "s2b", "s2x", "s2l", "s2xl", "s2m", "s2h")
HATCHES = {"s2a": "", "s2b": "///", "s2x": "...", "s2l": "\\\\\\", "s2xl": "xxx", "s2m": "---", "s2h": "ooo"}
FACES = {"s2a": "white", "s2b": "white", "s2x": "white", "s2l": "white", "s2xl": "0.85", "s2m": "white",
         "s2h": "0.6"}
CONTEXT_ORDER = ("english", "german", "arabic", "amharic", "hindi", "spanish")
PRIMARY = ("s2x - s2b", "s2l - s2b", "s2xl - s2x", "s2x - s2m")
MARKERS = {"s2x - s2b": "o", "s2l - s2b": "s", "s2xl - s2x": "^", "s2x - s2m": "D"}

plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.linewidth": 0.8,
                     "hatch.linewidth": 0.6, "savefig.dpi": 300})


def read_csv(path: Path) -> list:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def safe(name: str) -> str:
    return name.replace("/", "--").replace(":", "-")


def accuracy_figure(rows: list, model: str, out: Path) -> list:
    rows = [r for r in rows if r["model_id"] == model and r["replicate"] == "1"]
    contexts = [c for c in CONTEXT_ORDER if any(r["context"] == c for r in rows)]
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    width = 0.8 / len(CODES)
    for j, code in enumerate(CODES):
        xs, ys = [], []
        for i, c in enumerate(contexts):
            hit = [r for r in rows if r["context"] == c and r["condition"] == code]
            if hit and hit[0]["accuracy"] not in ("", None):
                xs.append(i - 0.4 + width * (j + 0.5))
                ys.append(100 * float(hit[0]["accuracy"]))
        if xs:
            ax.bar(xs, ys, width, color=FACES[code], edgecolor="black", hatch=HATCHES[code], linewidth=0.6,
                   label=code)
    ax.set_xticks(range(len(contexts)))
    ax.set_xticklabels(contexts)
    ax.set_ylabel("accuracy (percent)")
    ax.set_ylim(0, 100)
    ax.legend(ncol=7, fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.15))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    paths = [out / f"accuracy_by_condition_{safe(model)}.{ext}" for ext in ("pdf", "png")]
    for p in paths:
        fig.savefig(p)
    plt.close(fig)
    return paths


def forest_figure(rows: list, model: str, out: Path) -> list:
    rows = [r for r in rows if r["model_id"] == model and r["mode"] == "complete"]
    contexts = [c for c in CONTEXT_ORDER if any(r["context"] == c for r in rows)]
    fig, ax = plt.subplots(figsize=(5.5, 0.5 + 0.9 * len(contexts)))
    y = 0
    ticks, labels = [], []
    labelled = set()  # each contrast enters the legend once, wherever it is first drawn
    for c in contexts:
        drawn = []
        for k, name in enumerate(PRIMARY):
            hit = [r for r in rows if r["context"] == c and r["contrast"] == name]
            if not hit:
                continue
            r = hit[0]
            if r.get("accuracy_diff") in ("", None):
                continue  # empty contrast (no complete pairs): nothing to draw
            yy = y - 0.18 * k
            est = 100 * float(r["accuracy_diff"])
            if r.get("accuracy_ci_family_low") not in ("", None):  # primary family rows only
                ax.plot([100 * float(r["accuracy_ci_family_low"]), 100 * float(r["accuracy_ci_family_high"])],
                        [yy, yy], color="black", linewidth=0.6, linestyle=":")
            ax.plot([100 * float(r["accuracy_ci95_low"]), 100 * float(r["accuracy_ci95_high"])], [yy, yy],
                    color="black", linewidth=1.2)
            ax.plot([est], [yy], marker=MARKERS[name], color="black", markerfacecolor="white", markersize=5,
                    label=None if name in labelled else name)
            labelled.add(name)
            drawn.append(yy)
        ticks.append(sum(drawn) / len(drawn) if drawn else y)
        labels.append(c)
        y -= 1
    ax.axvline(0, color="0.5", linewidth=0.6)
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels)
    ax.set_xlabel("difference in accuracy (percentage points)\nsolid: 95% interval; dotted: family-adjusted "
                  "interval (primary family only)")
    ax.legend(fontsize=7, frameon=False, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    paths = [out / f"primary_contrasts_{safe(model)}.{ext}" for ext in ("pdf", "png")]
    for p in paths:
        fig.savefig(p)
    plt.close(fig)
    return paths


def make_figures(tables: Path) -> list:
    tables = Path(tables)
    out = tables / "figures"
    out.mkdir(parents=True, exist_ok=True)
    conditions = read_csv(tables / "conditions.csv")
    # The four primary contrasts: from primary.csv for confirmatory models, from secondary.csv for the others.
    primary = [r for name in ("primary.csv", "secondary.csv") if (tables / name).stat().st_size > 0
               for r in read_csv(tables / name) if r["contrast"] in PRIMARY]
    written = []
    for model in sorted({r["model_id"] for r in conditions}):
        written += accuracy_figure(conditions, model, out)
        written += forest_figure(primary, model, out)
    return written


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Study 2 black-and-white figures from the analysis CSVs")
    ap.add_argument("--tables", required=True)
    args = ap.parse_args(argv)
    written = make_figures(Path(args.tables))
    print(f"Wrote {len(written)} files under {Path(args.tables) / 'figures'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
