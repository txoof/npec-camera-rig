# #668 plan: rig vs Helios on the same plants and tags (exp 18, D6, potato), iPhonotype slot for later

Drafted by an Opus planning agent 2026-12-18. Decisions marked OPEN are Aaron's.

**Label:** reference comparison (S3 a development check). No instrument is truth (log 35). Research only: nothing in `src/` changes. Scripts in `experiments/668-iphonotype/`, data in `~/temp.nobackup/npec-668-data/`, figures in `docs/figures/66.x/`. Section 66 is the next free log number (check main first).

**Aaron's decisions so far (2026-12-18):** iPhonotype deferred until Helios scans of the Dec plants exist. Helios plant area = Helios's own documented ExG method and numbers as delivered. Rig plant area = pixel forest (#666). Rule A (35.18) and grow secondary only. Neutral: no tool favoured.

## What the Helios export holds (answers log 35's "not yet read")

`~/temp.nobackup/helios-658/export/ME_2026_000_Wout/`, 115 files, 696 MB.

- `RGB2/Measurement/`: 42 PNGs 4112x3006 = 14 scans (7 trays x 2 dates) x 3: `_Original`, `_FishEyeCorrected`, `_FishEyeMasked` (new: corrected image with non-plant pixels black).
- `AnalysisParameters.xml`: ExG `4*G-3*B-R`, threshold 0.05 (35.4 used 0.1), median 10, MinSize 2000 px (~21 mm²), MinHoleSize 250, erosion 1, reflection reduction on, CropObjectsOnBorders on, random forest off, 9 colour classes.
- `RGB2/Analysis/` (72 files):
  - `Rgb_Morpho_Plant.xlsx`: 280 rows (14 scans x 20 positions A1-D5): AREA_PX, AREA_MM, PERIMETER, ROUNDNESS, ISOTROPY, COMPACTNESS, ECCENTRICITY, RMS, SOL. Helios's own per-plant areas (log 35.1 said these did not exist).
  - `Rgb_Color_Plant.xlsx`: per-plant share of 9 colour classes.
  - `PlantMask/`: 14 binary masks + 14 `.xsel` (plant polygons per position; Helios pixel size psx 0.1036, psy 0.1034 mm/px ≈ 9.66 px/mm). Tag gives 9.52-9.58 px/mm (35.1): ~1% length, ~2.3% area apart.
  - `TrayMask/`: 14 PNG + 14 `.xsel`, fixed polygons for 20 positions at camera position 140, ~676 px apart, A1 top-left. Tag at ~(737,495) is inside Helios A1.
  - `ColorSegmentedImages/`: 14 images.
- **Flag:** Helios A1 (tag cell) has nonzero area (tray 2688, 6 Nov: 52,921 px, 566.8 mm²). Exclude A1 and look at what was counted.

## Data model (third source slots in)

One long table `areas_long.csv`: `source, method, scale_source, date, view_id, view_time_utc, role (before|helios|after|iphon), tray_tag, cell, area_px, mm2_per_px, area_mm2, flags`. Plus `tags_long.csv`.

Adapters return views (image, UTC time, tray tag, cell polygons in px), named scales (tag, own calibration, depth), per-cell areas: `src_rig.py`, `src_helios.py`, `src_iphonotype.py` (stub; contract: 1920x1440 top stills, tag scale, per-plant height from `spatial/depth/*.depth.f32`, 230,400 B = 320x180 float32, to confirm). Later stages read only the long tables.

## Stages

### S0. Method text first
Metrology log section 66, "Rig, Helios (and later iPhonotype) on the same plants and tags, experiment 18". Decisions, sources and pairing (`round3-helios/bracket.json`; Helios file times are UTC+1, pairing by tag disappearing, 35.1), events (mats 6 Nov ~08:10 UTC; trays 1-3 harvested 16 Nov ~14:30 UTC), statistics and flag rules, declared figures, limits, answers to the open decisions. Note the frozen forest was trained on 56 plants from the 12 Nov before-photos (captures 32285, 32300; log 61, 64.13).

### S1. Decode Helios export: `helios_export.py`
Parse xlsx with zipfile+XML (no openpyxl) and `.xsel`. Check PlantMask px inside each TrayMask polygon = AREA_PX, and AREA_PX x psx x psy = AREA_MM. Map Helios A1-D5 to rig cells via the tag and `round3-helios/helios_grid.py`, check by green pattern (`diagnose.py`).
Out: `helios_export_check.csv`, `helios_cell_map.csv`, `helios_scale.csv`. Fig 66.1-a mapping; 66.1-b Original/Corrected/Masked/PlantMask side by side.

### S2. Common table: `sources.py`, `src_rig.py`, `src_helios.py`, `src_iphonotype.py` (stub)
Rig photos: `~/temp.nobackup/helios-411/rigphotos/` (7 bracket photos) and exp 18 stills in `~/temp.nobackup/444-reprocess-app/experiments/2026-10-22_df206967/stills/` (read only). Geometry/scale: 444 reprocess `rig.db`, `round3-helios/tray_positions.csv`. Dev rig has nothing for exp 18.
Out: `views.csv`, long-table schemas with unit tests.

### S3 (Output A). Helios area vs table position: `helios_position.py`, `helios_position_figs.py`
Primary: tray 7's 12 callipered squares x 2 dates = 24 readings vs calliper class mean, at image position; scales Helios-own and tag; masks 35.14's rule and Helios PlantMask. Secondary (only if a pilot finds both walls on ≥80% of 20 openings): 280 cell-opening widths X/Y vs 59.5 mm (`reference/trays.md`), rejects counted. Context: 14 tag reads at one spot = repeatability only (0.7% spread, 35.1).
Out: `helios_position.csv`. Fig 66.3-a frame map coloured by % error; 66.3-b % error vs radius with 0.1 mm calliper band.

### S4 (Output B). Same tag, rig vs Helios: `tag_compare.py`, `tag_compare_figs.py`
7 tags x 2 dates x (rig before, rig after, Helios corrected, Helios original) = 56 reads; rig repeat spread from lit non-excluded photos in the 30 min before each before-photo. Side (mean of 4 edges) and polygon area in px, converted with each instrument's own scale (rig app calibration mm²/px at tag position from rig.db; Helios psx/psy), vs calliper 39.95 mm (1,596 mm²). Tag scale reported only as px/mm (circular).
Out: `tag_compare.csv`. Fig 66.4-a side length per tray/date with calliper ±0.1 mm and rig 30-min spread; 66.4-b area % error strip plot; 66.4-c crops at same mm size (~4.9 vs 9.5 px/mm).

### S5 (Output C). Per-plant area: `rig_forest.py`, `helios_areas.py`, `plant_areas.py`, `plant_areas_figs.py`
Rig primary: pixel forest, recipe `663-segmentation-plans/plan2/p2method.P2`, threshold 0.4, 0.5 mm² specks, app cell rule; model per OPEN decision 1 (pattern `exp18test/retrain.py`). Before and after photos, both dates; rig calibration scale, tag scale beside.
Helios primary: AREA_MM as delivered mapped to rig cells; AREA_PX re-scaled by tag beside.
Secondary: rule A (`round3-helios/cores_compare.csv`, `per_tray_scale.csv`, reused), app grow from 444 reprocess rig.db. Optional: forest on Helios images, labelled out of domain.
Out: `plant_areas.csv` (240 plants = 7 trays x 2 dates x 19 cells, tray 7 squares excluded... check). Figs 66.5-a slope chart before→Helios→after; 66.5-b rig÷Helios−1 vs Helios area per method; 66.5-c median gap per pair and method; 66.5-d mask contact sheet.

### S6 (Output D). Flags: `flag_disturbance.py`, `flag_mats.py`, `flag_small.py`, `height_band.py`, `flags_figs.py`
- Disturbance: rig after÷before and Helios vs [before, after]; flag beyond the plant's own photo-to-photo noise (consecutive 1-min photos in the 30 min before; noise method 65.15). Fig 66.6-a.
- Mats: blue hue mask per cell in tray-tag frame, before vs after, area change and IoU, noise floor from two undisturbed photos; flagged cells checked by eye on a contact sheet. Fig 66.6-b.
- Small plants: cells where one source finds ≥1 mm² and the other none, binned by size; both ways (Helios MinSize 2000 px). Fig 66.6-c.
- Height: no measured height (Helios gives no point cloud for plants this short, 35.1). Sensitivity band 0.145%/mm over an assumed range labelled as a decision; iPhonotype depth fills `height_mm` later. Fig 66.6-d.
Out: `flags.csv`; flagged plants reported with and without in C.

### S7. Scorecard: `scorecard.py`
Fig 66.7: one row per source/method: tag error (B), position trend (A), median gap and spread (C), smallest plant found (D), disturbance exposure, height sensitivity, px/mm, run time. Then results into section 66, `docs/measurement-trust.md` if a step changes, CLAUDE.md area-map row.

## Open decisions (agent's recommendation)

1. **Forest model: DECIDED (Aaron 2026-12-18): use the current frozen #666 model, no retraining.** Caveat stated clearly in log and on figures: 12 Nov rig numbers are in-sample (model trained on 56 of those plants, captures 32285/32300); 6 Nov photos are out of sample (younger plants, different table positions). Exp 5 outlines are another species, not potato.
2. **Helios scale: DECIDED (Aaron 2026-12-18): both scales throughout.** Helios's own (psx/psy ~9.66 px/mm) and the tray-tag scale (9.52-9.58 px/mm, per image). Every table carries both; figures draw Helios-own as a filled marker and tag scale as a hollow marker in the same panel (no extra panels); quoted numbers give both ("X% (Helios scale) to Y% (tag scale)").
3. **Output A redefined: DECIDED (Aaron 2026-12-18).** A = tray-tag area measured in the chamber (rig) vs Helios vs calliper (39.95 mm, 1,596 mm2), by position on the CHAMBER table (not the Helios frame). The Helios-frame squares/cell-openings plan (old S3) is dropped. Figures: (a) chamber table map, each tag at its position (7 trays x 2 dates = 14), showing % error vs calliper for rig before, Helios (both scales), rig after; plus % error vs distance from rig image centre; (b) additional plot: per tag, before -> Helios -> after values against the calliper line. A and B merge.
4. **Output B scale: settled by 2 and 3.** Rig: its own app calibration at the tag position. Helios: both scales. Tag scale on the tag itself is circular, reported as px/mm only.
5. **Cell assignment: DECIDED (Aaron 2026-12-18):** each tool's own cells (Helios fixed position polygons with border cropping; rig app cell rule), plus one same-cell check applying one common cell outline to both.
6. **Height: DECIDED (Aaron 2026-12-18): not measured** (no height recorded at the 16 Nov harvest). Reported as unmeasured; figure shows reference lines for 10, 20, 30 mm of mean leaf height (0.145%/mm, +1.45/+2.9/+4.35%) instead of an assumed range. iPhonotype depth is the future height source.
7. **Flag thresholds: DECIDED (Aaron 2026-12-18):** from measured noise. Per plant, noise from the rig photos in the 30 min before it went to Helios (undisturbed); flag when before->after change exceeds it. Mats: noise floor from two consecutive pre-move photos. Every flagged cell checked by eye on a before/after picture.
8. **Helios A1: DECIDED (Aaron 2026-12-18):** A1 is left out of every plant comparison, and the report says it is ignored because it holds the tag, not a plant. Helios's A1 areas listed as a finding.

## Critical files
- `~/temp.nobackup/helios-658/export/ME_2026_000_Wout/RGB2/Analysis/Rgb_Morpho_Plant.xlsx`
- `~/temp.nobackup/helios-658/export/ME_2026_000_Wout/AnalysisParameters.xml`
- `experiments/round3-helios/bracket.json`, `flat_targets.csv`
- `experiments/663-segmentation-plans/exp18test/retrain.py`
