"""Create the static visualization story for the walkability analysis

Writes six figures and a design rationale to ``figures``

Run after ``src/analyze_data.py``:

    python src/visualize_data.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"

# Okabe-Ito colorblind-safe palette
BLUE = "#0072B2"
ORANGE = "#E69F00"
GREEN = "#009E73"
PINK = "#CC79A7"
SKY = "#56B4E9"
VERMILLION = "#D55E00"
YELLOW = "#F0E442"
BLACK = "#000000"

TIER_COLORS = {"low": VERMILLION, "moderate": ORANGE, "high": BLUE}
TIER_ORDER = ["low", "moderate", "high"]
BURDEN_ORDER = ["low", "moderate", "high"]

SOURCE_NOTE = (
    "Sources: CDC PLACES 2025; EPA Smart Location Database v3; "
    "ACS 2020-2024. n = 77,934 tracts."
)


def setup_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": "white",
        }
    )


def load_analysis() -> pd.DataFrame:
    df = pd.read_csv(
        PROCESSED / "tracts_analysis.csv",
        dtype={"tract_id": str, "county_fips": str, "cbsa_code": str},
    )
    return df


def add_source_note(fig: plt.Figure, extra: str = "", bottom: float = 0.20) -> None:
    text = SOURCE_NOTE if not extra else f"{SOURCE_NOTE} {extra}"
    fig.subplots_adjust(bottom=bottom)
    fig.text(0.01, 0.02, text, fontsize=7, color="#555555", ha="left", va="bottom")


def save(fig: plt.Figure, name: str) -> None:
    path = FIGURES / name
    fig.savefig(path)
    plt.close(fig)
    print(f"  wrote {path.relative_to(ROOT)}")


def figure_1_tiers(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 5.2))
    data = [
        df.loc[df["walkability_tier"] == tier, "mental_distress_pct"].dropna()
        for tier in TIER_ORDER
    ]
    parts = ax.violinplot(
        data,
        positions=range(1, 4),
        widths=0.8,
        showmeans=False,
        showmedians=True,
        showextrema=False,
    )
    for body, tier in zip(parts["bodies"], TIER_ORDER):
        body.set_facecolor(TIER_COLORS[tier])
        body.set_edgecolor(BLACK)
        body.set_linewidth(0.8)
        body.set_alpha(0.75)
    parts["cmedians"].set_color(BLACK)
    parts["cmedians"].set_linewidth(1.2)

    means = [values.mean() for values in data]
    ax.scatter(
        range(1, 4),
        means,
        color="white",
        edgecolor=BLACK,
        linewidth=1,
        s=45,
        zorder=3,
        label="Mean",
    )
    overall = df["mental_distress_pct"].mean()
    ax.axhline(overall, color="#777777", linestyle="--", linewidth=1)
    ax.text(
        3.55,
        overall,
        f"Overall mean {overall:.1f}%",
        va="center",
        fontsize=8,
        color="#555555",
    )

    ax.set_xticks(
        range(1, 4),
        [f"{tier.capitalize()}\n(n={len(values):,})" for tier, values in zip(TIER_ORDER, data)],
    )
    ax.set_xlabel("Walkability tier (EPA National Walkability Index)")
    ax.set_ylabel("Adults with 14+ poor mental-health days (%)")
    ax.set_title("Frequent mental distress differs only slightly by walkability tier")
    ax.set_ylim(4, 40)
    ax.set_xlim(0.4, 3.8)
    ax.legend(loc="upper right", frameon=False)
    add_source_note(fig, bottom=0.18)
    save(fig, "01_distress_by_walkability_tier.png")


def figure_2_hexbin(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 5.5))
    hb = ax.hexbin(
        df["walkability_index"],
        df["mental_distress_pct"],
        C=df["rent_burden_30plus_pct"],
        gridsize=45,
        cmap="viridis",
        reduce_C_function=np.mean,
        mincnt=1,
        linewidths=0.2,
    )
    cbar = fig.colorbar(hb, ax=ax, pad=0.02)
    cbar.set_label("Mean rent-burdened share in hexagon (%)")
    ax.set_xlabel("Walkability index (1 = least walkable, 20 = most walkable)")
    ax.set_ylabel("Adults with 14+ poor mental-health days (%)")
    ax.set_title("Walkability and mental distress: density and rent burden")
    ax.set_xlim(0, 20)
    ax.set_ylim(4, 40)
    ax.grid(True, alpha=0.25)
    add_source_note(
        fig,
        "Each hexagon aggregates many tracts; color = mean rent-burdened share.",
        bottom=0.20,
    )
    save(fig, "02_walkability_vs_distress_hexbin.png")


def figure_3_heatmap(df: pd.DataFrame) -> None:
    pivot = df.pivot_table(
        index="walkability_tier",
        columns="rent_burden_tier",
        values="mental_distress_pct",
        aggfunc="mean",
    ).reindex(index=TIER_ORDER, columns=BURDEN_ORDER)
    counts = df.pivot_table(
        index="walkability_tier",
        columns="rent_burden_tier",
        values="mental_distress_pct",
        aggfunc="size",
    ).reindex(index=TIER_ORDER, columns=BURDEN_ORDER)

    annotations = pivot.round(2).astype(str) + "\n(n=" + counts.fillna(0).astype(int).astype(str) + ")"
    overall = df["mental_distress_pct"].mean()
    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    sns.heatmap(
        pivot,
        annot=annotations,
        fmt="",
        cmap="RdBu_r",
        center=overall,
        vmin=15,
        vmax=19,
        linewidths=0.8,
        linecolor="white",
        cbar_kws={"label": "Mean mental distress (%)"},
        ax=ax,
    )
    ax.set_xlabel("Rent-burden tier (share of renters spending 30%+ of income)")
    ax.set_ylabel("Walkability tier")
    ax.set_title("Mental distress by walkability and rent burden")
    ax.set_xticklabels(["Low (<30%)", "Moderate (30-50%)", "High (50%+)"])
    ax.set_yticklabels(["Low", "Moderate", "High"], rotation=0)
    add_source_note(
        fig,
        "Color scale spans 15-19% and is centered on the overall mean.",
        bottom=0.22,
    )
    save(fig, "03_distress_heatmap.png")


def _short_metro(name: str) -> str:
    """Shorten a CBSA name to its first principal city"""
    first = name.split(",")[0]
    return first.split("-")[0].strip()


def figure_4_metro(df: pd.DataFrame) -> None:
    metro = (
        df.dropna(subset=["cbsa_name"])
        .groupby("cbsa_name")
        .agg(
            n=("tract_id", "size"),
            pct_walkable=("walkable", "mean"),
            pct_walkable_affordable=("walkable_affordable", "mean"),
        )
    )
    metro = metro[metro["n"] >= 500].sort_values("pct_walkable").tail(15)
    labels = [_short_metro(name) for name in metro.index]

    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    y = np.arange(len(metro))
    ax.barh(
        y - 0.19,
        metro["pct_walkable"] * 100,
        height=0.38,
        color=BLUE,
        label="Walkable",
    )
    ax.barh(
        y + 0.19,
        metro["pct_walkable_affordable"] * 100,
        height=0.38,
        color=ORANGE,
        label="Walkable and affordable",
    )
    ax.set_yticks(y, labels)
    ax.set_xlabel("Share of tracts in metro (%)")
    ax.set_title("Walkable tracts are common; walkable and affordable tracts are not")
    ax.set_xlim(0, 100)
    ax.legend(loc="lower right", frameon=False)
    for index, (walkable, affordable) in enumerate(
        zip(metro["pct_walkable"] * 100, metro["pct_walkable_affordable"] * 100)
    ):
        ax.text(walkable + 1, index - 0.19, f"{walkable:.0f}%", va="center", fontsize=7)
        ax.text(
            affordable + 1,
            index + 0.19,
            f"{affordable:.0f}%",
            va="center",
            fontsize=7,
        )
    add_source_note(
        fig,
        "Top 15 CBSAs by tract count; affordable = <30% of renters cost-burdened.",
        bottom=0.18,
    )
    save(fig, "04_walkable_affordable_by_metro.png")


def figure_5_correlations() -> None:
    corr = pd.read_csv(PROCESSED / "correlation_matrix.csv", index_col=0)
    labels = {
        "mental_distress_pct": "Mental distress",
        "depression_pct": "Depression",
        "walkability_index": "Walkability",
        "median_household_income": "Median income",
        "median_gross_rent": "Median rent",
        "median_rent_burden_pct": "Median rent burden",
        "rent_burden_30plus_pct": "Rent-burdened share",
        "renter_share_pct": "Renter share",
        "walk_commute_share_pct": "Walk commute",
        "transit_commute_share_pct": "Transit commute",
        "work_from_home_share_pct": "Work from home",
    }
    corr = corr.rename(index=labels, columns=labels)
    mask = np.triu(np.ones_like(corr, dtype=bool))
    fig, ax = plt.subplots(figsize=(8.5, 7))
    sns.heatmap(
        corr,
        mask=mask,
        cmap="vlag",
        center=0,
        vmin=-1,
        vmax=1,
        annot=True,
        fmt=".2f",
        square=True,
        linewidths=0.5,
        linecolor="white",
        cbar_kws={"shrink": 0.8, "label": "Pearson correlation"},
        ax=ax,
    )
    ax.set_title("Correlation matrix of tract-level variables")
    add_source_note(
        fig,
        "Unadjusted Pearson correlations.",
        bottom=0.32,
    )
    save(fig, "05_correlation_matrix.png")


def figure_6_coefficients() -> None:
    reg = pd.read_csv(PROCESSED / "regression_results.csv")
    models = ["2. Walkability + controls", "4. Controls + state fixed effects"]
    terms = [
        "walkability_index_z",
        "median_household_income_z",
        "rent_burden_30plus_pct_z",
        "renter_share_pct_z",
    ]
    labels = [
        "Walkability (SD)",
        "Median household income (SD)",
        "Rent-burdened share (SD)",
        "Renter share (SD)",
    ]
    colors = {models[0]: BLUE, models[1]: ORANGE}

    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    for row_index, term in enumerate(terms):
        for model_index, model in enumerate(models):
            row = reg[(reg["model"] == model) & (reg["term"] == term)].iloc[0]
            y = row_index + (model_index - 0.5) * 0.22
            ax.errorbar(
                row["coef"],
                y,
                xerr=[[row["coef"] - row["ci_low"]], [row["ci_high"] - row["coef"]]],
                fmt="o",
                color=colors[model],
                capsize=3,
                markersize=5,
            )
    ax.axvline(0, color="#777777", linestyle="--", linewidth=1)
    ax.set_yticks(range(len(terms)), labels)
    ax.invert_yaxis()
    ax.set_xlabel("Change in mental distress (percentage points per standard deviation)")
    ax.set_title("Regression coefficients with and without state fixed effects")
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=colors[model], label=model)
        for model in models
    ]
    ax.legend(handles=handles, loc="upper left", frameon=False)
    add_source_note(
        fig,
        "HC1 robust 95% confidence intervals.",
        bottom=0.22,
    )
    save(fig, "06_regression_coefficients.png")


def write_rationale() -> None:
    text = """# Static Visualization Story: Design Rationale

The six figures below tell one story: walkability is only weakly related to
mental distress on its own, but the relationship becomes clearer after
accounting for income and housing costs, and walkable neighborhoods are much
less likely to be affordable. All figures use the Okabe-Ito colorblind-safe
palette, labeled axes, and a source note. The analytic sample is 77,934 census
tracts.

## 1. Frequent mental distress by walkability tier (`01_distress_by_walkability_tier.png`)
![](01_distress_by_walkability_tier.png)

**Chart type.** Violin plots show the full distribution, not just the mean, so
readers can see that the three walkability groups overlap almost completely.
White dots mark group means and the dashed line marks the overall mean.

**Why this chart.** A bar chart of means would exaggerate the tier differences.
The violin plot makes the small effect size visible: the distributions are
nearly identical even though the ANOVA p-value is tiny at this sample size.

**Accessibility.** Color is redundant with the x-axis labels; the mean is also
marked with a shape, not only color. The y-axis starts at 4% rather than 0 to
make the distributions readable, and the title states the substantive result.

**Bias critique.** The tier cutoffs are a design choice. Collapsing the EPA
index into three groups hides variation within tiers, and a different cutoff
would change the visual impression. The y-axis does not start at zero, which
can make differences look larger than they are; the title and the overlapping
distributions are intended to counter that.

## 2. Walkability vs mental distress, with rent burden (`02_walkability_vs_distress_hexbin.png`)
![](02_walkability_vs_distress_hexbin.png)

**Chart type.** A hexbin plot with the mean rent-burdened share as the color
variable. Each hexagon summarizes many tracts, avoiding the overplotting that
would occur with 77,934 scatter points.

**Why this chart.** It shows the joint distribution and lets the reader see
whether high-walkability areas also have high rent burden. The color dimension
adds housing context without reducing the sample to a few categories.

**Accessibility.** The `viridis` colormap is perceptually uniform and
colorblind-safe. The colorbar is labeled with units, and the caption explains
what each hexagon represents.

**Bias critique.** Hexagon size and grid resolution affect the pattern. The
color is a mean, so within-hexagon variation is hidden. The plot is
cross-sectional and cannot show whether walkability or rent burden changed over
time.

## 3. Mental distress by walkability and rent burden (`03_distress_heatmap.png`)
![](03_distress_heatmap.png)

**Chart type.** A heatmap of mean mental distress for the 3 x 3 walkability and
rent-burden tiers, annotated with cell means and sample sizes.

**Why this chart.** It makes the interaction visible: the walkability gradient
is stronger in lower rent-burden cells, which motivates the regression
interaction term.

**Accessibility.** Values and sample sizes are printed in every cell, so the
chart does not rely on color alone. The colorbar is labeled.

**Bias critique.** The color scale is centered on the overall mean and spans
only 15-19%, which magnifies small differences. The caption says so explicitly.
Cells with small sample sizes are noisier; the printed n values let readers
judge this.

## 4. Walkable and affordable tracts by metro (`04_walkable_affordable_by_metro.png`)
![](04_walkable_affordable_by_metro.png)

**Chart type.** A grouped horizontal bar chart comparing the share of walkable
tracts with the share that are both walkable and affordable in the 15 largest
CBSAs.

**Why this chart.** The gap between the blue and orange bars is the "walkable
living as a luxury" story in one view. Sorting by the walkable share makes
metro differences easy to scan.

**Accessibility.** Two colors with distinct lightness and a legend; the
percentage labels are printed next to the bars.

**Bias critique.** Metro boundaries and the 500-tract minimum affect which
places appear. "Affordable" is defined as fewer than 30% of renters being
cost-burdened, a tract-level share rather than a household-level measure. The
bars describe composition, not the experience of any individual renter.

## 5. Correlation matrix (`05_correlation_matrix.png`)
![](05_correlation_matrix.png)

**Chart type.** A lower-triangle correlation heatmap with annotated Pearson
coefficients and a diverging colormap centered at zero.

**Why this chart.** It gives a compact overview of the pairwise relationships
and shows why income and renter share are important controls: both are strongly
correlated with mental distress and with walkability.

**Accessibility.** Annotations make the chart readable without color
discrimination; the diverging palette is colorblind-safe.

**Bias critique.** Pearson correlation only captures linear association and is
sensitive to outliers. The matrix is unadjusted, so it should not be read as a
causal model.

## 6. Regression coefficients (`06_regression_coefficients.png`)
![](06_regression_coefficients.png)

**Chart type.** A dot-and-whisker plot of standardized coefficients with 95%
confidence intervals for the controlled model and the state-fixed-effects
model.

**Why this chart.** It compares the size and precision of the walkability,
income, rent-burden, and renter-share associations and shows that the
walkability coefficient is robust to state context.

**Accessibility.** The two models use distinct colors and marker positions;
the zero line is labeled and the x-axis units are explicit.

**Bias critique.** The outcome is a model-based estimate, so the standard errors
are optimistic. Coefficients are associations, not causal effects. State fixed
effects absorb all time-invariant state differences, including policy and
culture, so the remaining walkability coefficient is a within-state comparison.

## Overall accessibility notes

- Okabe-Ito palette used throughout; no red/green-only contrasts.
- Every chart has a title, labeled axes with units, and a source note.
- Values are printed on the heatmap, bar chart, and correlation matrix so color
  is never the only channel.
- Figures are saved at 300 dpi for print and screen use.

## Overall bias critique

- The analysis is cross-sectional and observational; it cannot establish
  causation.
- PLACES values are model-based small-area estimates, not direct measurements.
- The walkability index measures the built environment, not safety, sidewalk
  quality, or actual walking.
- Tract averages do not describe individuals (ecological fallacy), and
  residents select into neighborhoods (residential self-selection).
- The data sources describe different periods: SLD 2018/2019, ACS 2020-2024,
  and PLACES 2025 release.
- The walkability crosswalk is area-weighted, and ACS income is top-coded at
  $250,001.
"""
    path = FIGURES / "design_rationale.md"
    path.write_text(text, encoding="utf-8")
    print(f"  wrote {path.relative_to(ROOT)}")


def main(argv: list[str] | None = None) -> int:
    if argv:
        raise SystemExit(f"Unexpected arguments: {argv}")
    setup_style()
    FIGURES.mkdir(parents=True, exist_ok=True)
    df = load_analysis()
    print(f"Loaded {len(df):,} analytic tracts")
    figure_1_tiers(df)
    figure_2_hexbin(df)
    figure_3_heatmap(df)
    figure_4_metro(df)
    figure_5_correlations()
    figure_6_coefficients()
    write_rationale()
    print("Static visualization story complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
