"""Draw the held-out review frontier with the archived policy results."""

import json
import matplotlib.pyplot as plt
from forecast_vintages.design import ROOT

rows = json.loads((ROOT / "showcase/publication.json").read_text())
fig, ax = plt.subplots(figsize=(8.6, 4.5), layout="constrained")
fig.patch.set_facecolor("#fbfaf4")
ax.set_facecolor("#fbfaf4")
for method, label, color, marker in [
    ("state", "State history", "#315246", "o"),
    ("pooled", "National history", "#a63621", "D"),
]:
    selected = sorted(
        (r for r in rows if r["horizon"] == "all" and r["method"] == method),
        key=lambda r: r["percentile"],
    )
    x = [100 * r["flagged"] / r["cases"] for r in selected]
    y = [100 * r["captured"] / r["reversals"] for r in selected]
    ax.plot(x, y, marker=marker, color=color, label=label, lw=2)
    for i, r in enumerate(selected):
        ax.annotate(
            f"P{r['percentile']}",
            (x[i], y[i]),
            xytext=(6, 3 if method == "state" else -9),
            textcoords="offset points",
            fontsize=9,
            color=color,
        )
ax.plot(
    [0, 100],
    [0, 100],
    color="#b0b6a9",
    linestyle="--",
    lw=1,
    label="Random-review expectation",
)
ax.set(
    xlim=(0, 100),
    ylim=(0, 100),
    xlabel="Share sent for review (%)",
    ylabel="Share of later reversals captured (%)",
)
ax.set_title(
    "What does a larger review queue catch?",
    loc="left",
    fontsize=18,
    fontfamily="DejaVu Serif",
    pad=12,
)
ax.grid(alpha=0.13)
ax.spines[["right", "top"]].set_visible(False)
ax.legend(loc="lower right", frameon=False)
fig.savefig(ROOT / "comparisons/publication.png", dpi=155)
