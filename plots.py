import os

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap


# ---------------------------------------------------------------------------
# Settings used by all figures
# matplotlib = figure, titles, labels, saving | seaborn = the actual plots
# ---------------------------------------------------------------------------

FIGURE_DIR = os.path.join("outputs", "figures")

# Same color for each label in every figure (colorblind friendly)
DISPOSITION_COLORS = {
    "CONFIRMED": "#257de0",
    "FALSE POSITIVE": "#f47230",
    "CANDIDATE": "#00b894",
}
DISPOSITION_ORDER = ["CONFIRMED", "CANDIDATE", "FALSE POSITIVE"]

# Axis names with units
AXIS_LABELS = {
    "koi_prad": "Planet radius (Earth radii)",
    "koi_depth": "Transit depth (ppm)",
    "koi_model_snr": "Signal-to-noise ratio (no unit)",
    "koi_period": "Orbital period (days)",
    "koi_duration": "Transit duration (hours)",
    "koi_impact": "Impact parameter (fraction of star radius)",
}

# Colors for the heatmap: blue = negative, gray = 0, red = positive
CORR_CMAP = LinearSegmentedColormap.from_list("corr", ["#257de0", "#f2f2f2", "#ec4647"])

TEXT_COLOR = "#191919"
GRID_COLOR = "#e5e5e5"


# Same style for every figure
def _set_style():
    sns.set_theme(style="whitegrid", rc={
        "axes.edgecolor": "#bfbfbf",
        "grid.color": GRID_COLOR,
        "text.color": TEXT_COLOR,
        "axes.labelcolor": TEXT_COLOR,
        "axes.titleweight": "bold",
        "font.size": 10,
    })


# Save the figure as a PNG in outdir
def _save(fig, outdir, filename):
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    print(f"Saved figure: {path}")
    return path


# Stop if the data is empty or a column is missing
def _check_columns(df, cols):
    if df is None or len(df) == 0:
        raise ValueError("Cannot plot: the DataFrame is empty.")
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"Cannot plot: missing columns {missing}")


# ---------------------------------------------------------------------------
# Figure 1: distribution
# ---------------------------------------------------------------------------


# Histogram of planet radius (log scale)
# Dashed lines = size class limits from cleaning.py
def plot_distribution(df, outdir=FIGURE_DIR, col="koi_prad"):
    _check_columns(df, [col])
    values = df[col][df[col] > 0]          # log needs values > 0
    _set_style()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.histplot(x=values, bins=60, log_scale=True, color="#257de0",
                 edgecolor="white", linewidth=0.5, ax=ax)

    top = ax.get_ylim()[1]
    for edge, name in [(1.25, "Earth-size"), (2.0, "Super-Earth"), (6.0, "Neptune-size")]:
        ax.axvline(edge, color="#666666", linestyle="--", linewidth=1)
        ax.text(edge * 0.97, top * 0.98, f"{name} limit ({edge:g})", rotation=90,
                fontsize=8, color="#444444", ha="right", va="top",
                bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none", "pad": 1})

    median = np.median(values)
    ax.axvline(median, color=TEXT_COLOR, linewidth=1.5)
    ax.text(median * 1.08, top * 0.55, f"median = {median:.2f}", fontsize=8, va="top",
            bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none", "pad": 1})

    ax.set_title(f"Figure 1. Distribution of planet radius for all {len(values):,} KOIs")
    ax.set_xlabel(AXIS_LABELS.get(col, col) + " - log scale")
    ax.set_ylabel("Number of KOIs")
    _save(fig, outdir, "fig1_distribution_radius.png")
    return fig


# ---------------------------------------------------------------------------
# Figure 2: comparing groups (supporting Q1)
# ---------------------------------------------------------------------------


# 4 boxplots (one per feature) comparing the labels
# Log y-axis because the values are very spread out
def plot_group_comparison(df, outdir=FIGURE_DIR,
                          features=("koi_model_snr", "koi_depth", "koi_period", "koi_prad")):
    _check_columns(df, ["koi_disposition"] + list(features))
    order = [d for d in DISPOSITION_ORDER if d in set(df["koi_disposition"])]
    counts = df["koi_disposition"].value_counts()
    _set_style()

    fig, axes = plt.subplots(2, 2, figsize=(10, 7.5))
    for ax, col in zip(axes.flat, features):
        data = df[df[col] > 0]
        sns.boxplot(data=data, x="koi_disposition", y=col, hue="koi_disposition",
                    order=order, hue_order=order, palette=DISPOSITION_COLORS,
                    log_scale=True, width=0.55, linewidth=1, legend=False,
                    flierprops={"marker": ".", "markersize": 2, "alpha": 0.3}, ax=ax)
        ax.set_title(AXIS_LABELS.get(col, col).split(" (")[0])
        ax.set_xlabel("")
        ax.set_ylabel(AXIS_LABELS.get(col, col) + " - log")
        ax.set_xticks(range(len(order)))
        ax.set_xticklabels([f"{d}\n(n={counts[d]:,})" for d in order], fontsize=8)

    fig.suptitle("Figure 2. Signal features by disposition (box = middle 50%, line = median)",
                 fontweight="bold")
    fig.tight_layout()
    _save(fig, outdir, "fig2_group_comparison.png")
    return fig


# ---------------------------------------------------------------------------
# Figure 3: correlation heatmap (supporting Q2)
# ---------------------------------------------------------------------------


# Heatmap of the correlation matrix from numeric_ops.py
# corr is a (k, k) array, cols are the k feature names
def plot_correlation_heatmap(corr, cols, outdir=FIGURE_DIR, note="features on log10 scale"):
    corr = np.asarray(corr, dtype=float)
    if corr.ndim != 2 or corr.shape[0] != corr.shape[1] or corr.shape[0] != len(cols):
        raise ValueError(f"Cannot plot: corr shape {corr.shape} does not match {len(cols)} names.")
    names = [AXIS_LABELS.get(c, c).split(" (")[0] for c in cols]
    _set_style()

    fig, ax = plt.subplots(figsize=(7, 6))
    sns.heatmap(pd.DataFrame(corr, index=names, columns=names), vmin=-1, vmax=1, center=0,
                cmap=CORR_CMAP, annot=True, fmt=".2f", square=True, linewidths=2,
                linecolor="white", cbar_kws={"label": "Pearson correlation r", "shrink": 0.8}, ax=ax)
    ax.set_title(f"Figure 3. Correlation between signal features\n({note}, n = all cleaned KOIs)")
    ax.tick_params(axis="x", rotation=30)
    plt.setp(ax.get_xticklabels(), ha="right")
    _save(fig, outdir, "fig3_correlation_heatmap.png")
    return fig


# ---------------------------------------------------------------------------
# Figure 4: answers the main question
# ---------------------------------------------------------------------------


# Bar chart of Cohen's d for each feature (CONFIRMED vs FALSE POSITIVE)
# If results has raw and log10 rows, show them side by side
def plot_main_answer(results, outdir=FIGURE_DIR):
    _check_columns(results, ["feature", "scale", "cohens_d"])
    scales = results["scale"].unique().tolist()    # e.g. ['raw', 'log10']
    _set_style()

    # sort features by the biggest effect (using the last scale)
    ref = results[results["scale"] == scales[-1]].copy()
    ref["abs_d"] = ref["cohens_d"].abs()
    order = ref.sort_values("abs_d", ascending=False)["feature"].tolist()
    names = {f: AXIS_LABELS.get(f, f).split(" (")[0] for f in order}

    fig, axes = plt.subplots(1, len(scales), figsize=(5.2 * len(scales), 4.5), sharey=True)
    axes = np.atleast_1d(axes)
    limit = max(1.0, results["cohens_d"].abs().max() * 1.15)

    for ax, scale in zip(axes, scales):
        part = results[results["scale"] == scale].set_index("feature").loc[order].reset_index()
        part["name"] = part["feature"].map(names)
        colors = ["#257de0" if d > 0 else "#f47230" for d in part["cohens_d"]]
        sns.barplot(data=part, x="cohens_d", y="name", hue="name", palette=colors,
                    legend=False, width=0.6, ax=ax)

        for i, d in enumerate(part["cohens_d"]):
            ax.text(d + (0.03 if d >= 0 else -0.03), i, f"{d:+.2f}", va="center",
                    ha="left" if d >= 0 else "right", fontsize=9, color=TEXT_COLOR)
        for x in (-0.8, -0.5, -0.2, 0.2, 0.5, 0.8):
            ax.axvline(x, color="#bfbfbf", linestyle=":", linewidth=1)
        ax.axvline(0, color=TEXT_COLOR, linewidth=1)
        ax.set_xlim(-limit, limit)
        ax.set_xticks(np.arange(-1.0, 1.01, 0.5))
        ax.grid(False, axis="x")
        ax.set_title(f"{scale} values")
        ax.set_xlabel("Cohen's d (standard deviations)")
        ax.set_ylabel("")

    fig.suptitle("Figure 4. Which features differ most between CONFIRMED and FALSE POSITIVE?\n"
                 "Dotted lines: |d| = 0.2 small, 0.5 medium, 0.8 large", fontweight="bold")
    fig.tight_layout()
    fig.text(0.5, -0.03, "Orange bar: lower in CONFIRMED than in FALSE POSITIVE  |  "
             "Blue bar: higher in CONFIRMED", ha="center", fontsize=9, color="#444444")
    _save(fig, outdir, "fig4_main_answer_effect_sizes.png")
    return fig
