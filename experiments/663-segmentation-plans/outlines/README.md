# Hand outlines of #663, recovered from disk (#715, metrology log 65.18)

The annotator's ImageJ/Fiji outlines behind logs 64 and 65. They were only in
`~/temp.nobackup/segmentation-plans/runs/` on media-server, deleted on 2026-12-19 between 23:00 and 23:15 UTC,
and were recovered from the disk's free space on 2026-12-20 by a read-only block scan (`../recovery/`).
Every file was cut back to the exact length ImageJ writes (`recovery/roifile.py`) and checked against values
logged before the loss (`recovery/check_outlines.py`: 11 checks, all pass).

| Folder | What | Log | Read by the scripts from |
|---|---|---|---|
| `exp5/` | the 20 exp 5 test outlines `plant01` to `plant20` | 64.8, 64.9 | `runs/step0/returned/output/rois.zip` (zip the 20 files, names as here) |
| `exp5/other-saves/` | a second save of `plant03` and `plant17`, 0.20% and 0.18% smaller; **not** the version scored (64.9's area of plant 17, 44462 px, is the main copy's) | — | not used |
| `corrections1/` | the 30 corrected outlines of round 1 (`cell01` to `cell30`, exp 5 training days), plan 2 v1's only exp 5 plant labels | 64.6 | `runs/plan2/returned_corr1/output/rois/` |
| `corrections1/drafts/` | the 28 SAM 3 drafts they started from (cells 08 and 10 were drawn from scratch), copied from the package in `scratch/` | 64.6 | — |
| `exp18-setB/` | the 70 outlines of exp 18 set B: 60 scored plants (59 corrected SAM 3 drafts, `item40` drawn from scratch) and 10 twins drawn from scratch | 64.14, 65.7 | `runs/exp18test/returned/output/rois/` |
| `exp18-setB/drafts/` | the 59 SAM 3 drafts, copied from the package in `scratch/` | 64.14 | — |
| `exp18-setB/twins.csv` | which scored item each twin is the same plant as, with tray, cell and Soil group | 64.14.2 | — |

`runs/` is `~/temp.nobackup/segmentation-plans/runs/` on media-server. `manifest.csv` lists each recovered file:
path, bytes, sha256, how it was found, and its byte offset on `/dev/sdc1` (for `exp5/`, the offset of the zip).

**What the checks show** (`python recovery/check_outlines.py`, values logged before the loss):
- set B: all 60 scored outlines give the `ref_px` of `experiments/d6-hybrid-repro/setB/items_grow.csv` exactly;
- set B twins: corrected draft against scratch outline +4.7% (mean of 10), +3.7% pooled, -0.1% to +11.9%
  (64.14.2);
- corrections: no draft for cells 08 and 10, draft to corrected IoU median 0.973, 22 of 28 above 0.95 (64.6);
- exp 5: plant 17 44462 px, plant 19 43815 px, plant 12 41810 px inside its crop (64.9).

**Twin pairing.** The key that named each item's plant (`runs/exp18test/key.csv`) was lost. `twins.csv` was
rebuilt from the package photos: each twin's crop is pixel-identical to exactly one scored item's crop, and
tray, cell and group are that item's row in `items_grow.csv`. The check of 64.14.2's numbers confirms it.

**Not recovered.** The keys of exp 5 (`runs/step0/exp5_key.csv`) and of the corrections (which tray, cell and
day each name is). The package `where/` pictures in `scratch/` show each crop's place in its photo, so the keys
can be rebuilt; not done. Round 2 corrections (`cell31` to `cell48`) were not found and were probably never
returned. Every hand label plan 2 v1 was trained on is now in the repo: these 30 corrections, log 61's 56
outlines (`experiments/645-exp18-group-bias/outlines/`) and log 33's 30
(`experiments/round3-classifier/data/corrected-20261110T1109Z/`).
