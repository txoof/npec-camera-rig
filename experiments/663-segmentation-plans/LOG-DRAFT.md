# Log draft for #663 (stands in for docs/metrology-log.md until PRs #661 and #662 merge)

## Step 0: exp 5 held-out test plants (development check)

**Label:** development check. Not a validation, not a reference comparison.

**What this section covers.** How the 20 plants that Aaron outlines from scratch were chosen from
experiment 5 (development rig, 2 to 13 December 2026). These outlines become the test set for the
segmentation plans of #663. Nothing from any segmentation method was looked at to choose them.
Later parts of step 0 (harness, baselines, results) are added below this one.

### Why a draw, and what is drawn

Aaron has about 200 minutes for outlining from scratch. At about 10 minutes a plant that is 20
plants. To avoid choosing easy or flattering plants, the plants are drawn by a seeded random
procedure from a table made before the draw.

**One item is everything living that grows from one cell, inside a square window centred on that
cell.** It is not a single leaf: the app's area for a cell (the "cell rule" of log 61) is a
per-cell number, and no method separates touching leaves of one plant. The window has a side of
two cell sides (about 586 px; stored cell sides were 290 to 295 px on the test days), so the window
reaches half a cell beyond the cell on each side. If it crosses the photo edge it is clipped. The
window is centred on the stored centre of the cell and is axis-aligned in the photo.

### Days held out and why

| Use | Days | Reason |
|---|---|---|
| Test | 4 December (capture 27706, soil) and 11 December (capture 29722, blue mat) | One day for each background. Mats were laid between 8 and 9 December, so day and background change together. 6 December was rejected because the grass tray is not read on 5 to 7 December |
| Held out for the gray-green top-up (never trained on) | 5 December (soil, capture 27994) and 12 December (mat, capture 30010) | See the top-up note below |
| Buffer, not used before the test | 3, 10 December | Neighbours of a test day show almost the same plants |
| Training and tuning | 2, 6, 7, 8, 9, 13 December | |

Photos are taken at 10:04 UTC (2 December at 16:04). Tray positions differ between the two test
days: the trays were moved and two tagged trays (25 and 51) are not in the 11 December photo.
Plants are identified across days by (tray, cell), assuming that plugs do not move between trays.
This assumption is not checked.

### Candidates and strata

Candidates are every cell that holds a plant, in every tray with a readable tag (tray tags 8, 9,
11, 12, 25, 51 on 4 December; 8, 9, 11, 12 on 11 December: 190 cells). The tray without a tag (the
four-pot tray) is left out. For each candidate a picture of its window was looked at by an AI agent
(Claude), with no mask, area or machine output open, and labelled:

- **living:** `plant` (living tissue grows from this cell), or `none` (empty, or only another
  cell's leaves lie there). Only `plant` is eligible. Which cell a leaf grows from was judged from
  where stems start, so this is a reading, not a record.
- **crop group**, by appearance and not by species: `gray-green` (dull grey, blue-grey or silvery
  green leaves; for example the seedlings with round leaves and the grey cucumbers), `grass` (long
  narrow blades), `green` (all other living plants with clearly green leaves). Where the group was
  doubtful the share of leaf area decided and the note says `doubt`.
- **background:** `soil` (4 December), `mat` (11 December), or `bare` (blue cell bottom).
- **over_walls:** leaves lie over the tray plastic outside the cell.

Labels and the table are in `data/exp5_candidates.csv`, committed before the draw.

**Limitations.** Nothing records which crop is in which tray, so the groups were assigned by eye
from photographs and may be wrong for individual plants (small seedlings of different crops look
alike). The groups are used to spread the test over appearances, not to report per species.

### Quotas, the draw and the order of outlining

Seed 663 (`numpy.random.default_rng(663)`), one generator for the whole draw. Quotas per test day:
5 gray-green, 3 green, 2 grass (20 in all: 10, 6, 4). Days are drawn 11 December first, then
4 December; within a day gray-green, then grass, then green. Within a group the candidates are
sorted by (tray, cell) and drawn without replacement; then 2 reserves per group per day. A plant
drawn on 11 December is removed from the 4 December candidates. If a group is short on a day, the
shortfall is taken from the other day's remaining gray-green, and then from green on the same
day; short grass goes to green on the same day. Every shortfall is recorded in the key.

The 10 gray-green and the 10 other plants are shuffled separately and then interleaved
(gray-green, other, gray-green, ...). The plants are named plant01 to plant20 in that order, so
the names carry no tray or cell information. Aaron outlines in file order.

### Gray-green top-up (decided before any outline came back)

The first draw gave only 7 gray-green plants (4 on 11 December, 3 on 4 December), because the
same few plants recur on every day and each plant is drawn once per background. PLANS.md asks for
at least 10 gray-green test plants, so the coordinator decided, before any outline returned, to add
3 gray-green plants from days that are never trained on: 5 December (soil) and 12 December (mat).
The 11 candidate cells were labelled by eye first (`data/exp5_candidates_topup.csv`, gray-green
only; other plants on those days are not labelled) and committed before the draw. All gray-green
plants in these trays are already drawn on one day, so a repeat is unavoidable; the rule is that a
plant is not drawn twice on the same background. This left only 5 December candidates; all 3 came
from 5 December, 12 December had none left. Each of those 3 plants is also in the test set on
11 December, on a mat, so the same physical plants appear twice, on soil and on a mat. The total
became 23; the last 3 green plants in the outlining order were moved to the reserves, leaving 20
(10 gray-green, 10 others, 4 grass). Gray-green and others alternate from first to last.

### Stop-when-time-is-up rule (fixed before the draw)

Aaron outlines in file order and stops when his time (about 200 minutes) is used. The test set is
the outlines returned, in order. If fewer than 20 come back it is the first n, reported as n. No
plant is skipped by choice. A plant that holds nothing living is replaced by the first reserve of
its group (named plant21, plant22, ...), and the replacement is recorded. Because of the
interleaving, any first 2k plants hold k gray-green and k others.

### Limitations

- Two test days, one per background, so day and background cannot be told apart.
- Crop groups are by eye (above); no record of crop per tray.
- The same plants recur on other days, including training days.
- The window clips plant beyond half a cell from the cell; plant height is not corrected.
- Outlines are one person's reading of each edge (one pass); they are the reference, not the
  truth. The human floor used later (IoU 0.915, about 4% area) is borrowed from potatoes on soil
  (log 24) and may not hold for these crops.

**Raw data:** `experiments/663-segmentation-plans/data/` (candidates, key, returned outlines).

## Step 0: harness and baseline (development check)

*Written 2026-12-13 before any held-out set was scored by any of the three baselines.* Label:
development check (`GLOSSARY.md`). Code: `experiments/663-segmentation-plans/harness/`, commit `c12db17`
(branch 663-segmentation-plans, on main at `2003078`; `src/npec_rig` is unchanged by the branch). Raw
outputs: `~/temp.nobackup/segmentation-plans/runs/step0/baseline/` (CSV per item, summaries, seconds
per photo, `results.md`); scripts here.

**The question.** How far is each baseline from Aaron's hand outlines, per set and per group, and how
steady is it from one photo to the next. No pass mark: the plans set theirs.

**Three baselines**, each run on the full photo with every stored tray of the photo (tray by tray,
each tray's mask OR-ed into one photo mask), `harness/methods.py`:

1. `grow`: grow from leaf cores, the app as is. `npec_rig.segmentation.grow_trays(rgb,
   [(tray.outline, tray tag corners)], cells=[[cell corners of the tray's plant cells]])`, as
   `tray_readings._segment` calls it. Constants at this commit: `GROWN_CORE_MIN 0.07`, `GROWN_GAP 0.07`,
   `GROWN_FLOOR -0.045`, `GROWN_BLUE_MARGIN 0`, white-paper and tag exclusions as in `segmentation.py`.
2. `margin20`: the same with `segmentation.GROWN_BLUE_MARGIN = 20`, set in a context manager and
   restored in `finally`. Nothing else changes (the margin also changes blue coverage and the soil
   level, as in log 36). A study value, not the app's (#424).
3. `ruleA`: hue band grown from cores (log 35.17, chosen 35.18). Per tray box: hue =
   `hue_all_plants.hue_of` (OpenCV HSV hue, degrees, float32 RGB); band hue in [38, 212] (the rig
   band, `hue_all_plants_bands.csv`) inside the tray outline; 8-connected pieces under 1.0 mm2
   dropped (`discard_small`, copied from `score_own_outlines.py` because that module imports
   `roifile`; px = 1.0 / the tray's mm2 per px); pieces holding a core pixel kept, core =
   (4G - 3B - R) / (R + G + B + 1e-6) > -0.10 (`cores_hue.core_index`, `cores_hue.pieces`).
   Departures from 35.17 / 35.18, stated: (i) there it was cut to the cell opening, here it runs on
   the tray outline so the cell rule treats all three methods alike; (ii) the band was fitted on
   exp 18 and #589 rig photos, never on exp 5; (iii) no tag or white-paper exclusion (35.18 had none).

**Tray geometry** comes from the stored readings, never recomputed: `tray_reading.outline`, the
stored cells (`cell_reading.corners`, tag cell included), mm2 per px = `area_mm2 / plant_px`, and the
tray tag's corners from the app's stored tag search (`capture_analysis`, detector version 2). Checked
on capture 32285: a fresh `detect_tags` gives identical corners for every tray tag; one off-tray tag
(393) differs by 12 px, which no method reads. Rig copies, read only: exp 18 production reprocess
(`444-reprocess-app/rig.db` and stills), development exp 3 (`444-amd-reprocess`), development
exp 4 (`rig_dump.sql` of #406 loaded to a scratch sqlite file). A tray in a photo with no stored cells
(development capture 11568) is grown with no cells, as before #486, and the photo is named in the CSV.

**Scoring rules** (design 3.2). *Cell rule* (references that are one cell's plant: log 61, exp 5):
the method's pixels for a cell are the 8-connected pieces of the mask inside the tray outline that
`segmentation.measure_cells` gives to that cell. `measure_cells` returns counts only, so
`score.CellPieces` rebuilds the same pieces to give pixels and **asserts its count equals
`measure_cells(...).plant_px` for every cell of every tray of every photo scored**. M = those pixels
inside the item's window. *Crop rule* (references holding every leaf in the crop: logs 24, 33, 44.4):
M = mask inside the crop box. Per item, O = the outline: `r = |M| / |O|`, `IoU = |M n O| / |M u O|`,
`missed = |O \ M| / |O|`, `extra = |M \ O| / |O|`, `dropped = |M n O| = 0`. Outlines are rasterised
by pixel centres (ImageJ's rule, composite ROIs by even-odd; the raster reproduces ImageJ's Area to
within 4 px on log 24, which is checked on load). Per set, group and day: n, median r, p10 and p90 of
r, median |r - 1|, pooled ratio (sum M / sum O), mean and median IoU, count dropped.

**Human floor, a reference line and not a target.** IoU 0.915 = mean IoU of Aaron's pass 1 against
pass 2 on 13 potato plants on soil (log 24, range 0.839 to 0.945). About 4.0% area per outline =
0.057 (SD of pass 2 / pass 1 area over 15 plants, log 24) divided by sqrt(2), because a ratio of two
outlines holds two errors (log 61, sample-size paragraph); derived, not measured per outline. Both
are potato on soil and may not hold for other crops.

**Sets and their use.**

| Set | Reference | n | Rule | Use |
|---|---|---|---|---|
| log 61, exp 18 blind crops | Aaron's outlines, 12 Nov | 56 of 60 | cell | **Training.** Reproduction check only |
| log 24, potato on soil | Aaron's pass 1 (pass 2 only for the floor), capture 19380 | 15 | crop | Test |
| log 44.4, 8 cells | Aaron's outlines, Fiji, 21 Nov | 8 | crop | Test |
| log 33, 18 test cells | Aaron's corrections of grow drafts, or the draft accepted (21 of 60 truths are accepted drafts) | 18 | crop | **Secondary** test: reported with the accepted drafts apart; a truth that began as a machine draft is not an independent outline |
| log 24.4, squares on mats | callipers (log 18.5): 98.84, 398.30, 1597.94, 3020.97 mm2 | 12 squares, 36 + 31 photos | crop box 25 px wider than the square | Test |
| log 36, tray 4 and 5 step | none: a change | 2 trays | cell rule summed over the tray's plant cells | Test |
| exp 5 | Aaron's 20 outlines | 0 now | cell | Test; loader written (`loaders.exp5`), **not run, nothing on exp 5 is scored in step 0 part B** |

Test sets are opened once per method after the method is frozen. Loaders were built and debugged on
log 61; on the test sets only counts were checked (15, 8, 18 items). Log 24.4 and log 36 were run
once with `grow` and `margin20` for the reproduction check below, before this text was committed;
those numbers matched published ones, nothing was changed afterwards, and the results table repeats
the same deterministic run.

**Log 24 notes.** `t6_p1` (clipped by its crop edge) is replaced by `t6_p1b`, whose final ROI is the
CSV's last row (3670 px). `t3_p4` pass 1 is a composite polygon, not the box the design expected, so
all 15 plants carry an IoU (design: 14). **Log 33:** the one truth with no plant (A28, green
printed square) has `|O| = 0`: r is undefined and left out of r statistics, its IoU is 0 if the
method marks anything; development photos and geometry come from the development exp 3 copy.

**Log 24.4 and log 36 as events.** 24.4: each square is found as in `mats.py` (green > 150, ExG >
0.05, piece >= 1500 px inside tray 7's outline), the method's pixels in the square's box widened 25
px x tray 7's mm2 per px, divided by the calliper area of its size; "after" divided by 1.0022 (1.5 mm
mat). Photos 11:06 to 11:41 (36) and 11:47 to 12:17 (31) UTC on 5 Nov, leaving out the photos the rig
marked "visit". The per-size figure is the mean of the per-square means, range of the per-square
means. 36: tray 4 and 5 before windows 08:30 to 08:46 and 08:30 to 08:57, after 09:14 to 09:27 UTC,
6 Nov; per photo the cell rule summed over the tray's plant cells; step = median(after) / median(before)
- 1. The design windows are used as written (every photo, the rig's "visit" marks included); a second
table leaves out photos marked "visit" or "light changing", which leaves 3 before photos per tray
(log 36's own "before" was this narrow).

**Steadiness** (exp 18, 13 Nov 2026 UTC, 120 photos 10:00 to 12:00, no exclusions). (a) One-minute
change: per plant cell of trays 1 to 7, area mm2 = cell-rule px x the tray's mm2 per px; a pair is two
consecutive photos at most 150 s apart, neither excluded, the tray `placed` in both with none of the
warnings `no tag`, `tag seen, tray not found in the photo`, `two tags in one tray outline`, and its
stored centre moved at most 100 px (stand-in for "same slot": `tray_reading.slot` is NULL since
2 Nov, slot pitch is about 700 px); change = later - earlier; bands by the pair's mean area as in
`round2-cells/cells.py`; per band n, median |change|, p95 |change|, RMS. (c) Daily swing: the photos
of 08:35 to 23:59 UTC at minutes :00, :10, ..., :50, per tray the summed plant-cell area, the median
per UTC hour (hours with >= 3 photos), swing = max / min of the hourly medians. This is plant
movement (leaf movement, not lighting) and must stay visible. (b) the exp 5 five-minute change uses a
test day and is not run. **Seconds per photo:** `time.perf_counter()` around the method call only
(decode and geometry excluded), serial, one process, OpenCV default threads, over the 120 photos of
(a); media-server (AMD Ryzen 7 5700X, 8 cores, no GPU used), **not a Pi time**; the machine was shared
with another job, so the figures are an upper bound for this machine.

**Reproduction checks (design 3.7), passed before any scoring.**

| Check | Expected | Got |
|---|---|---|
| `CellPieces` counts = `measure_cells` | exact | exact on every cell, every photo scored (an assertion) |
| log 61, grow on captures 32285 and 32300, 56 plants | `grown_px` of `results_60.csv` | 56 of 56 identical; six group means of r within 0.001 of the log 61 table (`runs/step0/baseline/train/repro_log61.md`) |
| log 24.4, grow, 10 mm squares | 1.259 before, 0.963 after, +-0.01 | 1.259, 0.964 (all four sizes also match the published table to 3 places) |
| log 36, grow, tray 4 and 5 step | -22.7%, -22.3%, +-2 points | -22.6%, -21.9% |
| log 36, margin 20, tray 5 | +2.3%, +-2 points | +3.5% (design windows) |

**Limits.** Log 24.4 and log 36 are one morning each on one rig; the reference of log 33 leans toward
grow (accepted drafts); all outlines are Aaron's reading of an edge, the reference and not the truth;
the floor is from potato on soil; JPEG stills; plant height is not corrected (about 0.145% per mm);
seconds are media-server time; three of the four sets are production exp 18 photos, so the set
mixes rigs and dates only in log 33 and log 44.4. The exp 5 selection, days and the draw are the
sections above.

### Correction note, 2026-12-13 (added after the Opus review; the method above is not rewritten)

- **Log 33 is not a test of any baseline.** All 18 test truths began as grow drafts: 9 accepted as drawn, 8 corrected (most by under 1% of pixels), 1 empty (A28). "21 of 60" above is for all 60 truths; for the 18 test cells it is 9 accepted, 8 corrected. Its figures (grow r 1.000, IoU 0.999) are agreement with grow drafts, not accuracy, and are reported apart in `results.md` and left out of the headline table and picture.
- **A28 (no plant)** is a false positive (grow 2416 px, margin20 2672, rule A 2918), not "dropped", and is left out of the pooled ratio.
- **Steadiness (a):** grow's and margin20's 500 to 5000 mm2 tails are one piece on tray 7 switching between cells B4 and B5 (134 of about 15,800 pair-cells change by more than 1000 mm2), the cell rule working as `measure_cells` does. `results.md` gives a second table without B4 and B5. The steadiness section was produced at commit `f376194`.

## Plan 3: linear RGB rule fitted from the time series (development check)

Written before any held-out set is scored. Code: `experiments/663-segmentation-plans/plan3/`; models, label
counts and pictures: `~/temp.nobackup/segmentation-plans/runs/plans13/plan3/` (pictures also in
`~/temp.nobackup/scratch/663-segmentation-plans/plan3/`). Design: `runs/plans13/design.md`, sections 0, 2, 3.

**Question.** Does a straight-line colour rule, its weights fitted per experiment from how pixels behave over
time (no hand outlines), recover gray-green plants and mat edges at the cost of today's rule?

**Data and split.** Fitting data only: exp 5 training days 6, 7, 8 (soil), 9, 13 Dec (mats) at 10:04, 12:59,
15:59 UTC (08 UTC is lights-off: no exp 5 movement pairs, stated); exp 18 production photos at 10, 13, 16 and
23 UTC on days holding no test photo (soil 23 Oct to 4 Nov, mats 7 to 23 Nov; list in `exp18_select.py`).
Never opened: exp 5 3, 4, 5, 10, 11, 12 Dec; every test set. Keys: `exp18` (used on exp 18 sets), `exp5`
(exp 5 and `devother`: same rig, no series for exp 3 or 4). No outline is used in fitting or tuning.

**Label sources, and why each is certain.** Trays are compared only in the tray frame (homography from the
80 cell corners, 0.2 mm/px), only on undisturbed trays (centre moved <= 5 px, rotation <= 0.5 deg, all pairs of
the triplet), only between photos of one clock hour. Exp 5 trays were placed again here (tags, blue finder,
`place_cells`, flat 4.89 px/mm) because no stored readings exist for training days.
1. *New growth (plant), and the ground it covered (background t0).* Triplet of consecutive listed days; dE76
   (5x5 median) t0-t1 > 10, t0-t2 > 10, t1-t2 < 6; change mostly colour (|d a*b*| >= 0.5 |dL|); piece in a
   plant cell's window, >= 1 mm2, touching a core (3 px) or the cell's inner 60% square; no mat event or
   harvest inside. Certain because: a change that persists a day and has a hue shift is growth, not a shadow or
   watering. Weakness (seen): the samples are leaf-edge pixels, mixed with the ground (mean exp 18 growth RGB
   56/72/74 against t0 49/69/96).
2. *Never-change, table.* Photo-frame table inside the corner tags, 150 px from every tray outline, not inside
   the hull of an untagged blue region, with dE < 5 between every same-hour photo of a window of >= 2 days.
   Added, objectively: leaf cores widened 36 px removed (grass blades lie over the exp 5 table); no white-paper
   rule (the table is light gray). Weakness: exp 18 weekB 13 h also holds white boxes (static, not plant).
3. *Never-change, exp 5 empty cells and tag-cell ring* (outside every plant cell's window). The ring is
   removed by the white-paper exclusion, so in practice only empty cells (blue floors). No exp 5 mat samples
   (no plant over mat, no mat texture): a limit that matters for the 11 Dec test day.
4. *Movement pairs, exp 18 only.* Peak 16 UTC, low **23 UTC** (design said 08 UTC: lights-off in exp 18 after
   23 Oct, exposure 66465 us). Each photo's linear RGB divided by its own tray-plastic median; flip = chromaticity
   change > 0.02 on day d and d+1, peak touches a core, low does not. Reverse flips: 110 441 against 660 788
   forward pixels (14%, under the 20% limit), so the pairs are kept. Certain because: the leaf is at its
   high position in the afternoon and the same pixel is bare mat at night, on two days running.
5. *Yellowing:* counted in the events files (`yellow_px`), not fitted, 0 to 60 px per event.

**Checks of the sources.** Exp 5: 13 growth/mat-day pictures and 4 table pictures, all looked at. Exp 5 growth
at 16 UTC (2 of 2) marked wet-soil patches as growth: source dropped for exp 5. Exp 18: 91 event pictures on
7 contact sheets and 9 table pictures, all looked at. 8 of 61 growth events (hours 10 and 16, triplets
16-19-20 and 19-20-21 Nov) marked whole mats: the camera's exposure changed by 1.5 times between the days
(2858, 1818, 1922 us). Hours 10 and 16 were therefore above the 1 in 10 limit. Rather than drop the sources, a
rule was added after seeing this (decision): a triplet needs exposure within 20% across the three photos
(contaminated ones 1.53 and 1.57, clean ones at most 1.09; one clean-looking event at 1.28 also fell out).
Soil-period growth triplets on exp 18: none survived (trays moved); exp 18 soil is covered by movement pairs
31 Oct to 1 Nov only.

**Method.** Features r = R/(R+G+B), g (1e-6 added). Logistic regression by Newton steps, L2 1e-3, class
weights equal, within a class each photo equal (table: by the photos its window stands for), within plant each
cell equal, cutoff probability 0.5. L2 convention (decision, made before any score): weights of mean 1. With
weights summing to 1 the same 1e-3 changed exp 5 weights from (-1.0, 4.0, -3.0) to (1.8, 2.2, -4.0), i.e. it
bound; both fits are in `fit_weights_firstconvention.json`. Reported as (wR R + wG G + wB B)/(R+G+B) > c, weights
sum 0, sizes sum 8. Variants: `p3_rgb` (R/255, G/255, B/255, intercept), `p3_table` (32^3 histograms, +1
smoothing; diagnostic, not judged), `p3_nomove` (exp 18 without movement). Applied per photo: tray outline,
tag x1.6 and white paper out, rule > cutoff, pieces < 1.0 mm2 dropped; no cores, growing or cell limits.
Samples capped at 200 000 per class per key, seed 663.

**Frozen weights.** exp18: (-2.66, 4.00, -1.34), c = 0.051. exp5: (-1.03, 4.00, -2.98), c = 0.013. Beside Helios
(-1, 4, -3), c = 0.1, and log 35.11 rig fit (-0.76, 4.00, -3.24), c = -0.255. Week A and B fits differ by
0.41 degrees. exp18 without movement: (-2.97, 4.00, -1.03), c = 0.075.

**Training-sample check (not a score).** Share of each source called plant by its own `p3`: exp 18: growth 0.83,
growth t0 (the ground) 0.64, movement peak 0.95, movement low 0.47, table 0.00; exp 5: growth 0.96, soil t0
0.65, empty cells 0.00, table 0.00. The rule cannot separate the leaf-edge samples from the ground they
covered, because those samples are mixed pixels.

**Pass criteria (fixed, design section 3).** G1 no gray-green plant dropped whole (waits); G2 median r 0.90 to
1.10 (waits); G3 median IoU >= 0.85 (waits); M1 24.4 squares within +-5% for every size (reading); M2 log 36
step within +-3% for trays 4 and 5; N1, N2 log 24 and 44.4 median |r-1| <= grow's + 0.01 and mean IoU >= grow's
- 0.005 (decision); X1 stop: log 33 test cells lose > 0.005 IoU against grow; T1 1-minute RMS change <= 1.10 x
grow's (decision); T2 daily swing >= 1.10 and hour of maximum within 2 h of grow's (decision); W1 plan 3:
median per-cell |area A / area B - 1| <= 0.04 on log 61's photos (decision). S1 reported only.
Human floor: IoU 0.915, 4.0% per outline. Comparison beside grow, margin 20, rule A.

**Training view (log 61, 56 crops, cell rule; log 33 production training cells, 17, crop rule).** Not tuning.
`p3_exp18`: median r 7.33 (log 61), 10.07 (log 33); mean IoU 0.075 and 0.062. grow: r 0.77, IoU 0.73 and r
1.00, IoU 0.885. The rule calls the mat and soil plant. W1 on training photos: median 2.06 (fails by far, but
both fits over-call). Time: `p3` 2.4 s per exp 5 photo (grow 1.9 s), media-server, not a Pi time.

**Limits.** Labels are leaf-edge mixed pixels (above); exp 5 has one soil triplet, 3 undisturbed trays at 10 h
(8, 25, 51; tray 9 missed by 0.02 to 0.05 degrees), no mat plant samples and no movement pairs; exp 18 growth
labels are on mats only; parallax limits labels to undisturbed trays (many trays move: 218 of 336 triplets);
the tag ring adds nothing; a 20% exposure rule, the 23 UTC low state, the L2 convention and the core cleaning of
the table were chosen after seeing pictures or first fits, never outlines; plant height not corrected.

**Plan 3 results, scored once on 2026-12-13 (development check; frozen rule of commit 9afa8cf, harness commit 9afa8cf).**
Sets: log 24, log 44.4, log 24.4 squares on mats, log 36 tray step, log 33 test cells (agreement with grow drafts,
not accuracy; A28 a false positive). Keys: `exp18` on production photos, `devother` on development photos. Full tables
and per-item CSVs: `~/temp.nobackup/segmentation-plans/runs/plans13/plan3/results.md` and `results/`.
Median r / mean IoU, `p3` against grow: log 24 (15) 0.60 / 0.58 against 0.94 / 0.87; log 44.4 (8) 8.56 / 0.28 against
1.39 / 0.73; log 33 test (17) 4.53 / 0.17 against 1.00 / 0.96 (A28: 58 919 px false positive, grow 2 416). Log 24.4:
change from backing to mat +170%, +106%, +46%, +23% for the 10, 20, 40, 55 mm squares (grow -24%, -13%, -6%, -3%).
Log 36 step: tray 4 +1550%, tray 5 +2850% (grow -22.6%, -21.9%). `p3_rgb` and `p3_table` fail the same way.
Criteria: N1 FAIL (median abs(r-1) 0.398 against 0.061; IoU 0.576 against 0.874), N2 FAIL (7.56 against 0.39; IoU 0.278
against 0.727), X1 FAIL (IoU 0.168 against 0.958, the stop: plan 3 ends), M1 FAIL (all four sizes outside +-5%), M2 FAIL
(both trays outside +-3%). Not judged here: G1 to G3 (exp 5 outlines), T1 and T2 (steadiness not run), W1 (training
data: 2.06 against 0.04, fails). The rule under-calls potato on soil (log 24) and calls mats plant; on 24.4 and 36 the
blue mat is read as plant. Plan 3 fails as specified; no setting was changed after the training view.

## Plan 1: background-aware colour model (development check)

Written before any held-out set is scored. Method code `experiments/663-segmentation-plans/plan1/`;
models, label counts, label pictures and tuning in `~/temp.nobackup/segmentation-plans/runs/plans13/plan1/`
(the design says `results/plans13/`; this run uses `runs/plans13/plan1/`). Pictures:
http://media-server:8001/663-segmentation-plans/plan1/ (sheets `sheet_*.jpg`). Code commit: the
worktree HEAD recorded in each model file (`p1_<key>.npz`, field `commit`).

**Question.** Does a per-experiment colour model of the backgrounds (tray plastic, soil, mat, table), with a
per-plant model seeded from leaf cores, recover gray-green plants and mat edges without counting tray, mat,
soil or table?

**Data and split.** Fitted and tuned only on training sources (design 0.1): log 33 training cells (17 production,
25 development), log 61 outlines (56 blind crops of 60; the 4 plants outlined for #589 are not loaded because
their crop origins are not recorded), the 14 full photos those come from, and exp 5 training photos of 2, 6, 7,
8, 9 and 13 Dec (19 photos at hours 10 and, where copied, 13 and 16 UTC; the 4 lights-off 08:00 photos are not
used; no photo of 3, 4, 5, 10, 11, 12 Dec and no test-set photo was opened). Keys (design 0.2): `exp18`
(production), `devother` (development exp 3), `exp5`. Exp 5 has no training outlines, so its settings are those
tuned on exp 18. Development log 44.4 and log 33 cells use a model from another experiment.

**Label sources** (fit only, never scored against; design 1.2). Per key, each class a Lab mixture.
- `exp18`, `devother` cell, plastic, table: pixels outside the log 33 training truth by at least 3 px (6 px for the
  21 accepted drafts), split by geometry (inside a cell square, inside the outline outside cells, outside the
  outline). Certain because log 33's rule is that every leaf in the crop counts, Aaron checked every crop on
  10 Nov, and the gap keeps out his edge. Weakness: accepted drafts lean to grow. Yellow and brown tissue is
  background here, as in log 33 (10 Nov).
- `exp18` table from geometry on all 14 full photos: inside the corner-tag quadrilateral shrunk 100 px, at least
  150 px from every tray outline (tagged or not), outside the hull of any blue region whose hull exceeds half a
  tray, outside tags, nothing green within 15 px. Certain because nothing grows on the table.
- `exp18` mat: log 61's 2 photos, inside cells of planted pots (the 56 outlined cells), blue minus
  max(R, G) above 40, holes up to 2 mm2 filled, eroded 5 px, all pixels (plant outline widened 3 px removed).
- `exp5` soil (6, 7 Dec and 8 Dec 09:59 and 10:04): plug-cell pixels at tray-frame positions that show mat on 9 Dec
  (tray homography from the 20 placed cells), eroded 10 px, 15 px from cores. Weakest source; a leaf that moved
  off a plug in 24 h would be mislabelled soil (none seen).
- `exp5` mat (9 and 13 Dec; also 8 Dec 12:59 and 15:59 are mat-day photos for cores only): inside cells that
  held a plug on 8 Dec 10:04, same rule as exp 18 mat. `exp5` table: as exp 18 (19 photos). `exp5` plastic
  (same photos as soil): inside the outline, at least 100 px from every plug cell, 15 px from cores, plus the
  tag-cell ring where it reads at least 85% blue.
- `plant` every key: hand outlines (log 61 and log 33 truths eroded 2 px), cores (greenness above 0.07 with
  G above R, eroded 1 px) inside plug cells (exp 5) or cells of trays 1 to 7 (exp 18), and far-from-background
  pixels (squared Mahalanobis distance at least 25 to every component of every background class, a* below 0,
  8-connected pieces of at least 1 mm2). The last is a self-label. Printed squares and sheet marks are removed
  by a shape rule (filling at least 90% of their minimum-area rectangle).

**Picture check** (design 0.3; every label source was drawn on every photo before any fit). Stage 1 overview
sheets viewed: exp 18 14 of 14 photos, development 25 of 25 crops, exp 5 18 of 19 photos (the 19th is the 10:04
twin of a viewed photo); stage 2 (far-from-background) 6 of 14 exp 18 and 6 of 19 exp 5 photos; at overview
scale. Numerical check: the share of background-labelled pixels with a* below -6 (green) is at most 1.3% on any
photo (mean 0.0 to 0.3%); plant labels are 78 to 96% green. Contamination found and handled by rule, before any
fit: (1) printed green squares and sheet corner marks counted as cores on 3 of 14 exp 18 photos: cores are now taken
in trays 1 to 7 only and printed shapes are removed; (2) exp 5 photos of 8 Dec 12:59 and 15:59 already show mats
in three trays, so labelling them soil or plastic would have put leaves in the plastic class: they are used as
mat-day photos only (the design said 6, 7, 8 Dec); (3) the pale table was removed by the white-paper rule: that
rule is not applied outside tray outlines, as in the app. No source was dropped. The design drops a source with
contamination on more than 1 photo in 10; (1) is 3 in 14 and is repaired by a rule, not by hand: this is a
departure for the coordinator.

**Method** (design 1.3 and 1.4). Lab is OpenCV float Lab (a feature space, not a colour measurement). Mixtures:
`cv2.ml.EM`, full covariance, 2 or 3 components by BIC (BIC chose 3 for every class), covariance eigenvalues
floored at 0.5, trimmed once (1% lowest likelihood dropped, refit); at most 200 000 pixels per class, each photo
equal (at most 60 000 per photo and class kept). Exact look-up table for all 2^24 RGB colours: log density of the
best background class and of plant (int16 in steps of 0.05, not 0.01 as the design says, because the range of
0.01 steps is too small). Per tray, inside the outline minus tag square x1.6 and white paper: core = greenness
above 0.07 with G above R; seed = posterior(plant) above 0.99 (log ratio above ln 99, equal priors between plant
and the best background) in pieces of at least MIN_SEED mm2, plus cores, assigned to the cell holding most of the
piece (pieces outside cells never seed); per seeded cell, window = cell square scaled 2x, candidate = core or
max(log p_cell, log p_plant) minus background above TAU, 8-connected pieces holding a seed kept; per-cell Lab
Gaussian on the cell's seed pixels (eroded 1 px, at least 50 pixels) plus 1.0 I; pieces under MIN_SEED mm2 dropped.
All non-tag cells may seed on every day (the photo alone cannot tell a soil day from a mat day).

**Tuning** (design 1.5). Grid TAU in {-2, -1, 0, 1, 2} (natural log) x MIN_SEED in {0.5, 1.0, 2.0} mm2, 15
settings, on 73 items (56 log 61 by `px_unclipped`, 17 production log 33 training cells by the crop rule), exp 18
key. Choice: lowest median |r - 1|, ties within 0.005 broken by higher mean IoU. Chosen **TAU = -2, MIN_SEED = 0.5**
(median |r - 1| 0.0467, mean IoU 0.858). The optimum lies on the edge of the grid (TAU = -2); the grid was not
extended. MIN_SEED changes the result by at most 0.0003. Training view (not a test): log 61 median |r - 1| 0.038,
IoU 0.887 (grow 0.226, 0.729); production log 33 training cells median |r - 1| 0.222, IoU 0.766 (grow 0.019,
0.885, which leans to grow because 7 of the 17 are accepted grow drafts). Small seedlings are
under-called (r 0.57 to 0.8) and four of the later mat-period cells over-called (r 1.1 to 1.7). Nothing is changed
after seeing this.

**Pass criteria** (fixed in the design before any run, copied; readings and decisions are the design's).

| # | Criterion (PLANS) | How computed | Judged |
|---|---|---|---|
| G1 | Exp 5 gray-green: no plant dropped whole | exp5 items with pre-draw group `gray-green`, cell rule, clipped window: count `dropped` = 0 | Waits for the outlines |
| G2 | median r 0.90 to 1.10 | same items, median r | Waits |
| G3 | IoU 0.85 or more | same items, median IoU (reading: "median") | Waits |
| M1 | 24.4 squares within +-5% (now -23.5%) | per size (10, 20, 40, 55 mm), mean ratio after (mat) / mean ratio before (gray backing) - 1, within +-0.05 for every size | Now |
| M2 | log 36 step within +-3% | tray 4 and tray 5 each, S0's step, within +-0.03 | Now |
| N1 | Log 24 no worse | median abs(r - 1) at most grow's + 0.01 and mean IoU at least grow's - 0.005 | Now |
| N2 | Log 44.4 no worse | as N1 | Now |
| X1 | Stop: log 33 test cells lose more than 0.005 IoU | mean IoU of the 18 against grow's on the same cells; accepted drafts reported apart but counted | Now; failing it ends the plan |
| S1 | Secondary: log 61 -C against Fl43 gap from 33% to under 15% | (mean method px -C / mean method px Fl43) / (mean hand px -C / mean hand px Fl43) under 1.15, `px_unclipped` (grow: 1.33) | Now, but training data for plan 1: a development view |
| T1 | Steadiness: 1-minute change survives | RMS change at most 1.10 x grow's per S0 3.6a band | Now (exp 18); 3.6b waits |
| T2 | Daily swing survives | each tray 1 to 7: swing at least 1.10 and hour of the maximum within 2 h of grow's | Now |

A plan passes when G1 to G3, M1, M2, N1, N2, T1, T2 hold and X1 does not trigger. S1 is reported, not required.
Human floor (IoU 0.915, 4.0% per outline) is a reference line. Small n: log 24 has 15 items, log 44.4 8, gray-green
at most 10. (W1 is plan 3 only.)

**Comparison** beside `grow`, `margin20` and `ruleA` on the same items (S0 baselines, `runs/step0/baseline/`).

**Seconds and memory.** p1 median 6.3 s per photo (p90 6.7 s) on the 14 exp 18 photos of 12 trays, 1.2 to 2.2 s
on four exp 5 training photos of 5 to 7 trays, against grow 0.6 s and 0.1 to 0.2 s; peak 1.1 GB for one process
holding one 64 MP photo and the 64 MB look-up table. Media-server time (16 cores), not a Pi time. The Pi
packing of design 1.7 is not done (only if plan 1 passes).

**Limits.** Exp 5 settings are untested before the test (tuned on exp 18 potatoes only; the optimum is on the grid
edge). Per-experiment fits do not transfer between rigs. Exp 5 trays of training days were placed from the photos
by the app's own finder (flat scale from the tray tags), not read from the rig. Gray-green leaves are weakly
represented in the exp 5 plant class (cores and far-from-background pixels leave many bluish-gray leaves
unlabelled in the pictures): the plant model may not call them. `devother` has no table class (no development
crop shows table). The plant class of every key is partly self-labelled and tied to the app's cores. Same plants
in training and test days. Plant height is not corrected. Outlines are Aaron's reading of an edge.

**Where the raw data is.** `runs/plans13/plan1/`: `models/p1_{exp18,devother,exp5}.npz` (mixtures, settings, photo
sha256, label counts, commit) and `_lut.npz`; `tuning.json`, `tuning_items.csv`, `train_view.json`,
`timing_exp5.json`, `fit-result.md`, `exp5_geom/` (placements), stage 1 label files.

**Plan 1 amendments before any scoring (13 Dec 2026, coordinator rulings, training data only).**
(1) Label source change: printed green squares and sheet corner marks were counted as cores (leaf-core
seeds) on 3 of 14 exp 18 photos. The label source was changed, on training photos and before any fit, to cores
in trays 1 to 7 only with printed shapes (pieces filling at least 90% of their minimum-area rectangle) removed.
Accepted by the coordinator.
(2) The tuning grid sat on its edge (TAU = -2). It was extended in the same direction on the same 73 training
items with MIN_SEED 0.5: TAU -3, -4, -5, -6 gave median |r - 1| 0.0523, 0.0574, 0.0598, 0.0729 (mean IoU 0.865,
0.871, 0.875, 0.874), against 0.0467 (IoU 0.858) at -2 and 0.0564 at -1. Median |r - 1|, the choice rule, rises
for four steps, so the optimum -2 is interior. **Frozen: TAU = -2, MIN_SEED = 0.5 mm2** (record
`runs/plans13/plan1/frozen.json`, `tuning_ext.json`). Models and settings are not changed after this commit.

**Plan 1 results, 13 Dec 2026 (development check; frozen TAU = -2, MIN_SEED = 0.5; scored once with the step 0
harness; exp 5 not scored).** Per-item CSVs, `results.md`, `verdicts.json` in `runs/plans13/plan1/`; picture
http://media-server:8001/663-segmentation-plans/plan1.png. Median r / mean IoU, p1 against grow: log 24 (15)
0.79 / 0.79 against 0.94 / 0.87; log 44.4 (8) 1.07 / 0.79 against 1.39 / 0.73; log 33 test (17 with plant;
agreement with grow drafts, not accuracy) 0.83 / 0.79 against 1.00 / 0.96. Log 24.4 change on mats: 10, 20, 40,
55 mm squares -10.3, -5.6, -3.2, -1.6% (grow -23.5, -12.7, -6.2, -2.6). Log 36 step: tray 4 +19.7%, tray 5
+25.9% (grow -22.6, -21.9). Criteria: M1 fail (10 and 20 mm outside +-5%); M2 fail; N1 fail (median abs(r-1)
0.210 against 0.061, IoU 0.788 against 0.874); N2 pass (0.107 against 0.388, IoU 0.791 against 0.727); X1
triggers (0.787 against 0.958), which ends plan 1; T1 fail (50-100 and 100-200 mm2 bands, RMS 1.29 and 1.16 x
grow); T2 fail on tray 7 only (swing 1.05; grow's own is 1.04; trays 1 to 6 hold, 1.45 to 1.58, hour of maximum
equal to grow's); S1 1.063 (reported, training data); G1 to G3 wait for the exp 5 outlines. Plan 1 fails as
specified. Limits as in the plan 1 section; log 24 has 15 items, log 44.4 8, log 33 test 17.

**Correction, 13 Dec 2026 (review of the plan 1 results).** X1 not applied: the log 33 test truths are grow drafts, so X1 measures agreement with grow, not accuracy (review 2026-12-13). Plan 1 fails on N1, M1 and M2 without it. T2 tray 7 fails, and grow fails it too (swing 1.04).

## Plan 2 v0: pixel forest on human labels (development check)

*Written 2026-12-13 before any forest was fitted or scored.* Label: development check. Code
`experiments/663-segmentation-plans/plan2/`; samples, models, CV results and per-item CSVs in
`~/temp.nobackup/segmentation-plans/runs/plan2/`; label pictures
http://media-server:8001/663-segmentation-plans/plan2/labels/. Python and library versions: scikit-learn 1.10.0,
scipy 1.18.1, OpenCV 4.10.0 (a `--target` install beside the repo venv).

**Question.** Does a random forest on multiscale pixel features, trained on human outlines of plants and on
geometry and event labels of the backgrounds, read potato edges on soil, edges on mats and plants on mat and
soil with one model? Plans 1 and 3 failed on the held-out sets (review 2026-12-13): plan 1 lost about 20% of area
at potato edges on soil and read mat squares 6 to 10% small and a tray step 20 to 26% large; plan 3 called mat and
soil plant because its growth labels held them. Plan 2 uses human outlines for every plant pixel and no
machine-made plant label of any kind (no cores, no drafts, no far-from-background pixels, no series).

**Features** (`plan2/features.py`). Half resolution (2x2 mean), so a sigma of s is 2s px of the photo. Six
channels: L*, a*, b* (OpenCV float Lab), greenness (2G - R - B)/(R + G + B), blue excess (B - max(R, G))/255,
HSV saturation. Smoothed at sigma 0.7, 2, 4 (18 features). On L*, a*, greenness and blue excess at sigma 1, 2, 4:
gradient magnitude and Laplacian of the smoothed channel (24 features). 42 in all, sigma at most 4 as the
plan says. Features are made in row strips with a 24 row margin, only inside tray outlines at prediction time.
Prediction: forest probability at half resolution, bilinear to full size, threshold, tray tag square x1.6 and
white paper removed (the app's exclusions), pieces under MIN_MM2 dropped; the harness's cell rule then gives
each cell its pieces.

**Labels and their sources.** Plant pixels come only from human outlines:
- log 61: 56 blind crops of Aaron's outlines (the 4 #589 plants are not used: their crop origins are not
  recorded, so their pixels cannot be located). Background in those crops: pixels outside the outline by at
  least 1 half-resolution px (2 px of the photo), not inside the exclusions and not within 6 px of a neighbour's
  green core (a neighbour's leaf lying over this crop is not background). Source photos: captures 32285 and 32300.
- log 33 training cells: only the 30 where Aaron corrected the draft (10 production, 20 development). The 12
  accepted drafts (7 production, 5 development) are **left out**: they are grow's masks and the plan says human
  pixels only. This departs from "42 cells" in the brief and is a flag in `labels.human_items18` if the
  coordinator wants them back. Every leaf in a log 33 crop is outlined (log 33 rule, checked 10 Nov), so all
  of the crop outside the outline (by 1 half-resolution px) is background, yellow and brown tissue included.
- Edge handling: 1 half-resolution px each side of an outline is ignored (human edge error); pixels within 4
  half-resolution px each side of the outline are the *edge band*.
Background from geometry and events, each argued certain in `runs/plans13/design.md` (plan 1's builders,
reused):
- exp 18 table: inside the corner-tag quadrilateral shrunk 100 px, at least 150 px from every tray outline, outside
  big blue regions, tags and anything green.
- exp 5 training photos (2, 6, 7, 8, 9, 13 Dec, hours 10, 13, 16 UTC; 19 photos): table as above; plastic (inside
  the outline, 100 px from every plug cell, 15 px from green, plus the tag-cell ring where it reads 85% blue); soil
  on 6, 7 and 8 Dec (morning): plug-cell pixels where the same tray shows mat on 9 Dec, eroded 10 px; mat on 9 and 13
  Dec: inside cells that held a plug on 8 Dec, blue excess above 40, eroded 5 px. There is **no plant label from
  exp 5**: Aaron's scribbles do not exist yet. The exp 5 gray-green plants therefore have no positive
  examples in v0; this is the largest known limit.
Photos of 3, 4, 5, 10, 11, 12 Dec and every test set are not opened before the settings are frozen and committed.

**Sampling and weighting.** Seeded (663). Per source and class at most 4000 plant interior, 3000 plant edge
band, 2500 per background class interior and 2500 edge band (background in cells, background other),
3000 for each geometry class. Edge weighting: samples in the edge band get weight EDGE_W in the fit; interior
samples weight 1. The labelled share of plant pixels is not the real share; the probability threshold THR absorbs it.

**Settings tried by cross-validation (grid fixed now).** Forest: scikit-learn RandomForestClassifier, 100 trees,
`min_samples_leaf` 5, `n_jobs` 8 (cap), seed 663. Grid: EDGE_W in {1, 4}, MAX_DEPTH in {10, 16}, THR in {0.4,
0.5, 0.6}, MIN_MM2 in {0.5, 1.0}. 24 settings; the 4 forests per fold are fitted once and THR and MIN_MM2 are
applied to saved probabilities.

**Cross-validation, grouped by day and plant, training data only.** Six folds. Fold 1: both log 61 photos
(one day, 56 items) held out. Folds 2 to 6: the 30 log 33 human cells grouped by day (cells whose plant,
(tray, cell) on the same rig, appears on days linked to a group are put in the same fold) with the five folds filled
largest first. Each fold also holds out one exp 5 day (2, 6, 7, 8, 9, 13 Dec in turn, all photos of that day). A
held-out day's photos contribute nothing to the fit of its fold. Scored per fold: (a) on the held-out human items,
the harness's own item score (cell rule for log 61 through the full tray method, crop rule for log 33 cells;
development crops on the crop alone, no outline restriction), (b) on the held-out exp 5 day, the share of
sampled background pixels called plant, per class. **Selection rule, fixed now:** the highest of (mean IoU over
all 86 human items minus 5 times the exp 5 background false-positive share), ties within 0.005 broken by lower
median |r - 1|. The settings are then frozen and committed before any test set is opened.

**Pass criteria (copied from PLANS.md, plan 2; fixed now).**

| # | Criterion (PLANS.md) | How it is computed here | Judged |
|---|---|---|---|
| E1 | Exp 5 crops other than grass: median abs(r - 1) at most 10% and at most half grow-from-cores' error | exp5 items not in group `grass`, cell rule, clipped window, median abs(r - 1); grow's on the same items | Waits for Aaron's exp 5 outlines |
| M1 | Mats: plan 1's mat targets, 24.4 squares within +-5% | per size, mean ratio on mat divided by mean ratio on backing, minus 1, within +-0.05 for every size | Now |
| M2 | Mats: log 36 step within +-3% | trays 4 and 5 each within +-0.03 | Now |
| L1 | Log 24: IoU at least 0.87 | mean IoU of the 15 items (iou_valid) | Now |
| L2 | Log 24: area within +-5% | median r between 0.95 and 1.05 (pooled ratio also given) | Now |
| T1 | Steadiness no worse | per exp 18 one-minute band with n at least 30, RMS at most 1.10 x grow's | Now |
| T2 | Steadiness no worse | trays 1 to 7: daily swing at least 1.10 and hour of the maximum within 2 h of grow's | Now |
| B1 | Must beat plans 1 and 3 on some crop group to justify the cost | on the exp 5 groups (gray-green, green; grass reported), median abs(r - 1) lower than both plans' | Waits for the outlines (plans 1 and 3 are not scored on exp 5 either); per-set comparison reported now |

Log 44.4, and the log 33 test cells (reported apart: their truths are grow drafts, so the figures are agreement
with grow, not accuracy) are scored and compared, but are not pass criteria of plan 2.

**Limits.** v0 has no human plant label from exp 5, so gray-green exp 5 plants are an extrapolation from exp 18
plants. Log 61 and the log 33 cells are exp 18 (production) and exp 3 (development) plants on soil and mats of
Oct and Nov: exp 5 soil and mat are labelled only as background. Smoothing (sigma 4 at half resolution is 8 px of
the photo) widens edges; the edge band and EDGE_W are the answer to that, and a 1 px ring is about 20% of a
seedling's area. Soil and mat backgrounds of exp 5 are event labels (plan 1's); a leaf that moved off its plug
between 8 and 9 Dec would be labelled soil. Seconds per photo are media-server times, not Pi times; the plan
expects about 45 s for an exp 18 photo, too slow for one photo a minute on a Pi without a smaller feature set.
The correction rounds (Aaron corrects 30 proposals from 2, 6, 7, 8, 9, 13 Dec, then 20 more) have not started.

**Plan 2 v0: cross-validation and frozen settings (13 Dec 2026, written before any test set was opened).**
Six folds as above (fold sizes: log 61 56 items; the log 33 human cells fall into five day groups of 4 to 16
sources, and the plant links join all development days into one group, so fold 2 holds 16 sources and folds 5 and
6 hold 2 each: `plan2/cv_folds.json`). 49 label sources, 453,104 samples (100,642 plant). Every number below is
cross-validation on training data, not a test. First grid (24 settings, `runs/plan2/cv`): best THR 0.4 (the lowest
of the grid), mean IoU 0.792, median abs(r - 1) 0.164, median r 0.876, exp 5 background false-positive share 0.0008:
the forest under-calls plant (log 61: 20% of outline pixels missed, 1% extra). The optimum lay on the grid edge,
so the grid was extended once on training data (as plan 1 did), before freezing: EDGE_W in {4, 8}, MAX_DEPTH 16,
THR in {0.2, 0.25, 0.3, 0.35}, MIN_MM2 in {0.5, 1.0} (`runs/plan2/cv_ext`); the selection rule was not changed and was
applied to all 40 settings (`plan2/cv_summary.md`). **Frozen: EDGE_W 8, MAX_DEPTH 16, THR 0.2, MIN_MM2 0.5**, 100 trees,
`min_samples_leaf` 5, seed 663. Its CV figures: mean IoU 0.811 (log 61 0.850, log 33 human cells 0.738), median IoU
0.853, median abs(r - 1) 0.099, median r 0.951; exp 5 background false-positive share 0.0019 of sampled pixels (table
0.0006, soil 0.0067, mat 0.0000, plastic 0.0007). The surface is flat near the choice: EDGE_W 4 gives the same
IoU (0.813) at THR 0.2, and THR 0.25 is 0.002 lower; the optimum is still on the edge of the grid (THR 0.2) and
was not extended again. The log 33 human cells (30; production IoU 0.75, development 0.81) are worse than log 61
(0.85): several are tiny seedlings (the smallest has 479 labelled plant pixels at half resolution), where a few stray pixels are a large share. The
final forest was fitted on all 49 sources (30 s, 8 jobs). Model `runs/plan2/models/p2_v0.joblib`, sha256
`afcc36f77fa89ff1d4bd281b0af6c738ca36834b61e8f7e0feb451aba456952b`; settings in `plan2/frozen.json`, committed
before scoring. **Seconds per photo** (method call only, media-server, shared machine, load 5, forest 8 jobs, training
photos): exp 18 9.8 s median (6.9 to 9.9 s, 4 photos of 12 trays; grow 0.56 s), exp 5 4.0 s (2.6 to 4.5 s, 4 photos
of 5 to 7 trays; grow 0.21 s); peak memory 791 MB. The plan's estimate of about 45 s per exp 18 photo is not what a tray-only,
half-resolution prediction takes here; a Pi 5 with 4 GB is a different machine and is not measured.

**Plan 2 v0: results (13 Dec 2026, scored once with the committed harness, frozen settings of `plan2/frozen.json`).**
Full tables, per-item CSVs and picture sheets: `plan2/results.md`, `runs/plan2/results/`,
http://media-server:8001/663-segmentation-plans/plan2.png and `plan2/sheets/` (one sheet of hand outline, plan 2 and grow per
test item, three per row). Exp 5 was not scored: Aaron's outlines do not exist yet, so E1, B1 and the exp 5 groups are open.

| Set | n | plan 2 median r / mean IoU | grow | plan 1 | plan 3 |
|---|---|---|---|---|---|
| log 24 potato on soil | 15 | 0.974 / 0.891 | 0.941 / 0.874 | 0.790 / 0.788 | 0.602 / 0.576 |
| log 44.4 cells | 8 | 1.415 / 0.718 | 1.388 / 0.727 | 1.071 / 0.791 | 8.562 / 0.278 |
| log 33 test cells (agreement with grow drafts, **not accuracy**) | 17 | 1.079 / 0.858 | 1.000 / 0.958 | 0.831 / 0.787 | 4.530 / 0.168 |

Criteria (fixed above): **L1 pass** (log 24 mean IoU 0.891, limit 0.87; human floor 0.915); **L2 pass** (median r
0.974, pooled 0.982, limit 0.95 to 1.05); **M1 fail** (24.4 squares, change on mat: 10 mm -17.3%, 20 mm -9.5%, 40 mm
-5.2%, 55 mm -2.5%; plan 1 -10.3, -5.6, -3.2, -1.6; grow -23.5, -12.7, -6.2, -2.6); **M2 fail** (log 36 step: tray 4 +2.3%,
tray 5 +6.6% with the design windows, +2.3% and +7.7% without the visit photos; plan 1 +19.7, +25.9; plan 3 +1550, +2850;
grow -22.6, -21.9); **T1 pass** (no band with n at least 30 above 1.10 x grow's RMS; the large-area bands are 0.60 to 0.66
of grow's; the one band above, 0.001 to 1 mm2, has n 7); **T2 fail on tray 7 only** (swing 1.04; grow's own is 1.04, so
grow fails the same test; trays 1 to 6 hold, 1.41 to 1.48, maximum hour equal to grow's). **E1 and B1 not judged.** Plan 2 v0
fails M1, M2 and T2 and so cannot pass as specified; it comes far closer than plans 1 and 3 on potato on soil
(IoU 0.891 against 0.788 and 0.576) and on the mat step (+2 and +7% against +20 and +26%), and it is no better than grow
on log 44.4 (median abs(r - 1) 0.415 against grow's 0.388; the small seedling cells are over-called, r 1.67 to 2.01 on three of them,
as grow's are) and worse than plan 1 there (0.107).

What the failures look like. On the 10 mm squares plan 2 reads 1.34 times the calliper area on the grey backing and
1.11 times on the mat: it adds an edge ring to a small square on the backing that it adds less of on the mat, so the
ratio between them is off. The forest never saw the grey backing of tray 7 as a label (the backing is not in a
labelled tray). This is a reading of the figures, not a tested cause. The log 33 test figure is agreement with grow's drafts and
says nothing about accuracy (A28, the green printed square, is a false positive of 2747 px, grow 2416). Small n: log 24 15
items (one photo), log 44.4 8, log 33 test 17; none of these sets was used to choose any setting. Seconds per photo in the
scoring runs (method call, media-server, shared): 9.1 to 11.1 s on the 12-tray exp 18 photos, 3.5 to 4.6 s on the development
photos of log 44.4. What v0 does not show: whether the exp 5 gray-green plants, with no human label in the training data,
are found (the next step is Aaron's scribbles or the 30 proposals, `plan2/propose.py`, which has been run only on a test
folder of 6 training-day windows).

**Correction, 13 Dec 2026 (review of the plan 2 results; the text above is not rewritten).**
1. *Fold sizes (CV paragraph).* The statement that the plant links join all development days into one group is wrong. Fold 2 holds 12 sources (11 development crops of 3 and 4 Nov and capture 20821), fold 3 9, fold 4 3, folds 5 and 6 2 each.
2. *CV grouping.* Plant links are made only among the log 33 cells. Tray 1 D5, tray 4 B4 and tray 5 C2 are in log 61 (fold 1, 12 Nov) and also in folds 2, 5 and 6 on days 8 to 21 days earlier.
3. *Labels.* The 30 log 33 cells are corrected grow drafts: median IoU of draft against truth 0.958, 10 of 30 above 0.98, 3 drawn from scratch (A01, A02, A17). The phrase "no machine-made plant label of any kind" in the plan 2 design is softened to: no machine-made plant label except the 30 log 33 cells, which are corrected grow drafts.
4. *Test plants in training.* Some test plants appear in training on other days, from step 0's split: log 44.4 H04 and H08, and log 33 test tray 4 B1, 4 B2, 5 D5 and 3 A2 are log 61 plants (12 Nov).
5. *M1.* Mat readings against the callipers are 1.108, 1.063, 1.010 and 1.034 (10, 20, 40, 55 mm). The ring plan 2 adds is 0.84, 0.87, 0.66 and 0.84 mm wide on the grey backing and 0.27, 0.31, 0.10 and 0.47 mm on the mat, so the backing dominates the M1 failure (`results.md`, M1 section).
6. *T2.* Grow fails the same test (swing 1.04), so T2 on tray 7 does not separate plan 2 from grow.

## Plan 2 v1: forest retrained with Aaron's corrections, round 1 (development check)

*Written 2026-12-14 after Aaron's 30 corrected outlines came back and before any v1 forest was fitted. No test data is opened: not the exp 5 test outlines, log 24, log 44 or any test set.* Label: development check. Code `plan2/ingest_corr1.py`, `cv_v1.py`, `propose_r2.py`; results `runs/plan2/corr1_result.md`.

**What came back.** 30 corrected outlines of exp 5 training-day plants (2, 6, 7, 8, 9, 13 Dec; 5 per day), drawn on the round 1 crops: 28 started from a SAM 3 "plant" draft, 2 (cells 08 and 10) were drawn from scratch. They are human outlines, so they enter training as plant labels. The 28 drafts are machine-made, but Aaron's outline is what is used. Rasterised with the harness (`roi.py`, even-odd, pixel centre rule) and cross-checked on 3 cells against the second reader (`mask_rois.fill`): 0 differing pixels.

**Training sources of v1.** The 49 v0 sources plus 30 new sources, one per corrected window (2 cell sides, centred on the cell, as cut for Aaron). In a window: plant = inside the outline by at least 1 half-resolution px; background = outside by at least 1 px, not in the tag or paper exclusion, and not within 6 px of a leaf that is not this plant's (green core not within 8 px of the outline), labelled "in cell" inside any cell square and "other" elsewhere; edge band 4 px each side. Quotas as v0. Photos of 3, 4, 5, 10, 11, 12 Dec are not opened.

**Weighting.** Samples of a corrected window get weight W_CORR times their v0 weight (edge band EDGE_W, interior 1), W_CORR in {1, 3}: the corrections are a few windows against 49 sources, and they are the only human plant label from exp 5.

**Settings and cross-validation.** Forest as v0 (100 trees, `min_samples_leaf` 5, depth 16, seed 663). Grid: EDGE_W {4, 8}, W_CORR {1, 3}, THR {0.15, 0.2, 0.3, 0.4}, MIN_MM2 0.5 (v0 saw no difference between 0.5 and 1). The same six folds as v0 (fold i holds out one exp 5 day; fold 1 also log 61; folds 2 to 6 the log 33 cells). A corrected cell is held out with the fold of its day. Grouped by plant as well as day: when a fold holds out a corrected cell, every other corrected cell of the same tray and cell (the same plant on another day) is also left out of that fit. Items scored: the 86 v0 items by the v0 harness rule, and the 30 corrected cells on their window: prediction, pieces under MIN_MM2 dropped, pieces that touch the dashed cell square kept, IoU and area ratio against the outline. Selection rule as v0: highest mean IoU over the 116 items minus 5 times the exp 5 background false-positive share, ties within 0.005 broken by lower median |r - 1|. The corrected-cell items give the corrections a say in the choice; they are training days, not a test.

**Comparison to v0 on the same folds.** v0's frozen settings (EDGE_W 8, depth 16, THR 0.2, MIN_MM2 0.5) fitted without corrections on the same folds: the 86 items from `runs/plan2/cv_ext` (same code, same seed), the 30 corrected cells re-scored by the window rule above. Against v1-interim at the chosen settings.

**Round 2 cells (up to 20), chosen by v1-interim, before Aaron sees them.** Pool: cells of the same six training-day photos as round 1 (2 Dec 16:04, 6 to 9 and 13 Dec 10:04) that held a plug, with v1-interim plant of at least 200 px in the dashed square; never a test plant or reserve (tray and cell in `runs/step0/exp5_key.csv`), never 4, 5 or 11 Dec, never a cell of round 1 or the same tray and cell on another day. Uncertainty = share of pixels inside the dashed square whose forest probability lies in 0.3 to 0.7 (half-resolution, bilinear to full size). Taken in descending order of that share, at most 4 per day, at most 2 per tray and day, and not within 2 cell sides of a cell already taken on the same photo, until 20. This favours cells where the forest is divided, not cells that are merely large. Drafts as round 1 (Aaron's decision): SAM 3 "plant" where the v1-interim area is at least 25 mm2 (a placeholder cutoff, not a measurement), a blank crop below; a cell where SAM 3 finds nothing in the square is blank too.

**Limits.** 30 outlines from 6 days and 15 or so plants; the same plant on several days (8 D2, 25 B1 and others) counts as one plant in the grouping but appears in several folds' training otherwise. Exp 5 gray-green plants are still scarce. The drafts were SAM 3's, and a corrected draft leans toward its shape (median IoU draft to corrected 0.973, see `corr1_result.md`). Seconds per photo are media-server times.

**Plan 2 v1: round 1 results (14 Dec 2026; written after the fit, the method above is unchanged).** Draft to corrected IoU median 0.973 (22 of 28 above 0.95; 2 cells drawn from scratch). Grouped cross-validation, same six folds, chosen EDGE_W 8, W_CORR 3, THR 0.4: mean IoU over the 86 v0 items 0.811 to 0.856, over the 30 corrected cells 0.908 to 0.931, median abs(r - 1) 0.086 to 0.038 over all 116; at v0's THR 0.2 the corrections alone give 0.838 on the 86 (+0.027), the rest is the threshold. Round 2: 17 cells (pool 82; the day caps bind), all with SAM 3 drafts. Details `runs/plan2/corr1_result.md`.

## Plan 4 direct: SAM 3 text and SAM 2.1 with colour-model points (development check)

Written 2026-12-13 before any run and before any held-out set is scored. Code `experiments/663-segmentation-plans/plan4/`;
outputs `~/temp.nobackup/segmentation-plans/runs/plan4/`. Aaron asked for this test today. It is plan 4 used as a
**direct segmenter**: no drafts, no corrections, no teacher. Exp 5 is not scored today (its outlines have not come back); no
exp 5 photo of 3, 4, 5, 10, 11 or 12 Dec is opened.

**Question.** Do SAM 3 text prompts, or SAM 2.1 large prompted by plan 1's colour models, find the plant pixels better than
grow from leaf cores, plan 1, plan 2 v0 and plan 3, on the sets scored in step 0? Past tests (log 24.5, log 44 step 1) all
prompted SAM from grow's cores or the green threshold and shrank the tiles; here nothing is seeded from grow, from the green
threshold, or from any draft, and the tiles are at the photo's own scale.

**Generators.** Both run per tray tile, not per cell, in fp16 autocast, on the RTX 2060 SUPER (8 GB), in separate processes
(SAM 3 5.2 GB and SAM 2.1 large 2.5 GB do not fit together with working memory).
- **A, SAM 3** (`sam3.pt`), text prompt `plant`, and `leaf` as a variant. Every instance mask with detection score of at least
  0.3 is kept and a score cut-off is chosen afterwards (training items only).
- **B, SAM 2.1 large**. Positive points from plan 1's frozen plant model: pixels whose plant log density exceeds the background
  log density by more than ln 99 (posterior above 0.99 with equal priors), inside the tray outline, outside the tag and white
  paper exclusions, in 8-connected pieces of at least 0.5 mm2 (plan 1's frozen minimum). One prompt per piece: the point(s)
  at the deepest pixels of the piece (the distance-transform peak, further points by farthest-first sampling inside the piece),
  and negative points drawn (seeded, 663) from pixels the background models call background by the same ln 99 margin, 12 to 60
  px outside the piece. The background models are plan 1's mixtures for mat, plastic, soil, table (key `exp18` for production
  photos, `devother` for development photos; `exp5` is not used today). One mask per prompt (single-mask output).
  Plan 1's grow cores are **not** used (plan 1's `core` seeds are left out; only its LUT posterior is used). Plan 1's models
  were fitted on log 33 training cells and log 61, so on those training items B's points come from a model that has seen them:
  the training view of B is optimistic, and says so wherever it is quoted.

**Tiling.** Tiles are square windows of T native photo pixels covering the tray's outline box widened by half a cell each way,
overlap 128 px, shifted to lie inside the photo. Scale s = 1 shows a tile at native pixels (T = 1024); s = 2 shows
512-pixel windows enlarged 2x (small plants). s is a setting. Masks are brought back to photo pixels and joined by union.

**Filters (both), applied per instance mask, then to the union.**
1. Score cut-off `smin`: SAM 3 detection score; SAM 2.1 predicted IoU.
2. Mostly background: drop an instance when more than `fbg` of its pixels (inside the tray, outside the exclusions) have
   plan 1's background log density above its plant log density.
3. Spanning more than about 2 cells: drop an instance whose bounding box (as the tile shows it) is longer than `span` times the
   tray's cell side, either way. PLANS says about 2; `span` is 2 or 3.
4. Yellow and brown: remove pixels with HSV hue below `hy` degrees (and saturation above 0.20), `hy` = 0 (no filter) or a
   value from 45 to 75. Yellow leaves are not plant (decision of 2026-11-10; log 33 rule).
5. Finally the union is cut to the tray outline and the tag and white-paper exclusions are removed, as the other methods do.
Pixels are then given to cells by the harness's own rules (the cell rule of log 61 for cell references, the crop rule for
crop references), so grow and SAM are counted alike.

**What is tuned, on which items (training only).** The 56 log 61 blind crops (cell rule, 2 photos of 12 Nov) and the log 33
training cells of the production rig that are **not accepted grow drafts** (crop rule; the accepted drafts lean to grow and are
left out). Nothing else is used: no test set, no steadiness photo, no exp 5 photo. Settings: scale s (1, 2), prompt (`plant` or
`leaf`; for A), points per piece 1 or 3 and negatives 0, 4 or 8 (B), then `smin`, `fbg`, `span`, `hy` one at a time in two passes
(coordinate descent from `smin` 0.5 / 0.5, `fbg` 0.5, `span` 2, `hy` 0). Objective: mean IoU over the training items
(log 61 by the cell rule, log 33 by the crop rule); ties within 0.005 go to the lower median abs(r - 1). A and B are tuned apart.
`plant` and `leaf` are tuned as separate A variants and both are scored once. The settings are frozen and committed before any
test set is touched.

**Scored once on** log 24 (15 potato outlines), log 44.4 (8 cells), log 24.4 (green squares on gray backing and on mats), log 36
(tray 4 and 5 step when mats were laid), log 33 test cells (reported apart: agreement with grow drafts, not accuracy; A28 is a
false positive) and steadiness (log 38.1 one-minute change by band and the daily swing, exp 18, 13 Nov), with the step 0 harness
(`harness/`, commit recorded in each output). Only trays that an item or a measurement uses are segmented (the cell rule is per
tray, so this does not change any figure); the steadiness sets run all seven trays. Seconds per photo (method call only,
serial, media-server) and peak GPU memory are recorded for the run.

**Pass criteria** (those of plans 1 and 2 that can be judged now, plus PLANS plan 4's own). Judged: **L0** log 24 mean IoU not
below 0.86 (PLANS plan 4) and, as in plan 2, **L1** at least 0.87 and **L2** median r 0.95 to 1.05; **M1** 24.4 squares: mat
against backing within +-5% for every size; **M2** log 36 step within +-3% for tray 4 and 5; **N1/N2** log 24 and log 44.4
median abs(r - 1) at most grow's + 0.01 and mean IoU at least grow's - 0.005; **T1** every one-minute band with n at least
30 has RMS at most 1.10 x grow's; **T2** daily swing at least 1.10 and the hour of the maximum within 2 h of grow's, trays 1 to 7.
Compared with grow, plans 1 to 3 and plan 2 v0 per set (their frozen scored results, not rerun). **Not judged today:** exp 5
criteria (G1 to G3, E1, B1) and the exp 5 5-minute change.

**Limits.** Small n: log 24 has 15 items on one photo, log 44.4 8, log 33 test 17 (grow drafts). The training set is two
photos of exp 18 (log 61) and about a dozen production photos (log 33), so tuning may not hold on other days. Training
and held-out plants overlap in a few cases (log 44.4 H04 and H08 and log 33 test tray 4 B1, 4 B2, 5 D5, 3 A2 are log 61 plants on
12 Nov, step 0's split). B uses plan 1's models, which were fitted on the same training items. SAM weights are frozen as
downloaded (SAM 2.1 large, `sam3.pt` of 2026-11-20); no fine-tuning. Media-server time on a GPU, not a Pi time: neither model runs
on the Pi 5 with 4 GB. Results are development checks.

**Settings chosen on training items, frozen before any test set is scored (2026-12-13).** 66 training items (56 log 61 plus
10 log 33 production training cells that are not accepted drafts, on 10 photos, 17 tray readings). The B grid was extended once on
training data, as plan 1's was, because the first grid's best (3 positive points, 8 negatives) lay at its edge; the extended
grid's best (3 positive, 12 negative points) is again at its edge and was not extended further. Tuning logs are in
`plan4/frozen/tuning_*_log.csv`; instance caches in `runs/plan4/tune/`.

| Generator | Frozen setting | Training mean IoU | Training median abs(r - 1) |
|---|---|---|---|
| A, `plant` | scale 2, smin 0.7, fbg 0.5, span 2, hy 0 | 0.838 | 0.106 |
| A, `leaf` (tuned apart) | scale 2, smin 0.3, fbg 0.7, span 2, hy 0 | 0.838 | 0.054 |
| B | scale 2, 3 positive and 12 negative points per piece, smin 0.6, fbg 0.5, span 2, hy 0 | 0.849 | 0.106 |

The yellow-brown filter (`hy`) was left off by every descent (no hue cut-off raised training IoU). A scale 1 and scale 2 were a tie
on IoU (0.839 against 0.838) and the declared tie rule picked scale 2 (lower median abs(r - 1)), which costs about four times
the GPU time (26 s against 7 s per tray-photo for SAM 3). Because of that cost the steadiness set is run in full for B and on a
subset for A (stated with the results). Plan 1's models were fitted on the same training items, so B's training figure is
optimistic.

**Results, 2026-12-13 to 14 (scored once, frozen settings above; `runs/plan4/results.md`, picture
http://media-server:8001/663-segmentation-plans/plan4.png, worst-item sheets `plan4/worst_*.jpg`).** Median r / mean IoU, human
floor IoU 0.915, area about 4% per outline:

| Set | A `plant` | A `leaf` | B | grow | plan 2 v0 |
|---|---|---|---|---|---|
| log 24 potato (15) | 0.881 / 0.862 | 0.801 / 0.806 | 0.885 / 0.791 | 0.941 / 0.874 | 0.974 / 0.891 |
| log 44.4 cells (8) | 0.985 / 0.532 (3 dropped) | 1.117 / 0.698 (1 dropped) | 1.277 / 0.735 | 1.388 / 0.727 | 1.415 / 0.718 |
| log 33 test (17; agreement with grow drafts, not accuracy) | 0.908 / 0.671 | 0.879 / 0.734 | 0.917 / 0.771 | 1.000 / 0.958 | 1.079 / 0.858 |

Criteria: L0 (log 24 IoU at least 0.86) passes for A `plant` only (0.862); L1 and L2 fail for all three; N1 fails for all
three; N2 passes for B only (median abs(r - 1) 0.277 against grow's 0.388, IoU 0.735 against 0.727), A fails (3 of 8 cells
dropped whole); T1 fails (RMS per one-minute band 2 to 6 times grow's: B 13 to 36 mm2 in the 50 to 1000 mm2 bands against grow's 4;
A `plant` 17.8 in 100 to 200 mm2 on 11 pairs); T2 for B: 6 of 7 trays within the window (tray 7 as grow, 1.05 against 1.04; tray 5's maximum at hour
17 against grow's 16 is inside 2 h); A not run. M1: B passes (24.4 mat against backing -0.4, 0.0, +2.7, -4.2% for 10, 20, 40, 55 mm; grow -23.5 to -2.6),
the only method of the study to do so, but its areas are 0.93 to 1.05 of the calliper area; A cannot be judged (finds none of the 12 squares,
a printed square is not a plant to SAM 3). M2 fails for both: log 36 step B +13.3% and +14.2% (grow -22.6, -21.9; plan 2 +2.3, +6.6),
A +14.1% and +16.3% (`plant`), +9.6% and +9.4% (`leaf`). Plan 4 direct passes neither as a plan nor beats plan 2 v0 on log 24 (0.891).
Seconds per photo, media-server GPU: B 30 s for a 7-tray photo (3.4 s for one tray; peak 1.9 GB), A about 26 to 30 s per tray at scale 2
(181 s for 7 trays; peak 5.2 GB). Neither runs on the Pi 5 with 4 GB.

**Correction, 2026-12-14 (independent review of the plan 4 results, Opus; `runs/plan4/review.md`).** The review re-ran the frozen masks and reproduced every figure above to 4 decimals. Verdict: A and B fail on the sets judged now, and this is not a bug. B is closed on T1 (one-minute RMS 4 times grow's), whatever exp 5 shows. Exp 5 decides only whether A (SAM 3 `plant`) beats plan 2 v0 by 0.03 IoU or more on the gray-green group. SAM masks are not useful as correction drafts for plan 2. The write-up points (span filter at scale 2, M1 caveat, the 3 dropped cells in A's log 44.4 median, N2 overlap with training, the origin of B's points) are in `runs/plan4/results.md`. This note is the only change to the text above.

Failure modes seen (looked at, not tested for cause): A under-covers, so masks sit inside Aaron's outline (log 24 r 0.88, the edge ring
is missing) and A drops whole small seedlings (log 44.4 H03, H05, H07: r 0), the same seedlings plan 1 and grow find. B over-calls small plants (log 44.4 production normal small
plant r 2.99, IoU 0.33) and on log 24 misses green-gray leaf parts that the plant model calls background (t6_p3 IoU 0.38, t3_p3 0.48); on steadiness
B's masks change by 4 times grow's RMS between one-minute photos (SAM masks flicker and the points move with the model's pixel
posteriors). No filter helped on training: the hue (yellow and brown) cut-off was left off by every descent. Limits as stated before the run, plus: steadiness A on 12 photos only; A at scale 2 was
a tie with scale 1 on training (0.838 against 0.839) and was chosen by the declared tie rule; the training figures of B are optimistic.

## Exp 5 scoring: the method, written before any method is run on the test photos (development check)

Written 2026-12-14, after Aaron's 20 outlines came back and before any frozen method has been run on
the exp 5 test photos (4, 5 and 11 Dec, 10:04 UTC: captures 27706, 27994, 29722). No setting is
changed, fitted or chosen on these photos.

**Items.** The 20 outlines (`returned/output/rois/plant01` to `plant20`, ImageJ polygon and composite
ROIs, drawn from scratch on the crops by rule R1 to R15 of #352 as changed for #663, one pass). Check done
before scoring: each ROI is read with `roifile` and filled by pixel centre with even-odd holes; the pixel
count equals ImageJ's own Area (`results.csv`) to within 14 px on every plant (largest 14 px of 43829, plant 19; 17
of 20 exact), and the 20 overlays were looked at. The crop is the item's window (scale 1, offsets from
`exp5_key.csv`). Plant 17 was rescued after an ImageJ problem and is used as returned.
Crop groups are the pre-draw groups of the key: gray-green 10 items (7 distinct plants: plants 01, 05, 13 on 5 Dec are the
same plants as 15, 09, 19 on 11 Dec, by tray and cell in the key), grass 4, green 6.
Background: soil (4 and 5 Dec) 11 items, mat (11 Dec) 9 items.

**Methods, frozen as in their results files.** grow-from-cores (app as is); blue margin 20; rule A;
plan 1 (TAU -2, MIN_SEED 0.5, colour model key `exp5`); plan 3 (`p3`, the exp 5 weights);
plan 2 v0 (`runs/plan2/models/p2_v0.joblib`, thr 0.2, min 0.5 mm2, one model for all photos); SAM 3
text `plant` (plan 4 family A, frozen_A.json) and SAM 3 `leaf` for the record; SAM 2.1 with colour
points (family B, frozen_B.json; closed on steadiness, scored for the record). Plan 4 reads the plan 1
colour model: key `exp5` is used (the same rig and tray plastic; `devother` is exp 3 and 4). Each method
is run once per photo on the full photo with the harness Method interface. SAM runs only the trays that
hold a test item (as `score_p4.py`).

**Geometry.** Trays and cells are the rig's stored readings of the three photos
(`exp5_geometry_testdays.json`, read only query of the development copy of exp 5). The stored readings
carry no area, so mm2 per px is a flat 0.0418 (291 px per 59.5 mm, the cell opening, as plan 3's flat
scale). The tray tags are found again with `detect_tags` on the photo (the stored tag search is not in the
query). This scale enters only through the minimum-piece rules (1.0 mm2 and 0.5 mm2, about 24 and 12 px).

**Scores.** The harness as is: cell rule, window clipped, `r = M/O`, IoU, missed, extra, dropped (the
cell rule is rebuilt and asserted equal to `measure_cells` for every cell). Per method: every plant, the
three crop groups, the two backgrounds, and all 20. Median r, median |r - 1|, mean and median IoU, dropped.
Human floor for comparison, not a target: IoU 0.915, area about 4% per outline (potato on soil, log 24
and log 61; other crops may differ). Seconds per photo for each method (media-server, not a Pi time; SAM per
tray as well).

**What is judged, as written in PLANS.md before the outlines existed.**
- Plan 1 (G1 to G3), gray-green items only: no plant dropped whole (dropped = 0); median r from 0.90 to
  1.10; mean IoU >= 0.85 (median IoU reported beside it).
- Plan 2 (E1, B1): items not in group grass (16): median |r - 1| <= 0.10 and <= half of grow's median
  |r - 1| on the same items. B1: plan 2 v0's median |r - 1| is lower than both plan 1's and plan 3's on at
  least one of gray-green and green (grass reported only).
- SAM 3 `plant` (plan 4 role 2, the part exp 5 can judge): mean IoU over the 20 >= the best mean IoU of
  plans 1, 2 v0 and 3 on the 20, plus 0.03; no crop group's mean IoU lower than the same best plan's on
  that group by more than 0.02; and mean IoU on gray-green >= plan 2 v0's plus 0.03. (log 24 >= 0.86 is
  judged elsewhere.) SAM 2.1 is closed on steadiness whatever this shows.
A criterion with no unambiguous reading is reported as "cannot judge" with the numbers.

**What this does not cover.** One person's outlines (human floor from potato only); 20 items, 7
distinct gray-green plants (plants drawn on two days are not independent; three gray-green items are the
same plant as three others on soil, 5 Dec, against mat, 11 Dec); 3 photos; no 12 Dec plant; the
outlines exclude yellow and brown tissue (R10) and the rig has no such rule, so a method that counts dying
leaf scores as over-calling; the tray scale is flat, not measured.

## Exp 5 results: the four judged plans (development check)

Scored once on 2026-12-14 with the method above (commit 3232685), code in `exp5/`, raw data in `runs/exp5/`. Figures: `scratch/663-segmentation-plans/exp5.png`. Full tables in `runs/exp5/results.md`; the main ones follow.

Outline check: roifile raster equals ImageJ's Area on every plant to within 14 px (17 of 20 exact; plant 19 is 14 px of 43829 smaller). The harness's own ROI reader gave 43339 px for plant 12 against ImageJ's 41810 when this was scored, so the roifile raster was used for all 20 (the scores are unchanged). Cause, found in the review: `score.raster_parts` let a negative column index wrap (the plant 12 outline runs left of the window), flipping rows 166, 167, 168 and 298. Fixed afterwards by clamping both ends; plant 12 now rasterises to 41810 px (1 px from the roifile raster, within the 14 px of the others) and the 56 outlines of log 61 are unchanged. Harness-vs-roifile differences after the fix: 05:2, 07:1, 12:1, 13:3, 15:4, 18:1, 19:5 px.

### Per group: median r / mean IoU (dropped whole in brackets)

| Method | all 20 | gray-green | grass | green | soil (4, 5 Dec) | mat (11 Dec) | not grass (16) |
|---|---|---|---|---|---|---|---|
| grow-from-cores | 0.82 / 0.682 (1) | 0.80 / 0.689 | 0.53 / 0.406 (1) | 1.02 / 0.854 | 1.00 / 0.792 | 0.57 / 0.548 (1) | 0.97 / 0.751 |
| blue margin 20 | 0.97 / 0.746 (1) | 0.97 / 0.806 | 0.59 / 0.415 (1) | 1.06 / 0.866 | 1.01 / 0.800 | 0.97 / 0.679 (1) | 1.00 / 0.828 |
| rule A | 0.68 / 0.675 (1) | 0.68 / 0.692 | 0.42 / 0.327 (1) | 0.99 / 0.879 | 0.89 / 0.751 | 0.64 / 0.583 (1) | 0.93 / 0.762 |
| plan 1 | 0.90 / 0.732 (1) | 0.90 / 0.776 | 0.54 / 0.390 (1) | 1.00 / 0.886 | 0.89 / 0.792 | 0.90 / 0.659 (1) | 0.94 / 0.818 |
| plan 3 | 0.94 / 0.684 | 0.95 / 0.716 | 0.54 / 0.401 | 1.04 / 0.820 | 1.02 / 0.786 | 0.60 / 0.560 | 0.99 / 0.755 |
| plan 2 v0 | 0.90 / 0.724 | 0.90 / 0.749 | 0.61 / 0.434 | 1.06 / 0.875 | 0.99 / 0.806 | 0.84 / 0.623 | 0.98 / 0.796 |
| SAM 3 plant | 0.98 / 0.761 (1) | 0.97 / 0.811 | 0.46 / 0.372 (1) | 1.01 / 0.938 | 0.97 / 0.796 | 0.98 / 0.719 (1) | 0.99 / 0.858 |
| SAM 3 leaf | 0.85 / 0.720 (1) | 0.85 / 0.761 | 0.49 / 0.381 (1) | 0.97 / 0.880 | 0.90 / 0.794 | 0.67 / 0.631 (1) | 0.94 / 0.805 |
| SAM 2.1 + colour points | 0.75 / 0.665 | 0.75 / 0.654 | 0.57 / 0.409 | 0.99 / 0.853 | 0.83 / 0.768 | 0.58 / 0.539 | 0.83 / 0.729 |

### Median |r - 1| and median IoU

| Method | all 20 | gray-green | grass | green | soil (4, 5 Dec) | mat (11 Dec) | not grass (16) |
|---|---|---|---|---|---|---|---|
| grow-from-cores | 0.218 / 0.720 | 0.198 / 0.720 | 0.471 / 0.494 | 0.064 / 0.931 | 0.162 / 0.800 | 0.435 / 0.562 | 0.116 / 0.789 |
| blue margin 20 | 0.092 / 0.836 | 0.072 / 0.872 | 0.410 / 0.502 | 0.067 / 0.927 | 0.105 / 0.823 | 0.064 / 0.849 | 0.067 / 0.901 |
| rule A | 0.317 / 0.632 | 0.318 / 0.632 | 0.578 / 0.363 | 0.055 / 0.925 | 0.112 / 0.852 | 0.362 / 0.602 | 0.093 / 0.783 |
| plan 1 | 0.114 / 0.814 | 0.104 / 0.814 | 0.465 / 0.479 | 0.030 / 0.936 | 0.117 / 0.869 | 0.097 / 0.655 | 0.086 / 0.876 |
| plan 3 | 0.162 / 0.738 | 0.079 / 0.756 | 0.457 / 0.492 | 0.108 / 0.893 | 0.097 / 0.833 | 0.396 / 0.581 | 0.080 / 0.796 |
| plan 2 v0 | 0.160 / 0.781 | 0.109 / 0.781 | 0.393 / 0.533 | 0.074 / 0.924 | 0.160 / 0.811 | 0.160 / 0.661 | 0.074 / 0.852 |
| SAM 3 plant | 0.044 / 0.910 | 0.044 / 0.912 | 0.537 / 0.432 | 0.014 / 0.942 | 0.067 / 0.924 | 0.038 / 0.892 | 0.027 / 0.921 |
| SAM 3 leaf | 0.146 / 0.836 | 0.146 / 0.836 | 0.511 / 0.460 | 0.035 / 0.925 | 0.097 / 0.893 | 0.332 / 0.623 | 0.065 / 0.896 |
| SAM 2.1 + colour points | 0.250 / 0.657 | 0.250 / 0.657 | 0.425 / 0.517 | 0.076 / 0.911 | 0.170 / 0.793 | 0.422 / 0.545 | 0.175 / 0.792 |

### Per plant: r / IoU

| Plant | crop | day, tray, cell | grow-from-cores | blue margin 20 | rule A | plan 1 | plan 3 | plan 2 v0 | SAM 3 plant | SAM 3 leaf | SAM 2.1 + colour points |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | gray-green (soil) | 12-05, T12 A3 | 0.62 / 0.59 | 0.64 / 0.59 | 0.56 / 0.55 | 0.59 / 0.58 | 0.94 / 0.83 | 0.64 / 0.61 | 0.97 / 0.95 | 0.60 / 0.59 | 0.60 / 0.60 |
| 03 | gray-green (mat) | 12-11, T12 D3 | 1.02 / 0.57 | 1.13 / 0.56 | 0.99 / 0.65 | 0.93 / 0.62 | 1.03 / 0.58 | 0.97 / 0.63 | 1.07 / 0.55 | 0.53 / 0.49 | 0.82 / 0.66 |
| 05 | gray-green (soil) | 12-05, T8 C1 | 0.84 / 0.78 | 0.90 / 0.82 | 0.73 / 0.71 | 0.78 / 0.76 | 0.81 / 0.72 | 0.78 / 0.72 | 0.85 / 0.81 | 0.80 / 0.78 | 0.83 / 0.79 |
| 07 | gray-green (soil) | 12-04, T8 C3 | 0.77 / 0.68 | 0.77 / 0.68 | 0.52 / 0.51 | 0.66 / 0.65 | 0.96 / 0.75 | 0.84 / 0.77 | 0.28 / 0.26 | 0.66 / 0.63 | 0.55 / 0.53 |
| 09 | gray-green (mat) | 12-11, T8 C1 | 0.44 / 0.44 | 0.97 / 0.89 | 0.57 / 0.55 | 0.96 / 0.89 | 0.49 / 0.48 | 0.32 / 0.31 | 0.96 / 0.91 | 0.59 / 0.56 | 0.31 / 0.30 |
| 11 | gray-green (soil) | 12-04, T8 A3 | 1.00 / 0.91 | 1.01 / 0.91 | 1.00 / 0.95 | 0.96 / 0.92 | 1.02 / 0.89 | 0.99 / 0.92 | 0.93 / 0.92 | 0.90 / 0.89 | 0.80 / 0.79 |
| 13 | gray-green (soil) | 12-05, T8 B4 | 1.01 / 0.91 | 1.04 / 0.92 | 0.89 / 0.85 | 0.89 / 0.87 | 1.05 / 0.90 | 1.00 / 0.91 | 0.99 / 0.93 | 0.94 / 0.91 | 0.93 / 0.90 |
| 15 | gray-green (mat) | 12-11, T12 A3 | 0.77 / 0.76 | 0.98 / 0.91 | 0.64 / 0.62 | 0.67 / 0.66 | 0.77 / 0.76 | 0.98 / 0.89 | 0.98 / 0.92 | 0.98 / 0.93 | 0.70 / 0.65 |
| 17 | gray-green (soil) | 12-04, T8 C5 | 1.07 / 0.93 | 1.08 / 0.92 | 1.01 / 0.95 | 1.00 / 0.95 | 1.10 / 0.90 | 1.06 / 0.94 | 1.00 / 0.97 | 0.96 / 0.93 | 0.96 / 0.93 |
| 19 | gray-green (mat) | 12-11, T8 B4 | 0.32 / 0.32 | 0.94 / 0.85 | 0.61 / 0.58 | 0.90 / 0.87 | 0.34 / 0.34 | 0.84 / 0.80 | 0.95 / 0.89 | 0.93 / 0.89 | 0.40 / 0.39 |
| 06 | grass (soil) | 12-04, T11 D1 | 0.80 / 0.63 | 0.83 / 0.62 | 0.41 / 0.35 | 0.66 / 0.58 | 0.83 / 0.62 | 0.83 / 0.67 | 0.67 / 0.62 | 0.63 / 0.59 | 0.65 / 0.60 |
| 12 | grass (soil) | 12-04, T11 A5 | 0.65 / 0.61 | 0.74 / 0.65 | 0.62 / 0.58 | 0.64 / 0.60 | 0.67 / 0.60 | 0.73 / 0.66 | 0.49 / 0.47 | 0.63 / 0.60 | 0.60 / 0.59 |
| 18 | grass (mat) | 12-11, T11 A4 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.01 / 0.00 | 0.44 / 0.40 | 0.35 / 0.33 | 0.00 / 0.00 |
| 20 | grass (mat) | 12-11, T11 B2 | 0.40 / 0.38 | 0.44 / 0.38 | 0.43 / 0.37 | 0.43 / 0.38 | 0.41 / 0.38 | 0.48 / 0.41 | 0.00 / 0.00 | 0.00 / 0.00 | 0.55 / 0.45 |
| 02 | green (soil) | 12-04, T12 A5 | 1.03 / 0.95 | 1.05 / 0.95 | 1.00 / 0.97 | 1.00 / 0.97 | 1.06 / 0.92 | 1.05 / 0.95 | 0.99 / 0.97 | 0.97 / 0.96 | 0.98 / 0.96 |
| 04 | green (mat) | 12-11, T9 D3 | 0.94 / 0.94 | 0.99 / 0.97 | 0.98 / 0.95 | 1.00 / 0.98 | 0.95 / 0.94 | 1.01 / 0.98 | 1.00 / 0.98 | 0.96 / 0.95 | 1.08 / 0.91 |
| 08 | green (mat) | 12-11, T9 A3 | 0.57 / 0.56 | 0.65 / 0.62 | 0.64 / 0.60 | 0.64 / 0.61 | 0.60 / 0.60 | 0.72 / 0.66 | 0.99 / 0.87 | 0.67 / 0.62 | 0.58 / 0.55 |
| 10 | green (soil) | 12-04, T25 B5 | 1.07 / 0.92 | 1.07 / 0.92 | 0.96 / 0.93 | 0.98 / 0.94 | 1.15 / 0.86 | 1.07 / 0.92 | 1.03 / 0.94 | 1.00 / 0.94 | 0.92 / 0.85 |
| 14 | green (mat) | 12-11, T9 D5 | 1.00 / 0.95 | 1.06 / 0.93 | 1.07 / 0.92 | 1.04 / 0.93 | 1.02 / 0.95 | 1.07 / 0.93 | 1.02 / 0.94 | 0.96 / 0.90 | 1.00 / 0.93 |
| 16 | green (soil) | 12-04, T51 A4 | 1.25 / 0.80 | 1.25 / 0.80 | 1.07 / 0.90 | 1.12 / 0.88 | 1.56 / 0.64 | 1.23 / 0.81 | 1.07 / 0.91 | 1.04 / 0.91 | 1.07 / 0.91 |

### Supplementary, not the scored rule: crop rule (every mask pixel inside the window counts, any cell)

Added because plants 18 and 20 (grass) score 0 under the cell rule for most methods: a blade that crosses cells is given to the cell holding most of its pixels. Neighbours' leaves lying in the window also count, so this over-states r. Mean IoU / median r (SAM rows corrected after the review: the crop-rule rows were written once per item on the photo, not once per item, which weighted the means toward the 11 Dec items; the CPU rows were right):

| Method | all 20 | gray-green | grass | green | plant 18 IoU | plant 20 IoU |
|---|---|---|---|---|---|---|
| grow-from-cores | 0.703 / 0.97 | 0.664 / 1.00 | 0.623 / 0.76 | 0.822 / 1.02 | 0.64 | 0.56 |
| blue margin 20 | 0.742 / 1.05 | 0.736 / 1.09 | 0.622 / 0.79 | 0.834 / 1.06 | 0.65 | 0.56 |
| rule A | 0.719 / 1.00 | 0.692 / 1.01 | 0.599 / 0.82 | 0.842 / 0.99 | 0.63 | 0.54 |
| plan 1 | 0.739 / 0.97 | 0.733 / 0.98 | 0.589 / 0.65 | 0.849 / 1.00 | 0.61 | 0.56 |
| plan 3 | 0.691 / 0.97 | 0.662 / 1.01 | 0.627 / 0.78 | 0.782 / 1.04 | 0.66 | 0.57 |
| plan 2 v0 | 0.753 / 1.00 | 0.741 / 1.03 | 0.649 / 0.78 | 0.842 / 1.06 | 0.66 | 0.61 |
| SAM 3 plant | 0.706 / 1.00 | 0.723 / 1.04 | 0.372 / 0.46 | 0.899 / 1.01 | 0.40 | 0.00 |
| SAM 3 leaf | 0.756 / 0.96 | 0.750 / 0.97 | 0.639 / 0.77 | 0.844 / 0.97 | 0.64 | 0.71 |
| SAM 2.1 + colour points | 0.703 / 0.93 | 0.689 / 0.95 | 0.617 / 0.72 | 0.783 / 0.99 | 0.61 | 0.66 |

### Verdicts as written in PLANS.md

| Criterion | Verdict | Numbers |
|---|---|---|
| Plan 1 (gray-green, 10 items) | fail | dropped 0 (ok); median r 0.896 (0.90 to 1.10: fail); mean IoU 0.776 (>= 0.85: fail), median IoU 0.814 |
| Plan 2 v0 E1 (not grass, 16) | fail | median |r-1| 0.074 (<= 0.10: ok); grow-from-cores 0.116, half is 0.058 (fail) |
| Plan 2 v0 B1 (beats plans 1 and 3 on gray-green or green) | fail | gray-green: plan 2 0.109, plan 1 0.104, plan 3 0.079; green: plan 2 0.074, plan 1 0.030, plan 3 0.108 |
| SAM 3 plant (role 2) | fail | best of plans 1 to 3 on all 20: plan 1 0.732; SAM 3 0.761 (need +0.03: fail); group differences against that plan gray-green +0.035, grass -0.018, green +0.051 (none below -0.02: ok); gray-green against plan 2 v0 +0.062 (need +0.03: ok) |

### Seconds per exp 5 photo (media-server; one run each, not a Pi time)

| Method | 4 Dec (27706) | 5 Dec (27994) | 11 Dec (29722) | mean |
|---|---|---|---|---|
| grow-from-cores (all trays of the photo) | 0.3 (6 trays) | 0.2 (5 trays) | 0.1 (4 trays) | 0.2 |
| blue margin 20 (all trays of the photo) | 0.3 (6 trays) | 0.2 (5 trays) | 0.2 (4 trays) | 0.2 |
| rule A (all trays of the photo) | 0.3 (6 trays) | 0.2 (5 trays) | 0.2 (4 trays) | 0.2 |
| plan 1 (all trays of the photo) | 2.7 (6 trays) | 2.6 (5 trays) | 1.9 (4 trays) | 2.4 |
| plan 3 (all trays of the photo) | 1.1 (6 trays) | 0.9 (5 trays) | 0.7 (4 trays) | 0.9 |
| plan 2 v0 (all trays of the photo) | 5.9 (6 trays) | 4.8 (5 trays) | 3.9 (4 trays) | 4.9 |
| SAM 3 plant and leaf (one pass) (trays holding test items) | 137.4 (5 trays) | 48.2 (2 trays) | 100.6 (4 trays) | 95.4 |
| SAM 2.1 + colour points (trays holding test items) | 24.7 (5 trays) | 10.5 (2 trays) | 22.0 (4 trays) | 19.1 |

Best method by mean IoU on all 20: SAM 3 plant (0.761).

Worst: plant 20 (grass, 2026-12-11, tray 11 B2): r 0.00, IoU 0.00; picture `scratch/663-segmentation-plans/exp5/worst_plant20_p4A_plant.jpg`
Worst: plant 07 (gray-green, 2026-12-04, tray 8 C3): r 0.28, IoU 0.26; picture `scratch/663-segmentation-plans/exp5/worst_plant07_p4A_plant.jpg`
Worst: plant 18 (grass, 2026-12-11, tray 11 A4): r 0.44, IoU 0.40; picture `scratch/663-segmentation-plans/exp5/worst_plant18_p4A_plant.jpg`
### Reading the numbers

- Verdicts: plan 1 fails (gray-green median r 0.896, just under 0.90; mean IoU 0.776 against 0.85; none dropped). Plan 2 v0 fails E1 (median |r-1| 0.074 passes the 10% limit, but is not at most half of grow's 0.116) and B1 (plan 3 is lower on gray-green, plan 1 on green). SAM 3 `plant` fails role 2 by 0.001 IoU: mean IoU 0.761 against plan 1's 0.732 (+0.029, needs +0.030); its group margins (grass -0.018) and the +0.062 over plan 2 v0 on gray-green pass. The 0.001 is inside noise for 20 items: paired per plant, SAM 3 `plant` minus plan 1 is +0.029 IoU, SE 0.044, 95% bootstrap interval over plants -0.056 to +0.113 (the 0.001 shortfall is about 2% of one SE; 20 plants cannot tell +0.029 from +0.030 or from 0). It is a fail as written, not a clear one. SAM 2.1 is closed already (mean IoU 0.665, lowest).
- No method reaches the human floor (IoU 0.915) as a mean; SAM 3 `plant` has a median IoU of 0.910 on all 20 and 0.912 on gray-green, but the mean is pulled down by whole-plant failures (plant 7 IoU 0.26, plant 20 and 18 grass).
- Where methods differ: gray-green on mats (plants 9, 15, 19): grow, plan 3 and SAM 2.1 under-call to r 0.3 to 0.5; blue margin 20, plan 1 (on 9 and 19) and SAM 3 `plant` get IoU 0.85 to 0.92. Soil gray-green plants 1 and 7 are under-called by every method but plan 3 (plant 1) or SAM 3 (plant 1 only).
- Grass is hard for every method (best mean IoU 0.434, plan 2 v0). Plants 18 and 20 are long blades crossing cells: under the cell rule the blade piece is given to the cell holding most of its pixels, so plant 18 scores IoU 0.00 for seven methods (grow, blue margin 20, rule A, plan 1, plan 3, plan 2 v0 and SAM 2.1; four drop it whole, three keep a few pixels). Plant 20 is 0 for SAM 3 `leaf` through the cell rule's attribution (crop-rule IoU 0.71), but SAM 3 `plant` also scores 0.00 on it under the crop rule: it finds nothing there, so that miss is not a cell-rule effect. The crop-rule table above shows the masks do find the grass (IoU 0.55 to 0.66); this is the cell rule's attribution and a segmentation limit together, not a missing mask. Crop-rule grass IoU is 0.37 for SAM 3 `plant`, so it is not a clean substitute either. Under the crop rule SAM 3 `plant` fails role 2 by more: 0.706 on all 20 against the best plan (plan 2 v0, 0.753), which would need 0.783, and its grass group is -0.277 against that plan, beyond the -0.02 limit. No verdict changes under either rule.
- Outlines: all 20 readable and in place (overlay `scratch/663-segmentation-plans/exp5-outlines.jpg`). Odd: plant 3 has a 1-pixel speck piece outside the main plant; plant 3 and plant 13 are small pieces next to a neighbour's leaf; plant 18's outline runs to the picture edge and over neighbouring cells' space (R6). Plant 17 (rescued) reads normally: area 44462 equals ImageJ's. The harness's own ROI reader gives 43339 px for plant 12 against ImageJ's 41810 (a 3.6% fault, traced to `score.raster_parts`, not `ROI.polys`: a negative column index wrapped when the outline ran left of the window; fixed afterwards by clamping, plant 12 now 41810 px), so this scoring used the roifile raster; the harness reader was wrong by 0 to 5 px on the other 19. No earlier set is affected: none of log 61's 56 outlines has a vertex left of x = 0 (rasters identical before and after the fix), log 24 asserts its rasters against ImageJ, and logs 44.4 and 33 do not use this reader.
- Seconds are media-server times, not Pi times. SAM 3 takes 95 s per photo for the trays holding items (about 20 to 27 s per tray, 5.2 GB peak); plan 1 2.4 s, plan 2 v0 4.9 s, plan 3 0.9 s, grow 0.2 s per photo of 4 to 6 trays. The first scoring run's times were replaced by the second run (same code, added crop-rule output).

### What this does and does not cover

20 outlines by one person (floor from potato only), 3 photos on 3 days, one rig. Gray-green is 7 distinct plants: plants 1, 5 and 13 (soil, 5 Dec) are the same plants as 15, 9 and 19 (mat, 11 Dec), so the gray-green numbers carry 7 independent plants, not 10. Soil against mat is partly confounded with day and plant. The outlines leave out yellow and brown tissue (R10); methods that count it over-call. No setting was changed after seeing these numbers. The tray scale is flat (0.0418 mm2 per px, not measured), used only in minimum-piece rules. Plan 1 and plan 4 used the colour model fitted on exp 5 training days (key `exp5`); plan 3 the exp 5 weights; plan 2 v0 one model for all photos. Two disclosures from the review. (1) 5 Dec is a buffer day, and its neighbour 6 Dec is a training day: plants 01, 05 and 13 (5 Dec) also appear in training on 6 Dec, in their own cells, since no code leaves out the test cells. This could favour plans 1 to 3, and through plan 1's colour model also SAM's filters; plan 1 shows no sign of it on those three plants (IoU 0.58, 0.76, 0.87). No re-run. (2) Without the gray-green repeats the verdicts rest on less: plan 2 v0's B1 would pass on the 7 plants without the 5 Dec copies (median |r-1| 0.059 against plan 1 0.075 and plan 3 0.097; scored 0.109 against 0.104 and 0.079), and SAM 3's gray-green margin over plan 2 v0 falls from +0.062 to +0.005 to +0.024 (+0.024 without the 5 Dec copies, +0.020 without the 11 Dec copies, +0.005 with each pair averaged). Plan 1 still fails on mean IoU (0.76 to 0.79 against 0.85) and plan 2 v0 still fails E1 in every version; SAM 3 fails role 2 on the all-20 criterion anyway. The scoring scripts (`run_cpu.py`, `run_sam.py`, `report.py`) were committed after the run (ff53d56) because they hold no setting; the scoring ran twice (the second added crop-rule output and overwrote the first, so "scored once" cannot be checked from files; the methods are deterministic). Tray tags were found again with `detect_tags` and tray placement came from the stored rig readings.

Files: `experiments/663-segmentation-plans/exp5/` (`run_cpu.py`, `run_sam.py`, `report.py`, `exp5_common.py`), per-item CSVs, masks and logs in `runs/exp5/`, picture `scratch/663-segmentation-plans/exp5.png`, worst-3 overlays `scratch/663-segmentation-plans/exp5/`.

## Plan 2 variant: pretrained SAM 2.1 features and decoder, small part trained on top (development check)

*Written 2026-12-14 before any model of the variant is fitted. No test data is opened: not `runs/step0/returned/`, not the exp 5 test plants, log 24, log 44.4, or the exp 5 photos of 3, 4, 5, 10, 11 and 12 Dec.* Label: development check, training data only. Code `plan2v/`, outputs `~/temp.nobackup/segmentation-plans/runs/plan2v/`. Not frozen: the best settings per form are recorded, the freeze waits for round 2 labels.

**Model.** SAM 2.1 Hiera base-plus (`sam2.1_hiera_base_plus.pt`, 324 MB, already on disk from #406), fp16 autocast, RTX 2060 SUPER, one process under the GPU lock. DINOv2 is not on disk and is not fetched. The encoder is never changed.

**Labels, items, folds.** Plan 2 v1's: the 49 v0 sources and Aaron's 30 round 1 corrected exp 5 cells (`runs/plan2/corr1/corrected/cellNN.npy`, ingested by the plan 2 v1 work). Six folds as v0 and v1 (fold i holds out one exp 5 day; fold 1 also log 61; folds 2 to 6 the log 33 cells, by day and plant); a corrected cell is held out with the fold of its day, and every other corrected cell of the same tray and cell is left out of that fit. 116 scored items: 56 log 61, 10 log 33 production, 20 log 33 development, 30 corrected exp 5 cells. Scoring here is the **window rule** for every item (prediction inside the item's window against the human outline; IoU and area ratio), not the v0 cell rule, so v0's published cross-validation (cell rule) is shown beside but is not the same number. The comparison that matters is the control: plan 2's pixel forest refitted on exactly the same sample points and scored by the same code.

**Canvases.** Every sample point and every item is placed on a 1024 x 1024 native-pixel canvas: for an item, centred on its window; for the table, soil, mat and plastic labels of a photo, centred on one of at most 12 tiles per photo (the tiles holding most points; points in the central 768 px of the tile). Plan 2's 42 pixel features are computed on the canvas at half resolution. SAM sees the canvas at scale 1.0 (the 1024 px canvas as it is; one embedding cell is 16 native px) or scale 0.5 (the 2048 px native region with the same centre, shrunk to 1024; one embedding cell 32 native px). Sample quotas as v0 (`build_samples.py`), drawn again with seed 663 so the coordinates are kept.

**Form 1: frozen features, small classifier.** From the encoder: the 256-channel image embedding (64 x 64) and the two high-resolution maps the mask decoder uses (64 channels at 128 x 128, 32 channels at 256 x 256), each read bilinearly at the half-resolution pixel centres: 352 channels per pixel. Each channel is standardised and the 352 are reduced to 32 by one principal-component fit on the pooled sample points (no labels used; held-out points are in the pool). The 32 are appended to plan 2's 42 pixel features. Classifiers: (a) plan 2's forest as v0 froze it (100 trees, leaf 5, depth 16, edge weight 8, seed 663); (b) a one-hidden-layer network (64 units, standardised inputs, L2 0.01, early stopping off, 60 epochs), same sample weights. Control: the same forest on the 42 pixel features alone. Grid: scale {1.0, 0.5} x classifier {forest, network} x threshold {0.15, 0.2, 0.3, 0.4, 0.5}; edge weight, depth and the other forest settings stay at v0's frozen values. Selection: highest mean IoU over the 116 items minus 5 times the exp 5 background false-positive share (held-out day sample points, all background classes pooled), ties within 0.005 to the lower median abs(r - 1): the rule of v0 and v1.

**Form 2: SAM's mask decoder trained on the human outlines.** The image encoder, prompt encoder and everything but the mask decoder (about 4 M parameters) stay fixed. Prompt: one box, the item's window (a stand-in for the cell square, which the app knows from the tray geometry; no point or mask comes from grow, the green threshold or a draft). Training box jitter: each side moved by up to 5% of the box side. Loss: binary cross-entropy plus Dice on the logits upsampled to canvas size, against the human outline inside the window (pixels outside the window are ignored). AdamW, learning rate 1e-4, weight decay 1e-4, batch 1, flips off (cached embeddings). Embeddings are cached once per item, so there is no image augmentation. Canvas scale for this form: 1.0 (canvas as is) or 1.5 (a 683 px native region enlarged to 1024, so a 4 px low-resolution logit cell is 2.7 native px). Grid: scale {1.0, 1.5} x epochs {5, 15, 40} x logit cut {-1, 0, 1}, plus the same boxes with the untrained decoder (zero-shot reference). Selection by the mean IoU over the 116 items, same tie rule. Training items are the other folds' items (about 100 per fit). Mats: a decoder needs a prompt, and mat rejection is the prompt maker's job, so the mat false-positive share is reported for form 1 only.

**Crop groups.** Gray-green and grass plants have no human outline in training (all 30 corrections are `green`; the gray-green and grass candidates are test plants). IoU per crop group can therefore be reported for `green` only (30 corrected cells); gray-green and grass are stated as having no cross-validation items. Per source set (log 61, log 33 production, log 33 development, exp 5 corrected) is reported instead.

**Seconds, memory, Pi.** End-to-end form 1 (SAM tiles of a 768 px core, pixel features, forest or network, per tray box) timed on one exp 5 and one exp 18 training photo, serial, on media-server (shared, not a Pi time); form 2 time per box. Peak GPU memory from `torch.cuda.max_memory_allocated`. The Pi question is answered from model size, memory and the 60 s per photo budget.

**Limits.** About 100 to 120 items: the decoder may overfit and the grouped folds hold 4 to 30 items each. Windows are not cell squares for the dev and corrected sets. The window rule differs from v0's cell rule. The 32-component reduction and the 768 px tile are choices, not tuned beyond the grid above.

**Changes after the first pass (2026-12-14, training data only, before any result was read as a choice).** Pass 1 (kept in `runs/plan2v/cv/pass1_*`) scored the 30 corrected exp 5 cells by the plain window rule and trained form 1 with the corrected windows at weight 1. Plan 2 v1-interim scores those cells by its own rule (tag and paper pixels out, pieces under 0.5 mm2 out, only pieces touching the dashed cell square kept) and fits them at weight 3, so pass 1's exp 5 numbers (0.853 for the control) were not comparable with v1-interim's 0.931. Pass 2 therefore applies v1's pieces rule to the corrected cells for every method (the other 86 items keep the window rule) and fits corrected windows at weight 3 (form 1); the form 1 grid, folds, samples and selection rule are unchanged. Form 2 in pass 1 had its best at the edge of both grids (40 epochs, cut -1), so pass 2 adds 80 epochs and cut -2 (one extension, as plans 1 and 4 did), runs scale 1.0 only (scale 1.5 tied it in pass 1: 0.851 against 0.855), and scores the corrected cells by the same pieces rule. Form 1 with the network at scale 0.5 (worst in pass 1) is not rerun.

## Exp 18 group bias (log 61) under each segmentation method (development check)

*Written 2026-12-14 before any new number is computed. No exp 5 test outline is opened.* Label: development check. Code `bias18/`, outputs `~/temp.nobackup/segmentation-plans/runs/bias18/`, picture `~/temp.nobackup/scratch/663-segmentation-plans/bias18.png`.

**Question.** Log 61 found that grow from leaf cores reads exp 18's -C and +C groups larger and Fl43 smaller than Aaron's outlines, a gap between -C and Fl43 of 33%. Does any segmentation method of #663 shrink that gap?

**Items.** The 56 blind crops gb01 to gb56 of log 61 (`loaders.log61`, cell rule, as step 0). The 4 #589 plants of log 61 (one each in +C and -C, two in Gld12) are outlined on other crops and are not loaded, so group sizes are 9, 9, 10, 10, 10, 8 (+C, -C, Fl43, Fl55, Gld12, Ze96 as the loader gives them), not 10 each. r = method pixels / outline pixels for the plant's cell, both in the photo's pixels, as log 61.

**Gap, as log 61 defines it.** For a pair of groups A and B: (mean mask area of A / mean mask area of B) / (mean outline area of A / mean outline area of B), reported as that ratio minus 1. The headline pair is -C against Fl43 (log 61: 1.33, 95% range 1.22 to 1.44 on 60 plants). Secondary: the largest absolute value over the 15 pairs. A method that reads every group the same share of its outline has gap 0. Interval: 10 000 bootstrap resamples of plants within each group (seed 663), percentile 95% range. Also per group: median r and mean r, with the same bootstrap. The 15% line of PLANS.md is applied to the -C against Fl43 gap and to the largest pair.

**Reproduction first.** Grow from leaf cores on the 56 crops must give, per plant, the same area as the `grown_px` of log 61's `results_60.csv` (exact), and a -C against Fl43 gap near 1.33 (the 56 are not the 60, so the figure is allowed to differ by the 4 left-out plants; it is checked on the 60 from `results_60.csv` as well). If it does not match, nothing else is run.

**Methods and what each has seen** (relabelled after the Opus review of 2026-12-14; no row is a held-out result).
| Method | Source of the numbers | Log 61 leakage |
|---|---|---|
| grow | step 0 baseline, `runs/step0/baseline/train/log61__grow.csv` | none |
| margin 20 | `plans13/plan3/training/log61train__margin20.csv` | the constant was picked by eye on exp 18 6 Nov photos (log 36.1: 10 and 20 followed the leaf edge best on 5.B1 and 5.B5); 34 of the 56 crops are on those trays (3 to 6); no outline leakage, but the constant is fitted to this experiment |
| margin 10 | same code, constant 10 (`harness/methods.py` `margin10`, run on the 56 crops) | the other value judged good by eye in log 36.1 |
| rule A | `plans13/plan3/training/log61train__ruleA.csv` | hue band (35.15) and core cutoff (35.17) tuned on other plants' outlines in the same two photos (#589) |
| plan 3 | `plans13/plan3/training/log61train__p3_exp18.csv` (frozen weights) | none (fitted on the exp 18 time series, no outlines) |
| plan 1 (TAU -2, MIN_SEED 0.5) | `plans13/plan1/tuning_items.csv`, the frozen row | TAU chosen with log 61 in view |
| SAM 3 "plant" (family A), SAM 2.1 + colour points (family B) | run again on the two photos with the frozen settings in `plan4/frozen_*.json` | the 4 filter settings were tuned on 66 training items that include log 61 |
| plan 2 v0, out of fold | forest refitted with v0's frozen settings (edge weight 8, depth 16, threshold 0.2, minimum piece 0.5 mm2, forest settings of `cv.FOREST`) | predictions are out of fold, but the settings were chosen by a cross-validation in which log 61 was 56 of 86 scored items, and the threshold grid was extended after log 61's misses; no cleaner than plan 1 |

**Plan 2 v0 out of fold.** The two exp 18 photos (captures 32285 and 32300) are relabelled with the v0 procedure (`labels.build_photo18`) and sampled again with the v0 quotas and a fresh seed, this time keeping every sample's coordinates. A sample inside the window of a held-out plant is dropped from that fit, and so is any other-day exp 18 source (log 33) whose tray and cell equal a held-out plant's. Two groupings of the 56 plants: (a) 14 folds of 4 plants, plants dealt at random (seed 663), a plant in one fold only; (b) leave one treatment group out (6 folds). Each fold's forest predicts the held-out plants' two photos with v0's method (`P2`), cell rule. Not the v0 numbers of the cross-validation tables, which hold whole photos out. Neighbouring plants of the same photo stay in training under (a), so (a) is not independent of tray position; (b) is stricter about treatment.
Plan 2 v1-interim is added the same way only if `runs/plan2/corr1_result.md` exists at the time of the run.

**What this does not cover.** One day, 56 plants, one person's outlines. A method that is near 1 for every group could still be right for the wrong reason; r by group is not an IoU. The bootstrap intervals are wide at 8 to 10 plants a group, so a gap point estimate under 15% with an interval that includes 33% is not a reduction.

**Result and review correction (2026-12-14).** -C against Fl43 gap, all 56 plants, then counting only the leaf found inside Aaron's outline (mask area replaced by outline x (1 - missed share); pixels added outside the outline left out):

| Method | gap | gap, leaf found inside the outline only |
|---|---|---|
| grow | 1.34 | 1.324 |
| margin 20 | 1.05 | 1.034 |
| margin 10 | 1.10 (1.04 to 1.16) | 1.081 |
| rule A | 1.12 | 1.105 |
| plan 1 | 1.06 | 1.053 |
| SAM 3 / SAM 2.1 | 0.94 / 0.95 | 0.977 / 1.005 |
| plan 2 v0, 14 folds | 1.02 | 1.012 |

Reading: nearly all of the closing from grow's 1.34 comes from recovering missed leaf, not from the extra pixels. Margin 10 closes less than margin 20 (1.10 against 1.05), so the result depends on the constant, which was picked on this experiment. The 1.05 is not a held-out result and does not show that margin 20 carries over to another experiment. Fl43 still misses about twice the share -C does (margin 20: 6.3% against 3.0% of the outline), and per-group r near 1 is partly misses cancelled by 5 to 9% extra pixels. Plan 2 v0's 1.02 is out of fold by plant but its settings were selected with log 61 in view, so it is no cleaner than plan 1's 1.06. Table and picture: `runs/bias18/results.md`, `bias18.png`.

## Refocus of the development camera, 14 Dec 2026 (development check)

**Method (written before the run).** Sidecar lens position of every exp 5 photo of 13 and 14 Dec gives the refocus time.
Four lights-on photos before (13 Dec 10:24, 10:44, 11:24, 11:44 UTC) and the same times after (14 Dec). Edge width: 10 to 90 %
of the grey-level step over 32 px profiles normal to tag sides and to the grow-mask boundary, median over at least 50
profiles (thousands used). Scale: tag area, and tag centre spacing, before against after, per time-matched pair. Frozen
grow, plan 1, plan 2 v0 and SAM 3 "plant" run on all trays; mask pixels per tray, before against after. No scoring.

**Result.** Refocus between 10:09 and 10:19 UTC (lens 5.75 to 6.0). Tag edge width median 7.70 px before, 5.47 after;
leaf edge 8.05 before, 4.71 after; Laplacian variance 1.5 to 2.3 times higher. Corner tags on the left of the frame did not
sharpen. Scale from tag centre spacing: corner tags +0.304 % linear (sd 0.007 %), area factor 1.0061; tray tags 1.0088. The
difference between the two is **unexplained** (the earlier "plane 100 mm higher" explanation is withdrawn: the depth term is about 1e-6).
After a similarity fit to the 4 corner tags (residuals 0.5 to 0.7 px) the 4 tray tags miss by 1.0 to 4.5 px, mostly outward from
the centre, so scale depends on position; the per-tray method (distance to 4 opposite corner tags) cannot detect that. Tag-area ratios
(1.00 to 1.06) follow blur, not scale. A factor (0.9940) is a **proposal, not applied**: Aaron cannot recalibrate exp 5 now, and the proper
fix, when possible, is a calibration and validation at lens 6.0; meanwhile the 13 Nov calibration (lens 5.75) is applied to photos at 6.0.

Plant pixels, day pair (13 Dec against 14 Dec, same clock times), trays 8 / 9 / 12: grow -12.9 / -22.2 / -11.1 %, plan 1 -17.7 / -23.2 /
-11.8 %, plan 2 v0 -16.4 / -21.3 / -12.9 %, SAM 3 -10.7 / -18.7 / **+0.2 %** (the earlier "5 to 22 %" was wrong). Per boundary pixel
tray 9 loses 5.2 to 7.0 px, trays 8 and 12 2.4 to 3.9 px. **Minutes-apart pair** (14 Dec 10:04 and 10:09 at lens 5.75 against 10:19
and 10:24 at 6.0, 2 photos a side, no growth): grow +2.4 / +3.6 / +3.9 %, plan 1 -3.8 / +1.3 / -0.9 %, plan 2 v0 -2.4 / +0.8 / +0.2 %,
SAM 3 +3.9 / +1.0 / +22.0 % (SAM 3 unstable on tray 12); per boundary pixel -1.0 to +0.6 px (SAM 3 tray 12: -5.5). The refocus alone
does not take away 11 to 22 % of the pixels: grow on tray 9 already read 24 % under the 13 Dec values at 10:04 on 14 Dec, lens still at
5.75. The "blur band" explanation of the day-pair drop is not supported; what changed between 13 Dec 11:44 and 14 Dec 10:04 is not known.
Details: `runs/refocus/results.md`, `runs/refocus/minutes/edgemove.md`. Does not cover: truth (no outlines), 2 to 4 photos a side, one refocus.

## Final scoring of plan 2 v1 and the plan 2 variant: frozen settings and the plan, written before any test set is opened (development check)

*Written 2026-12-14, after Aaron's decisions of the same day and before plan 2 v1, form 1 or form 2 has been run on any test photo (exp 5 test photos of 4, 5 and 11 Dec; log 24; log 44.4; the log 33 test cells; the log 24.4 and log 36 mat photos; the 13 Nov steadiness photos). The only photos these methods have touched since fitting are the exp 18 photo 32285 (log 61, a training photo) for a three-tray smoke test of the new plumbing, and the training photos of the cross-validation.* Label: development check. Code `experiments/663-segmentation-plans/final/`, outputs `~/temp.nobackup/segmentation-plans/runs/final/`.

**Decisions (Aaron, 2026-12-14).** No more labels: the round 2 corrections are cancelled. Plan 2 v1 is v1-interim: v0's 86 items and Aaron's 30 corrections. The variant freezes form 1 and form 2 at the best settings of `runs/plan2v/dev_result.md`, trained on the same 116 items. Running on the Pi is no longer a criterion for any method; seconds per photo on media-server are still reported. Gray-green is an unseen crop for all three methods: no gray-green plant is in any training label (every one of the 30 corrected cells is a green plant; the exp 5 gray-green candidates are test plants and were kept clean), so every gray-green number below is a test on an unseen crop. The same holds for grass. One method for every background, with no switching, is a goal, not a pass condition (PLANS.md, plan 2 Success): reported, not judged.

**The three methods, frozen (no setting is changed after this commit).**

| Method | What it is | Settings | Fitted file (sha256) |
|---|---|---|---|
| Plan 2 v1 | plan 2's random forest on 42 colour and blur features at half resolution (v0's pipeline) | 100 trees, depth 16, leaf 5, edge weight 8, corrected windows weight 3, threshold 0.4, pieces under 0.5 mm2 dropped; 49 v0 sources + 30 corrected cells, 774,350 samples | `runs/plan2/models/p2_v1_interim.joblib` 617fed41a2c7246725fea09ce172e45a69f0ab6d10cc42a87f10a609ee2330cd |
| Variant, form 1 | the same forest on the 42 pixel features + 32 SAM 2.1 Hiera base-plus features (encoder frozen, 1024 px canvases at scale 1.0, 352 channels standardised and reduced to 32 by the PCA of `plan2v/feat/pca_s10.npz`) | same forest settings, threshold 0.4, min piece 0.5 mm2; all 116 items' sources (79 sources, 693,698 samples, 229,158 plant) | `runs/final/models/form1.joblib` 99c7c2c710964dc96c72376ed49096e4588ade1fdfc264559f3e47b58269dcca |
| Variant, form 2 | SAM 2.1 base-plus with its mask decoder trained on the human outlines (encoder and prompt encoder fixed), one box per cell | 40 epochs, learning rate 1e-4, weight decay 1e-4, box jitter 5%, scale 1.0, logit cut 0, seed 663, all 116 items; min piece 0.5 mm2 | `runs/final/models/form2_decoder.pt` 8a1c278484fc447213baa1fd4b1600cc9ad7345584b9c19b6b404d79ac397a29 |

Why scale 1.0 for form 1: scales 1.0 and 0.5 tied on mean IoU (0.864 both, 116 items); the rule written for the variant (ties within 0.005 to the lower median abs(r - 1)) picks 1.0 (0.040 against 0.042). Form 2 takes the settings `dev_result.md` names (40 epochs, cut 0: the tie rule's choice; 80 epochs and cut -1 are within 0.005 of it). Neither choice was made on a test set.

**How a mask is made on a photo (every method, the harness `Method(rgb, trays)`).** One call per photo with the trays given; per tray: the tray outline, minus the tag square x1.6 and the white paper (plan 1's `exclusion`, as v0), pieces under 0.5 mm2 dropped (8-connected), the tray's masks OR-ed into one photo mask. Plan 2 v1 and form 1: the forest probability at half resolution, bilinear to full size, threshold 0.4. Form 1 reads SAM features from 1024 px canvases tiled in 768 px cores over each tray's box (the 384 x 384 half-resolution core of each canvas is used); the pixel features are computed once over the tray box, as in v0, not on each canvas. Form 2 has no per-pixel probability: it needs a prompt. **Prompt for a whole tray (stated now, not tuned):** one box per cell that does not hold the tag (the cell square's bounding box scaled 1.64 times about its centre: the log 61 windows are 1.64 times the cell, and log 61 is 56 of the 116 training items), the canvas centred on the box (1024 px native region, scale 1.0), the decoder logit above 0 inside the box, the masks of all cells OR-ed, then the tray outline, exclusion and minimum piece as above. A cell box never comes from grow, a threshold or a draft. This is the approximation the variant's dev check used (window = box), so form 2 is judged with a prompt the app could make from the tray geometry alone. Exp 5 items are scored on the same whole-photo masks (cell rule, window clipped), not with the item's own window as prompt, so that exp 5, the mats and the steadiness photos all run one method.

**Sets and rules (the same as plan 2 v0 and the exp 5 scoring above; the harness commit is unchanged).**
1. *Exp 5 test*: Aaron's 20 outlines (the roifile + matplotlib raster, `runs/exp5/outline_masks_crop.npz`, as `exp5_common.items()`), 3 photos, cell rule with the window clipped as the headline, the crop rule as the supplementary table; per crop group (gray-green 10, grass 4, green 6), soil / mat, not grass (16), all 20. The 5 and 11 Dec buffer-day and same-plant caveats of the exp 5 write-up apply and are not repeated.
2. *Log 24* (15 potato items, one photo), *log 44.4* (8 cells), *log 33 test cells* (reported apart: all 18 truths are grow drafts, A28 left out of medians), *log 24.4 squares on mats* (72 stills of tray 7, change of the mat reading against the grey backing), *log 36 tray step* (trays 4 and 5, design windows, and the no-visit-photos variant), *steadiness* (exp 18, 13 Nov: (a) one-minute change by band, 120 photos 10:00 to 12:00 UTC; (c) daily swing per tray, 8:35 to 23:59 UTC at :00, :10, ... :50): `score_p2.py`'s code, copied as `score_final.py`, with the method restricted to the trays a set needs (log 24.4: tray 7; log 36: trays 4 and 5; steadiness: trays 1 to 7); each method works per tray, so this changes seconds, not masks. Steadiness seconds are not timed.
3. *Exp 18 group bias on log 61's 56 crops*: **out of fold only** (these crops are training items; the in-sample number is not shown as a result). Six folds, one per treatment group, as `bias18/oof_p2.py` "group6": the held group's plants are out of training (their window samples for the forests, their items for the decoder), and so is every log 33 production source or item of the same tray and cell (the same plants on other days). Plan 2 v1 additionally with the 14 folds by plant of v0's run. Settings are the frozen ones; nothing is chosen on these folds. The leaf-only column as bias18. Beside grow 1.34, margin 20 1.05, plan 2 v0 1.02. Caveat as bias18: the frozen settings were chosen by cross-validations in which log 61 was a large share of the items, so the figure is out of fold, not a clean held-out set.
4. *Seconds per photo* on media-server (shared 16-core machine, RTX 2060 SUPER; not a Pi time): the method call per photo of exp 5, log 24, log 44.4 and log 33 test, one run each; form 1 and form 2 include the GPU stage.

**Verdicts, as written in PLANS.md (plan 2 and its variant), fixed now.**

| # | Criterion | How it is computed |
|---|---|---|
| E1 | Exp 5 crops other than grass: median abs(r - 1) at most 10% and at most half grow-from-cores' error | the 16 not-grass items, cell rule; grow's 0.116 (runs/exp5/results.md) |
| B1 | Must beat plans 1 and 3 on some crop group | on gray-green or green: median abs(r - 1) lower than plan 1's and plan 3's (0.104, 0.079 gray-green; 0.030, 0.108 green) |
| M1 | Mats at plan 1's targets | log 24.4: every size's mat-over-backing change within +-5% |
| M2 | Mats | log 36 design windows: trays 4 and 5 each within +-3% |
| L1 | Log 24 IoU at least 0.87 | mean IoU of the 15 items |
| L2 | Log 24 area within +-5% | median r 0.95 to 1.05 (pooled also given) |
| T1 | Steadiness no worse | each exp 18 one-minute band with n at least 30: RMS at most 1.10 x grow's |
| T2 | Steadiness no worse | trays 1 to 7: swing at least 1.10 and hour of maximum within 2 h of grow's (grow's own tray 7 swing is 1.04, so tray 7 fails for grow too; judged as written, with that stated) |
| V1 | Variant only: beats plan 2 v1 by at least 0.03 IoU on some crop group | exp 5 group mean IoU (gray-green, grass, green; cell rule): the variant form minus plan 2 v1 |

Plan 2 v1 passes when E1, B1, M1, M2, L1, L2, T1 and T2 hold. A variant form passes when the same hold and V1 holds. A criterion with no unambiguous reading is "cannot judge", with the numbers. "One method for every background" is reported as: the same model on soil, mats and grey backing (M1, M2, exp 5 soil against mat) and the -C against Fl43 gap out of fold.

**Not covered.** The test sets were opened for plan 2 v0 and the other methods before; they are not fresh for this comparison, but no setting of v1 or the variant was chosen with them in view. The 20 exp 5 outlines are one person's; gray-green is 7 distinct plants and an unseen crop; the corrections are drafts of SAM 3 reshaped by Aaron, so v1 and the variant may lean toward SAM 3's shape. Form 2 on a tray is a prompt-per-cell scheme with a fixed box factor; a different prompt would give different numbers.

### Result: final scoring of plan 2 v1 and the plan 2 variant (development check, 2026-12-14)

Frozen as above (commit 1fe3f9d) and scored once per method and set; no setting was changed afterwards. Full tables, verdicts and per-plant rows: `~/temp.nobackup/segmentation-plans/runs/final/results.md` (code `final/`; picture `~/temp.nobackup/scratch/663-segmentation-plans/plan2v1.png`; worst three exp 5 plants of each method in `.../plan2v1/`). One log and one CSV per method and set exist; nothing was run a second time on a test set. Two sessions ran the final scoring at the same time by mistake. Nothing was scored twice: each method and set has one log, opened with `>` so a rerun would have replaced it; plan 2 v1 ran as one unbroken chain (the seconds in each log add up to the gaps between output files, exp 5 19:43:36 to steadiness 21:24:47); the 21 GPU worker logs match one run of everything (2 smoke tests on a training photo, 14 scoring, 2 out-of-fold, 3 timing); the frozen files match the sha256 values in the log, and the scoring code is unchanged from 1fe3f9d. The freeze commit 1fe3f9d (19:42:22) came about 14 s before the first test read. The extra session left a second form 1 fit (19:38), a learning curve and two timing scripts. (The only reruns were of the three timing photos, a training photo of exp 18 and one exp 5 test photo, for seconds, not scored.)

**Learning curve (training data only, grouped cross-validation, started before the freeze, finished after it (19:41 to 20:53, after commit 1fe3f9d); training data only; no setting taken from it).** v1's recipe with 0, 10, 20 and 30 of the corrections (3 draws for 10 and 20), mean IoU over all 116 items: 0.826, 0.863, 0.870, 0.875; median abs(r-1): 0.129, 0.066, 0.049, 0.038. The gain from the last 10 corrections is +0.005 IoU, from the first 10 +0.037. Green plants only: no statement about gray-green or grass.

**Exp 5 test (20 outlines, cell rule): median r / mean IoU.** Plan 2 v1: all 20 0.95 / 0.763, gray-green 0.95 / 0.817, grass 0.57 / 0.437, green 1.02 / 0.892, soil 0.96 / 0.823, mat 0.95 / 0.690. Form 1: 0.95 / 0.766, 0.95 / 0.821, 0.57 / 0.436, 1.02 / 0.893, 0.96 / 0.829, 0.94 / 0.688. Form 2: 0.92 / 0.834, 0.94 / 0.874, 0.75 / 0.645, 0.99 / 0.892, 0.98 / 0.874, 0.88 / 0.785. Beside them: plan 2 v0 0.90 / 0.724 (gray-green 0.749, grass 0.434, green 0.875), SAM 3 plant 0.98 / 0.761 (gray-green 0.811, grass 0.372, green 0.938). Gray-green and grass are crops no training label shows.

**Verdicts** (rules fixed above). Plan 2 v1: E1 pass, B1 pass, M1, M2, L1, L2, T1, T2 fail. Form 1: E1, B1 pass; M1, M2, L1, L2, T1, T2 fail; V1 fail (best group gain over v1 +0.004). Form 2: E1, B1, T2 and V1 pass (V1: gray-green +0.057, grass +0.208 over v1; each gain rests on one plant: without plant 01 gray-green +0.026, without plant 18 grass +0.022); M1, M2, L1, L2, T1 fail. Log 24 mean IoU 0.846 / 0.855 / 0.804 (v0 0.891, grow 0.874). Plan 2 v1 now fails L1 and L2 on log 24, which v0 passed (mean IoU 0.846 against 0.891; median r 0.861 against 0.974): v1 gains 0.039 IoU on exp 5 and loses 0.045 on log 24, the only potato set; the cause is not tested. Mats: 24.4 changes at 10 mm -18.2% (v1), -18.2% (form 1), +0.1% (form 2), form 2 at 55 mm +109.9%; log 36 steps +3.7 / +8.3 (v1), +3.2 / +7.9 (form 1), +4.0 / +2.8 (form 2). Steadiness: v1 and form 1 fail T1 by 1.16 and 1.10 times grow's RMS in one band; form 2's RMS is 2.05 to 7.71 times grow's in three bands (50 to 500 mm2), but its daily swing passes.

**Exp 18, -C against Fl43 gap, out of fold** (settings saw log 61): v1 1.03 (0.98 to 1.07), form 1 1.03 (0.98 to 1.08), form 2 0.97 (0.91 to 1.03); grow 1.34, margin 20 1.05, v0 1.02.

**Goal, one method for every background (not a pass condition).** All three are one model on soil, mat and grey backing with no switch. Gap 1.03 / 1.03 / 0.97, so the treatment-group bias of grow is gone. Against that, mats are not within the +-3% and +-5% targets for any of them, and exp 5 mean IoU on mat is below soil (0.690 against 0.823 for v1; 0.785 against 0.874 for form 2). Form 2 meets the goal least cleanly: unstable one-minute change and a 55 mm square read +110%.

**Seconds per photo** (Timing: the final pass, `time_final_quiet.log`, is the one used (it ran alone, 23:03 to 23:07, with the GPU stage counted, and 16 forest jobs). The first pass (`time_quiet.py`) was rejected because form 1's GPU stage was skipped; it was also slower because the forest had 8 jobs, not 16 (plan 2 v1 about twice as slow), and it overlapped another timing run.) (media-server, a shared machine, RTX 2060 SUPER; method call only; not Pi times; `final/time_quiet.py`, run after every scoring job had finished, a warm-up call, then the timed call with form 1's tile features cleared so the GPU stage is counted): exp 5 photo (6 trays) 5.6 s (plan 2 v1), 14.4 s (form 1), 10.2 s (form 2); log 24 photo (12 trays) 10.0, 23.6, 20.5 s; exp 18 photo (12 trays) 9.8, 23.3, 20.4 s. Times while the scoring jobs ran together were 2 to 8 times longer (results.md). A first, rejected timing pass (`timing_quiet.py`, second call with form 1's tile features still in memory) read form 1 at 7.2 s on the exp 5 photo, below plan 2 v1's 11.1 s, because the second call skipped the GPU stage; it is not used.

**Does not cover.** One person's 20 outlines (gray-green is 7 plants); outlines leave out yellow and brown tissue; the same test photos were opened for earlier methods; form 2's prompt is a fixed box factor per cell, not tuned; the learning curve is green plants only; the exp 18 gap is out of fold, not clean held-out.

## Exp 18 group-bias test: held-out plants on 13 Nov, option 2 retraining (method, written before the items were chosen; development check)

*Written 2026-12-15, before any test plant was chosen or any method retrained. Aaron chose option 2 (PLANS.md, "Exp 18 group-bias test", revision of 2026-12-15). No outline of any test plant exists yet and none is scored here. Code `experiments/663-segmentation-plans/exp18test/`, outputs `~/temp.nobackup/segmentation-plans/runs/exp18test/`.*

**Claim (Aaron, 2026-12-14).** Every pair of exp 18's six treatment groups (+C, -C, Fl43, Fl55, Gld12, Ze96; the Soil column of `experiments/645-exp18-group-bias/data/treatment.csv`) reads within +-5% of the hand outlines. For a method: r = method area / outline area per plant, by the cell rule of log 61 (`bias18/`, `score.cell_pieces_for` and `score.score_item`). Group mean r per group; for each of the 15 pairs the ratio (group mean r) / (group mean r). The method passes when the 90% bootstrap interval of every one of the 15 ratios lies inside 0.95 to 1.05. The bootstrap is by plant: 10,000 resamples, each group resampled with replacement within itself, percentiles 5 and 95, seed 663. All 15 must pass, so no multiplicity correction (equivalence by the two one-sided test at 5%).

**Why +-5%.** 10 plants per group can show it. It equals the Helios height effect (log 35) and is below the 7-point size difference between the two cameras. It is about a fifth of the -C against Fl43 size gap (28%). It is a decision, not a measurement.

**Items.** One photo, one lights-on, sharp, undisturbed exp 18 photo of 13 Nov 2026 near 13:00 UTC, outside the 10:00 to 12:00 UTC window that the steadiness scoring uses, and not at a minute that is a multiple of 10 (the daily-swing set uses those): capture 33918, 13:14:53 UTC. Reasons, all from the rig database copy and the photos (read only): exposure 4001 us steady from 13:13 after the light settled; no exclusion row (no visit, no change of light); the 7 plant trays are read; the mean absolute difference to the photo before is at the noise floor of consecutive photos (0.73 against 0.72 to 0.79, 1/8 scale grey); Laplacian variance 43.9 +-0.2 over 13:10 to 13:25, so equally sharp. 10 plants per group, 60 in all. Group = Soil, whatever the nutrient and bacteria treatment: log 61 used only the plants of nutrient C and bacteria C (10 per group), the pool here is every plant of the group on the sheet (+C 10, -C 30, Fl43 20, Fl55 20, Gld12 20, Ze96 20). A plant is usable when its cell holds a plant on that photo, the green-threshold area in the cell reading is at least 20 mm2, the grown-from-cores area at least 100 mm2, the crop window lies inside the photo, and, after a look at the picture, it is alive and visible (not hidden under a neighbour or the label, not dead). +C has exactly 10 plants: all 10 that are usable are taken. Each other group: a seeded draw (numpy default_rng, seed recorded in the key) of 10 from the usable plants that are in no training set (by tray and cell, any day); if fewer than 10 are untrained, the rest come from the usable training plants by the same seeded order. A group with fewer than 10 usable plants stops the set-up. The 56 log 61 plants and Aaron's 12 Nov outlines of some of the same plants are allowed (stated limit below).

**Option 2 retraining.** Exp 18 has only 10 +C plants and all are in log 61, so no held-out +C plant exists. Every method that learns from labels is retrained with the frozen recipe and settings of commit 1fe3f9d (`final/fit_form1.py`, `final/fit_form2.py`, `plan2/fit_v1.py` with `plan2/frozen_v1.json`; nothing tuned), leaving out every test plant, identified by tray and cell, on every day, from every training set: the 56 log 61 crops (as window samples of the two log 61 photos for the forests, as items for the decoder), the log 33 production items and their photo sources, anything else listed by tray and cell. The three: plan 2 v1 (forest on 42 pixel features), variant form 1 (the forest with 32 SAM 2.1 features), variant form 2 (the trained SAM 2.1 mask decoder). The models are saved under `runs/exp18test/models/` with sha256 sums, and the count of training items each lost is reported. They are frozen before any outline returns. Methods with no labels (grow from cores, blue margin 20) and SAM 3 "plant" (plan 4, frozen) are scored beside them as before; they need no retraining. A log 33 production source holds the table region and other plants of its photo, so dropping it for one held plant loses its other plants too; that collateral loss is counted and stated.

**Blinding.** Item names (`itemNN`) carry no group, tray or cell. The order is shuffled by the seed. The crop is the plant's cell window as in log 61 (0.70 x (69.7/59.5) cell sides each way from the cell centre, no rotation, lossless PNG). The where picture (the whole photo, reduced, with the crop marked) carries no group label. The private key (`runs/exp18test/key.csv`) maps item to group, tray, cell, twin and seed and is not in the package.

**Drafts and scratch twins.** Each item has a SAM 3 draft (text prompt "plant", the frozen setting of plan 4, `plan4/frozen/frozen_A.json`, run as `plan2/sam3_drafts.py` does: pieces that touch the cell square, span filter then span 4) saved as an ImageJ ROI and checked by reading it back and filling it. SAM 3 reads about 9% large with a ring about 1 pixel wide; the draft is only a start and Aaron corrects it by RULES.txt. A cell where SAM 3 finds nothing gets no draft and is outlined from scratch. 10 of the 60 plants, stratified by group (at least one per group, the rest by seeded draw), appear a second time as a blank crop of the same pixels under another name, placed among the first items, so Aaron draws them from scratch before the draft twin comes up. The pairing is in the private key only.

**Analysis (fixed now).** Primary: the 60 corrected-draft outlines (for a twin, the draft-corrected outline), the claim above for plan 2 v1, form 1 and form 2 (retrained), and the same table for the methods with no training. Sensitivity: for the 10 twins use the scratch outline in place of the corrected one and repeat. Draft pull on the 10 twins: per pair the area ratio (corrected / scratch) and the IoU, the pooled ratio with a 90% bootstrap interval by pair; no pass mark. Also reported: median r per group and method, the width of each pair interval, and the ratios of the group mean areas by hand against by method. A group interval too wide to decide is "cannot judge", with the numbers; it is not a pass.

**Not covered.** The settings were chosen with log 61 in view (for plan 2 v1 and the variant, the cross-validation used log 61 crops). Aaron outlined some of the same plants on 12 Nov (log 61, #589), and outlines of one day are not independent of a neighbouring day's. Height above the tray adds a bias of about 0.145% per mm that no segmentation removes. One day, one person (one person's outlines and one person's reading of RULES.txt); not other crop mixes (exp 5 grass reads 40 to 60% low with every method). SAM 3 drafts may pull the corrected outlines toward SAM 3's shape; the twins measure that for 10 plants. A new mixed experiment set up as the test is the more rigorous version, later if needed.

### Set-up result: exp 18 group-bias test, items and retrained models (2026-12-15, before any outline returns)

Photo: capture 33918, 13 Nov 2026 13:14:53 UTC. 60 plants, 10 per group (seed 20261215); 19 are log 61 plants and also the only plants in any training set (+C 9, Fl43 6, Gld12 0, -C 0, Fl55 1, Ze96 3; the 10th +C plant is one of the four #589 plants, in no training set). All 60 looked alive and visible on the contact sheet; none rejected. Usable plants per group before the draw: +C 10, -C 30, Fl43 12, Fl55 17, Gld12 20, Ze96 16 (Fl43 had 4 untrained, so 6 trained plants were drawn in). Package: 70 items (59 SAM 3 drafts; 11 blank = 10 scratch twins among the first 20 items, stratified +C 1, -C 3, Fl43 2, Fl55 2, Gld12 1, Ze96 1, plus item40 where SAM 3 found nothing). Drafts read back and filled: 0 pixels differ. Key `runs/exp18test/key.csv` (private).

Retrained, leaving out the 60 plants on every day: **plan 2 v1 lost 19 of its 116 training items** (all log 61; no log 33 production source held a test plant), **form 1 19**, **form 2 19** (97 items left). Samples left: plan 2 v1 762,859 (of 774,350), form 1 682,132 (of 693,698). Models `runs/exp18test/models/` sha256: p2v1.joblib 09936d18b4ef86bc8ad7beb4c779a8656b4ffa7b3aae54f8c2fbe737f8c724e5, form1.joblib f9f4239e1dd63aad4b8d92c6676f882a73d78efee3691f5246c6f159946e7844, form2_decoder.pt 691ec1d5446d374fe7d847eafa6de5958954bf17b270e2be8105c88bf7348ce1. Frozen from here; nothing else is tuned. Still no outline of any test plant exists.

### Result: exp 18 group-bias test, scored once (2026-12-15; development check)

Scored once with the method above and the frozen, retrained models (commit 7f6caa3; review fixes 1fab5a4). 60 plants of capture 33918 (13 Nov 2026 13:14 UTC), 10 per Soil group, cell rule; reference = Aaron's corrected SAM 3 drafts for 59 plants and one outline drawn from scratch (tray 4, cell D1, -C, where SAM 3 found no plant). Pass = all 15 group pairs' 90% bootstrap interval of the ratio of group mean r inside 0.95 to 1.05. Full tables, per-plant rows and the review: `~/temp.nobackup/segmentation-plans/runs/exp18test/` (`results.md`, `review.md`, `per_item.csv`, `draft_pull.csv`).

| Method | Pairs inside ±5% (of 15) | Worst pair (90% interval) | Mean IoU | 10 plants swapped to from-scratch outlines |
|---|---|---|---|---|
| Plan 2 variant form 2 (SAM 2.1, last stage trained) | 15, pass | +C/Fl43 1.028 (1.012 to 1.045) | 0.938 | 15 |
| Plan 2 v1 (forest, primary) | 11, fail | +C/Fl43 1.051 (1.034 to 1.070) | 0.925 | 10 |
| Blue margin 20 | 11, fail | -C/Fl43 1.044 (1.020 to 1.068) | 0.928 | 10 |
| Plan 2 variant form 1 (SAM encoder + forest) | 10, fail | +C/Fl43 1.053 (1.035 to 1.073) | 0.926 | 9 |
| SAM 3 plant | 10, fail (all 5 failing pairs from the one missed plant; 15 without it) | -C/Ze96 0.895 (0.698 to 1.001) | 0.955 (flattered: reference started as SAM 3 drafts) | 9 |
| Blue margin 10 | 5, fail | -C/Fl43 1.089 (1.055 to 1.124) | 0.887 | 5 |
| Rule A | 1, fail | -C/Fl55 1.088 (1.046 to 1.131) | 0.886 | 2 |
| Grow from cores | 2, fail | -C/Fl43 1.184 (1.123 to 1.254) | 0.787 | 1 |

**The reference decides which method looks unbiased.** On the 10 plants Aaron outlined both ways, the corrected SAM 3 draft was 4.7% larger than the outline drawn from scratch (90% interval 3.0 to 6.5%; per plant -0.1% to +11.9%, largest on the two small Fl43 plants); SAM 3's raw draft was 7.3% larger on average, so correcting removed about a third of the overshoot. Against the corrected drafts the forest's r rises with plant size (+0.128 per tenfold area, 0.035 to 0.217) and form 2's is flat (-0.004, -0.047 to 0.025); against the from-scratch outlines it is the other way round (forest +0.014, -0.051 to 0.113; form 2 -0.125, -0.165 to -0.067). The Soil groups differ in plant size (+C to Fl43 0.38 decades), so a size trend becomes a gap between groups. This test cannot say which of the two has less group bias; outlines drawn from scratch, with no draft shown, on a new mixed experiment would.

![Exp 18 test: the 10 plants outlined both ways; method area / outline area against plant size, forest and SAM 2.1, against each outline](../../docs/figures/663-exp18-test/which-outline-v2.png)

*Figure: the same 10 plants, two outlines each. Top: plan 2 v1 (forest); bottom: form 2 (SAM 2.1, last stage trained). Left: against Aaron's corrected SAM 3 draft; right: against his outline drawn from scratch. Dashed line: least-squares fit of the ratio against log10(from-scratch outline px); grey band ±5%. Made by `exp18test/plot_which_outline.py docs/figures/663-exp18-test/which-outline-v2.png` (version 2: plain names and a key added, same numbers; `which-outline.png` is the first version, left as committed) from `runs/exp18test/draft_pull.csv` and `items_<m>.csv`. The folder is renamed to the section number when this draft is folded into `docs/metrology-log.md`.*

**Use this figure in the #663 write-up and in the PMI presentation (Aaron, 2026-12-15).** It is the clearest picture of why a hand reference that started from a machine draft can favour methods shaped like that draft.

**What this test does not cover (for the #663 write-up, the PMI presentation and the final report; Aaron, 2026-12-15).**

1. **One photo.** All 60 plants come from capture 33918 (13 Nov 2026 13:14 UTC). Whether the group bias stays the same as plants grow, or between day and night photos, is not tested.
2. **Blue mats only.** Every exp 18 plant sat on a blue mat. The grass and gray-green backgrounds of exp 5 are not in this test; on exp 5 form 2 had mean IoU 0.874 on gray-green and 0.645 on grass.
3. **Soil groups only.** The 6 groups are the Soil column of the exp 18 layout; the nutrient and bacteria treatments are pooled inside each and not tested separately.
4. **The reference is not independent of the methods.**
   - 59 of the 60 reference outlines started as SAM 3 drafts. This favours methods shaped like SAM 3, form 2 among them (figure above).
   - 19 of the 60 plants were also in log 61, whose data was in view when some settings were chosen: the blue margin 20 constant, rule A and plan 2 v0's settings.
   - Aaron had outlined some of the same plants on 12 Nov.
   - The retrained models (plan 2 v1, forms 1 and 2) left out all 60 test plants.
5. **Other written tests still fail.** Plan 2 v1, form 1 and form 2 fail the steadiness tests (T1) and the mat tests (M1, M2, L1, L2) of the exp 5 scoring. Form 2 reads the 55 mm mat square 110% large. Passing this bias test does not make either method ready to use.
6. **SAM 3 missed one plant completely** (tray 4, cell D1, -C); it is the only method that missed a whole plant, and that plant alone causes all 5 of its failing pairs.

**What would settle the question.** A new mixed experiment set up as the test: plants picked before any method is run, outlined from scratch with no draft shown.

**Statement supported by this test.** On one exp 18 photo, one method (SAM 2.1 with its last stage trained on hand outlines) kept all 15 Soil-group pairs within ±5%. The reference outlines started as SAM 3 drafts, which favours that method, so this is evidence that unbiased segmentation of a mixed experiment may be possible, not a demonstration that it is.

Label: development check.

## Speck filter for the forest: method, written before any filtered number is computed (development check)

**Why.** Plan 2 v1 and form 1 fail T1 (the 1-minute change) only in the cell band under 1 mm²: 1.16 and 1.10 times grow's noise. In the plant bands (50 to 1,000 mm²) their noise is 0.48 to 0.62 times grow's. The cells under 1 mm² are empty cells or cells holding a few stray pixels, and the noise there comes from specks that appear and disappear between photos a minute apart.

**Based on seen results (Aaron, 2026-12-15).** This whole speck filter test exists because the final scoring was seen: the T1 failure in the band under 1 mm² prompted it. Any improvement it shows is a development check made after the fact, not a pre-registered test result.

**Aaron's decisions (2026-12-15).**
- The rig reports individual plant areas, and only cells with plants matter. Noise in empty cells is not a concern.
- Losing tiny seedlings at the start of an experiment is accepted in exchange for less noise. The camera barely resolves them to a human either.
- Of the two filters offered (a larger minimum patch size, or keeping only the largest patch per cell and what lies near it), use the larger minimum patch size. It cannot remove a large leaf that shows as a separate patch.

**T1 on plant cells (reading changed after the results were seen, Aaron's decision).** From now on T1 is judged on the bands of 1 mm² and above, with the n >= 30 and 1.10 x grow rules unchanged. This reading was set after the final scoring was seen, and it is labelled that way wherever it is used. Read this way, the existing final-scoring numbers give: plan 2 v1 pass (all plant bands 0.51 to 0.62 x grow), form 1 pass (0.48 to 0.60 x), form 2 fail (20-50 mm² 4.27 x, 50-100 2.05 x, 200-500 7.71 x). The verdicts written before the run (T1 fail for all three) stay in the record unchanged.

**Method (written before any filtered number is computed).**
1. **The setting.** MIN_MM2, the smallest plant patch kept, now 0.5 mm². Candidates: 0.5, 1, 2 and 4 mm². The forest itself is not retrained: the filter acts on its mask only.
2. **Choosing the value, on development data only.**
   - Use the 116 development items (86 older outlines and 30 corrections), with the out-of-fold predictions of the cross-validation already run (`plan2/cv_v1.py` folds), so no item is scored by a forest that trained on it.
   - Pick the largest candidate where mean IoU drops by at most 0.005 and median |r - 1| rises by at most 0.005, against 0.5 mm².
   - Seedling loss is reported, not limiting: the number of items whose mask becomes empty, and their outline areas.
   - No exp 5 or exp 18 test outline is opened for this choice.
3. **The steadiness check, on a day not yet used for steadiness.**
   - T1 on an exp 18 day other than 13 Nov, before the first harvest (16 Nov 14:30 UTC), and with no photo of that day in any training item. The agent names the day and checks those conditions before computing anything.
   - Run on plan 2 v1 with 0.5 mm² and with the chosen value, and on grow, with the same pairing rule as the final scoring (log 38.1).
   - Report every band. Judge plant cells (1 mm² and above) by the T1 rule.
   - Also report the share of plant cells whose area changes by more than the 1 mm² band's noise between the two settings, to show the filter touches specks, not plants.
4. **After the fact, labelled as such.** Rescore the exp 5 and exp 18 test outlines with the chosen value. Report the change in mean IoU, median r and the 15 exp 18 group pairs. These sets are already opened, so this only shows the filter does no harm. It is not a test result, and no setting is chosen from it.
5. **Form 1** shares the same filter and is reported beside plan 2 v1. **Form 2** is not filtered: its T1 failure is on plant cells, and specks are not the cause.

**Pass.** The filter is kept if, on the new day, plan 2 v1's plant-cell bands pass T1 and are no worse than without it, and the after-the-fact rescoring moves no exp 5 or exp 18 mean IoU down by more than 0.005.

**Not covered.** One extra day of one experiment. Seedlings in their first days are given up by decision. Whether specks matter on grass or gray-green backgrounds is not tested.

### Result (development check made after seeing results, 2026-12-15)

Full tables: `runs/speck/results.md` (not in the repo); code: `speck/`; picture: `scratch/663-segmentation-plans/speck.png`. This test exists because the final scoring results were seen.

- **Value chosen: MIN_MM2 = 4 mm2**, on the 116 development items out of fold (plan 2 v1, THR 0.4). Mean IoU 0.8750 at 0.5, 0.8752 at 1, 0.8758 at 2, 0.8764 at 4; median |r - 1| 0.0380 at every value. All four candidates meet the rule, so the largest was taken. Seedling loss: 0 of 116 items become empty at any candidate (smallest outlines 9.5, 9.6, 45.9 mm2).
- **Day: 14 Nov 2026** (10:00 to 12:00 UTC, 120 photos), named and checked before any new number: not 13 Nov, before 16 Nov 14:30 UTC, no photo of that day in any training item.
- **T1 on 14 Nov**, plant bands (n >= 30), ratio to grow, 0.5 then 4 mm2: plan 2 v1 50-100 0.91 then 0.93, 100-200 0.48 then 0.48, 200-500 0.67 then 0.67, 500-1000 0.01, 1000-5000 0.01. Form 1 the same within 0.03. Both pass T1 on plant cells before and after. The 0.001-1 mm2 band is empty at 4 mm2 (the speck cells become empty). Cells of 1 mm2 and above whose area changes between the two settings: plan 2 v1 68 of 15,853 (0.43%), 7 of them by more than the 1-5 mm2 band's noise (0.04%; that noise rests on 8 pairs); form 1 186 of 15,867 (1.17%), 4 by more than the noise (0.03%).
- **After the fact, exp 5 and exp 18 outlines, 0.5 against 4 mm2:** exp 5 mean IoU 0.7635 to 0.7634, median r 0.948 unchanged, 2 of 20 masks change; exp 18 mean IoU 0.9246 unchanged, median r 0.962 unchanged, no mask changes; the 15 group pairs stay at 11 passing, the same four failing (+C and -C against Fl43 and Fl55).
- **Verdict by the pass rule: pass.** Covers one day of one experiment; not tested on grass or gray-green backgrounds. Form 2 was not filtered.

**Decision (Aaron, 2026-12-16): the forest keeps MIN_MM2 = 4 mm² from now on** (plan 2 v1 and form 1; form 2 is not filtered). It replaces 0.5 mm² for any further use of the forest. The frozen records of earlier runs (`plan2/frozen.json`, `runs/exp18test/models/`) are not changed: every result scored before this date used 0.5 mm². The choice rests on the after-the-fact check above, one day of one experiment. Seedlings with a plant piece under 4 mm² read zero, which Aaron accepted (2026-12-15). Nothing in the app changes: `segmentation.py` is still the green threshold.

**Reporting the 1-minute noise (for the write-up, PMI presentation and final report).** Give it in mm² and as a share of the plant's area: forest about 2.0 mm² (about 1.3%) at 100 to 200 mm², 2.5 mm² (about 0.7%) at 200 to 500 mm², 3.5 mm² (about 0.5%) at 500 to 1,000 mm² (14 Nov 2026). Do not quote it as a ratio to grow above 500 mm² (0.01 there): grow's 1-minute change of 278 and 669 mm² in those bands comes from large jumps by grow itself (cause not looked at), and a ratio to it overstates the forest.

## Summary: the forest (plan 2 v1) against grow from cores, the app's method (2026-12-16; development check)

**For the PMI presentation and the portfolio (Aaron, 2026-12-16).** Collected from the sections above; no new measurement. Forest = plan 2 v1 (smallest kept patch 0.5 mm² in every row scored before 2026-12-16, 4 mm² from then on; the 4 mm² rescoring changed no row by more than 0.0001 IoU).

| Test | Forest | Grow | Source |
|---|---|---|---|
| Mean IoU with hand outlines, exp 5 (20 plants, outlined from scratch) | 0.763 | 0.650 | Final scoring |
| Mean IoU with hand outlines, exp 18 (60 plants, corrected SAM 3 drafts) | 0.925 | 0.787 | Exp 18 group-bias test |
| Exp 18 Soil groups, worst of 15 pairs (ratio of group mean r) | 1.051 (+C/Fl43) | 1.184 (-C/Fl43) | Exp 18 group-bias test |
| 1-minute noise on plant cells, 14 Nov, 100-200 / 200-500 / 500-1,000 mm² | 2.0 / 2.5 / 3.5 mm² (about 1.3 / 0.7 / 0.5% of the plant) | 4.2 / 3.8 / 278 mm² (669 at 1,000-5,000) | Speck filter, T1 on 14 Nov |
| Tray on blue mats, log 36, tray 4 / tray 5 (pass ±3%) | +3.7 / +8.3% | -22.6 / -21.9% | Final scoring, Mats |
| Squares moved from grey backing to blue mat, log 24.4, 10 / 20 / 40 / 55 mm (pass ±5%) | -18.2 / -10.1 / -5.3 / -2.6% | -23.5 / -12.7 / -6.2 / -2.6% | Final scoring, Mats |
| Potato plants, log 24, mean IoU / median r | 0.846 / 0.861 | 0.874 / – | Final scoring, L1 and L2 |
| Seconds per 12-tray photo | 9.8 to 10.0 s, CPU only, 16 threads on media-server (about twice as long with 8 threads in the first timing pass) | – | Final scoring, timing |

Reading: the forest is ahead of grow on every row except the potato set (log 24), where it is behind (0.846 against 0.874) and reads plants small (median r 0.861); the earlier forest (plan 2 v0) was not (0.891, 0.974), and the cause is not tested. Neither method passes the mat tests: both lose edge pixels on the blue mat, more the smaller the object. The forest needs no graphics card. Aaron (2026-12-16): the segmenter will run on a more powerful computer than the Pi, so Pi time is not a criterion; a desktop with a graphics card is acceptable. The exp 18 IoU row is against outlines that started as SAM 3 drafts (see the exp 18 test result for what that does), and every row is one experiment or one test set. Grow's 1-minute changes over 500 mm² come from large jumps by grow itself, whose cause has not been looked at; quote them in mm², not as a ratio.

Before a switch: the potato drop is checked, and running segmentation on a desktop is designed as its own task (photos sent from the rig, areas returned).
