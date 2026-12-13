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
