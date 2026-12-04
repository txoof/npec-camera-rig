# Exp 18 group bias: analysis method (written 2026-12-04, before the analysis is run)

To go into docs/metrology-log.md as the method of the new section, unchanged, once the issue and
branch exist. Development check.

## Question
Does the app's grown-from-leaf-cores area (`cell_reading.grown_plant_px` / `grown_area_mm2`) read
any of the six CC treatment groups of experiment 18 systematically larger or smaller than hand
outlines of the same plants on the same photo?

## Data
- Hand outlines: 38 new (`~/Downloads/rois.zip`, gb01 to gb38, returned 2026-12-04; key
  `package/key.csv`, seed 18589). Plus the 4 CC plants already outlined on the 12 Nov before
  photos (#589 `rois_after_2026-12-02.zip`): +C (5,C3), -C (1,C3), Gld12 (3,B2), (4,C3). That is 42
  plants, 7 per group.
- Photos: 12 Nov 2026, capture 32285 (trays 2, 5, 6) and 32300 (trays 1, 3, 4, 7).
- Hand area: the ROI polygon filled at pixel centres (pilot `roi.py`). Checked against the
  returned CSV where one exists (within 0.2%).
- App area: `grown_plant_px` for the same capture_id, tray_id and cell
  (`444-reprocess-app/rig.db`, read only).

## Primary analysis
- Per plant: r = grown_plant_px / hand_px, and y = ln r.
- Per group g: d_g = mean(y in g) − mean(y in the other five groups). Welch t-test. A 99.17%
  confidence range (95% with a Bonferroni correction over 6 groups), reported as exp(d) − 1 in %.
- **Bias detected** for g if its range excludes 0.
- **Bias ruled out above 10%** for g if its range lies inside ln 0.9 to ln 1.1.
- Otherwise **undecided**, which means more plants are needed.
- Overall test across the 6 groups: one-way ANOVA on y, and Kruskal-Wallis as a check.

## What the researcher sees
For each pair of groups: the ratio of their mean areas by the app ÷ the same ratio by hand. A
value above 1 means the app exaggerates the gap between the pair; below 1, it shrinks it. Given
with a bootstrap 95% range (10 000 resamples of plants within groups).

## Secondary (reported, they do not change the verdict)
- y ~ group + ln(hand_px): is any group effect explained by plant size?
- Each group's mean distance from the image centre (the central low reading), and
  `grown_over_other_cells`.
- The same analysis on the fixed green cutoff (`plant_px`), for comparison with the existing plots.
- The 6 Nov pilot plants are not pooled in (a different date).

## Exclusions
A crop is left out only if a notes.csv entry says it cannot be outlined, or no cell_reading row
exists. Every exclusion is listed. Outliers are not removed.
