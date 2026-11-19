# Static Visualization Story: Design Rationale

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
