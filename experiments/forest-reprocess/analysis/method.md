# Method: treatment-group growth curves and bias against Helios, from the pixel-forest reprocess

Written 2026-12-21 17:26 UTC, before any result of this analysis was computed. Research only: nothing in the repo changes.
Results go in `results.md` afterwards, as computed, pass or fail. This file is not edited once results exist;
later changes are added as dated notes at the end. Label: *development check* (growth curves), *reference comparison*
(forest against Helios; Helios is not truth, metrology log 35.20).

## Inputs (all read only)
- Pixel forest results, one CSV per photo: `~/temp.nobackup/forest-reprocess/results/exp18` (2006 photos) and `results/d6` (1389).
  Only lit, not-excluded photos, one per 15 min (manifest rule). Frozen forest, trained on 56 plants of the 12 Nov
  experiment 18 before-photos (log 66.2): 12 Nov is in sample, 6 Nov is out of sample.
- The app's "grow from leaf cores" areas (`cell_reading.grown_area_mm2`, `holds='plant'`) for the same photo ids and the
  same (tray, cell) rows: experiment 18 `444-reprocess-app/rig.db`; D6 `forest-reprocess/prod/rig_d6_snapshot.db`. Opened with `mode=ro`.
- Experiment 18 treatments: `experiments/645-exp18-group-bias/data/treatment.csv` (copy of the researcher's xlsx; Tray_number
  = rig tray tag 1 to 7, Position = cell). D6: tag to Helios tray map (given by the experimenter, 2026-12-17) and `20261126_Helios_layout_file.xlsx`,
  as in `exp2-growth-curve/group_plots_exp2.py`.
- Forest against Helios: `npec-668-data/plants/plant_areas.csv` (experiment 18, 240 rows = 120 plants x 2 dates) and
  `npec-668-data/three-way/per_plant.csv` (D6, pair R-H).

## A. Growth curves (one figure per experiment, two panels)
Rules copied from 63.1 and the exp 2 script:
- Plant cells only (no A1 tag cell). Photos with an exclusion are already absent from the forest set; the grow panel uses the
  same photo ids and the same (photo, tray, cell) rows as the forest panel (the intersection), so the two panels differ only in the area column.
- A cell with any corner outside the 9152 x 6944 photo is dropped for that photo (corners from `cell_reading.corners`), both panels.
- Each cell is averaged within each UTC hour (up to 4 photos); group value = mean over cells, band = +/- 1 SD (ddof 1) over cells;
  nothing smoothed; square-root y axis, same y axis on both panels; number of cells per group in the legend.
- Panels: left "Grow from leaf cores (app's current method)", right "Pixel forest" (wording from the #663 names module). Group series saved as CSV.
- Experiment 18: groups = the `Soil` column of the treatment sheet: +C, -C, Fl43, Fl55, Gld12, Ze96. The sheet crosses soil with
  Nutrients and Bacteria, so a soil group holds 10 to 30 plants. Main figure: all plants of each soil group (cells with Soil "-" are the
  tag cells, left out). A second figure restricts to Nutrients=C and Bacteria=C (10 per group), the selection of 63.1 and log 61.
  Day 0 = 30 Oct 2026 00:00 UTC, as 63.1 (earlier photos are not plotted). Events: blue mats 6 Nov 08:10 UTC; trays 1 to 3 harvested 16 Nov
  about 14:30 UTC (cells dropped from 14:29); trays 4 to 7 harvested 23 Nov about 13:35 UTC. Decision: for trays 4 to 7 cells are dropped
  from 23 Nov 10:11 UTC (when handling starts, 63.1) instead of 13:35, since plants were being handled between; this departs from the brief's harvest time.
- D6 (experiment 2): groups = the prefix of the Helios plant name (FL43, MC, ZE96). **Assumption, to be confirmed (pending review):** prefix = soil,
  suffix (19, 20, 21, 23, Hyb007) = genotype line. A second D6 figure uses the full plant name (prefix x suffix, 15 groups), as the exp 2 script. Day 0 = 26 Nov 2026 00:00 UTC;
  mats 4 Dec 11:30 to 14:50 UTC. No harvest yet. Cells with no plant listed in the layout (tag 27) are dropped.
- Colour: one colour per soil group, from 63.1 for the six exp 18 soils. D6 FL43 and ZE96 take Fl43's and Ze96's colours (this too assumes
  the names are the same soils); MC gets a new colour. Method names and colours from `experiments/663-segmentation-plans/harness/names.py`.

## B. Forest against Helios by soil group
- Per plant r = forest area / Helios area, Helios's own scale and the rig's own scale (log 66.4 "own"), ln r. Plants with a zero area in either source are dropped and counted.
- Experiment 18 (`plant_areas.csv`: `rig_before_mm2_own`, `rig_after_mm2_own` over `helios_mm2_own`). Primary: 6 Nov before-photos (out of sample).
  Secondary: 12 Nov before-photos (in sample, flagged), and the after-photos of both dates. Groups = Soil, all 120 plants (6 groups); secondary the 60 Nutrients C, Bacteria C plants (log 61's selection).
- Statistics as log 61: one-way ANOVA of ln r over groups (Kruskal-Wallis as a check); for each group d = mean ln r in the group minus mean ln r of the others,
  Welch t, interval at 1 - 0.05/k with k the number of groups (99.17% for 6), reported as e^d - 1; each group's median r; the overall median r per date
  (reference: log 66 headline before -6.3%, after -2.2%). No verdict labels beyond "interval excludes 0".
- Figure: one panel per date, group median r with a 99.17% bootstrap percentile interval of the median (10000 resamples within group, seed fixed),
  horizontal line at the overall median, key on the chart.
- Grow against Helios: the same, with the app's `grown_area_mm2` at the same before and after capture, tray and cell, from rig.db, if present for the same rows.
- D6: `per_plant.csv` pair R-H holds rig forest (A) and Helios (B) per plant, own scale, smallest piece 4 mm2, one Helios date (16 Dec), two rig photos
  (10:00:50 headline and 11:15:50). Groups = name prefix (k = 3, 98.33%), same statistics, plus grow from the snapshot rig.db at the same photos if found.
  If any column does not mean this, it is reported and the section skipped.

## Not done
No new forest run, no change to the plan of either experiment, no area band. Tiny plants: no work chasing them. Cell counts, photos dropped and missing cells are reported in `results.md`.

## Dated notes
- 2026-12-21 (after the results, labels only, no number changed): the groups of experiment 18 are the codes +C, -C, Fl43, Fl55,
  Gld12, Ze96 in the column headed `Soil` of `experiments/645-exp18-group-bias/data/treatment.csv` (the column headed `Genotype`
  holds Hyb007 on every plant row). Figures and tables call them "treatment groups" instead of "soil groups"; what the codes
  mean is not documented (metrology log 67.4). The words "soil" in the text above are the column name or the wording of the
  time. Names of people were taken out of this copy of the file.
