"""Figure 4: exploratory directed-edge sensitivity.

For each headline drug-module pair, the degree-matched proximity z computed on
all of the drug's targets, and on the subset of its targets for which DGIdb
records an interaction type and therefore a direction of effect.

Usage: python -I src/make_figure4.py
"""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "figures" / "fig4_direction_sensitivity.png"

LABEL = {"dexrazoxane|M1": "dexrazoxane - M1\n(anthracycline)",
         "dexrazoxane|M2": "dexrazoxane - M2",
         "dexrazoxane|M3": "dexrazoxane - M3",
         "dexrazoxane|M4": "dexrazoxane - M4",
         "levothyroxine|M2": "levothyroxine - M2\n(anti-HER2)",
         "levothyroxine|M3": "levothyroxine - M3\n(VEGF)"}
ORDER = ["dexrazoxane|M1", "levothyroxine|M2", "levothyroxine|M3",
         "dexrazoxane|M2", "dexrazoxane|M3", "dexrazoxane|M4"]
CUTOFF = -1.602  # pre-specified top-quartile cutoff at STRING 700


def main():
    sa = json.loads((ROOT / "audit" / "sensitivity_audit.json")
                    .read_text(encoding="utf-8"))["A_directed_edge_restriction"]
    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    ax.axhline(0, color="0.75", lw=0.8, zorder=0)
    ax.axhline(CUTOFF, color="#b03030", lw=1.0, ls="--", zorder=0,
               label=f"pre-specified top-quartile cutoff (z = {CUTOFF})")

    for i, key in enumerate(ORDER):
        r = sa[key]
        y0, y1 = r["z_all_targets_analysis"], r["z_directional_only"]
        control = key.startswith("levothyroxine")
        colour = "#b03030" if control else "#1f4e79"
        ax.plot([i - 0.17, i + 0.17], [y0, y1], color=colour, lw=1.6,
                zorder=2, alpha=0.9)
        ax.scatter([i - 0.17], [y0], s=46, color=colour, zorder=3)
        ax.scatter([i + 0.17], [y1], s=46, color="white", edgecolor=colour,
                   linewidth=1.6, zorder=3)
        ax.annotate(f"{r['n_targets_directional']}/{r['n_targets_all']}",
                    (i + 0.17, y1), textcoords="offset points",
                    xytext=(9, -3), fontsize=7.5, color=colour)

    ax.set_xticks(range(len(ORDER)))
    ax.set_xticklabels([LABEL[k] for k in ORDER], fontsize=7.5)
    ax.set_ylabel("degree-matched proximity z", fontsize=9)
    ax.set_title("Proximity on all targets (filled) versus targets with a "
                 "recorded direction (open)", fontsize=9.5)
    ax.tick_params(labelsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    h = [plt.Line2D([], [], color="#1f4e79", marker="o", lw=1.6,
                    label="dexrazoxane (pre-specified positive control)"),
         plt.Line2D([], [], color="#b03030", marker="o", lw=1.6,
                    label="levothyroxine (negative control that failed Gate 4)"),
         plt.Line2D([], [], color="#b03030", lw=1.0, ls="--",
                    label=f"top-quartile cutoff, STRING 700 (z = {CUTOFF})")]
    ax.set_xlim(-0.55, len(ORDER) - 0.25)
    ax.set_ylim(-3.95, 1.55)
    ax.legend(handles=h, fontsize=7.5, frameon=False, loc="upper left")
    fig.text(0.01, 0.015, "Fractions give the number of targets with a "
                          "recorded DGIdb interaction type out of the total. "
                          "Exploratory; STRING 700, 1000 permutations.",
             fontsize=7, color="0.35")
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    fig.savefig(OUT, dpi=600)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
