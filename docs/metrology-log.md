# Metrology log of the NPEC camera rig

This is the log: every measurement, test method and result, with its source. For the case that
these measurements can be trusted, read `docs/measurement-trust.md` first.

**Status:** first draft 2026-10-05; raw-data sources, repeat counts and camera coverage added
2026-10-08; M2 acceptance on SN001 added 2026-10-14 (section 14). The camera was replaced on
2026-10-07 (old SN000, new SN001; section 8.2); current calibration and bands are the new camera's
from 2026-10-14. Section 13 says which results have
been repeated on SN001. Kept current as findings come in (CLAUDE.md, *Write up every
measurement*). Numbers marked **decision** are settings chosen by the project, not measurements.
Section 11 lists inconsistencies between project files that still need checking. Section 9
holds the M2 physical acceptance tests, run 2026-10-05 on SN000. Section 14 holds their repeat on
SN001 (method written 2026-10-09, run 2026-10-12 to 10-14; summary in 14.7). Current calibration
and bands: SN001, 2026-10-14, lens 6.05 (14.6). From 2026-10-16 each result carries a
label saying what kind of evidence it is: validation, reference comparison or development check
(section 12).

This document states every number the rig relies on to report plant canopy area and how far that
area can be trusted: what was measured, how, how often, the result, and what it does and does
not cover. It is written for a scientist without a background in measurement science
(metrology), and is meant as the basis for reports and a possible paper on the rig.

## 1. The principle

> Certainty is measured, never derived. If a number cannot be demonstrated with a ruler, a
> printed target, or a repeated observation, it does not ship.

The rig does not estimate its accuracy from a model of the camera and lens. It photographs printed
targets of known size, measured with callipers, and reports how far its own area readings of
those targets are off, position by position. Earlier attempts at this project modelled the camera
instead and never produced a working application.

## 2. How an area is measured

1. **Targets.** Calibration sheets carry square AprilTags (36h11 family). Each print run is measured
   with callipers; the current tags are 30.0 mm on a side.
2. **Calibration.** With the camera focus locked, the rig photographs sheets spread over the
   table. Each tag's apparent size in pixels, against its known size in millimetres, gives the
   scale (pixels per millimetre) at that spot. A smooth scale field is fitted across the image.
3. **Area.** An object's area in mm² is its area in pixels divided by the square of the local
   scale.
4. **Validation.** The sheets are moved to different trays and photographed again, 3 times. Each
   tag's area is computed with the calibration and compared with its true area. The spread of
   these errors in each tray slot is that slot's stated uncertainty (its *band*).

**Area error** throughout this document: (area read by the rig − true area) / true area, in
percent. A tag of true area 900 mm² read as 909 mm² has an area error of +1.0%. A change between
two area errors (for example +1.00% to +1.03%) is given in *points* (+0.03 points).

## 3. Physical references

| Quantity | Value | How measured | Date | Covers / does not cover |
|---|---|---|---|---|
| Calibration tag side | 30.0 ± 0.1 mm (readings X 30.10, 30.11, 29.96; Y 30.04, 29.96, 29.94; mean 30.018, SD 0.075, range 29.94 to 30.11) | Callipers, 3 tags (left, middle and right of one sheet), X and Y once each, outer edge to outer edge of the black border | 2026-09-21 (print of 2026-09-20, IDs 300 to 449) | That print run only. Every new print is measured again. ±0.1 mm on 30 mm is about ±0.67% in area |
| Corner tag side | 50.018 mm mean, SD 0.11 (X 50.09, 50.07, 49.92; Y 50.17, 49.87, 49.99) | Callipers, 3 tags, X and Y once each, as above | 2026-09-21 | Corner tags are used for the rig health check (tripwire) and table view, not for area |
| Sheet scale bars, nominal 180 mm | 30 mm sheet: 180.13, 179.91, 179.74 (mean 179.93, SD 0.20). 50 mm sheet: 180.10, 179.93, 180.06 (mean 180.03, SD 0.09) | Callipers, 3 readings of the bar on each of 2 sheets | 2026-09-21 | Confirms the sheets printed at 100% scale (both means within 0.04% of 180). The repeat readings of one bar spread over up to 0.39 mm, wider than the 0.1 mm resolution trusted (below) |
| Reference tag 500 side (60 mm, 36h11 ID 500, fixed at the north table edge) | 60.06 mm mean, SD 0.04 (Y 60.07, 60.05, 60.10, 60.05; X 60.01, 60.05, 60.00, 60.13) | Callipers, 8 readings, remeasured with care | 2026-10-06 | Supersedes a first set the same day (59.58 to 60.26, mean 59.94, SD 0.22; commit `8f77e8d`). Placed 2026-10-06 at the supervisor's suggestion as a static target |
| Callipers used for every reading in this table | NEIKO callipers; no model or serial number available | Stated by Aaron | 2026-10-08 | Not checked against a reference standard. The only independent check: the steel tape and the callipers agree on the sheets' 180 mm scale bars (section 9.2) |
| Calliper resolution trusted | 0.1 mm | **Decision** | | Readings are not used beyond 0.1 mm |
| Sheet-to-sheet difference | up to about 0.7% in area between sheets that both measure 30.0 mm | Fit residuals, 6 pages, 3 sessions | 2026-09-30 to 10-01 | `reference/arducam-central-error-2026-10.md` |
| Tray heights, table surface to the top edge of the tray | Black tray 40 mm; 4x5 tray 105 mm; 4x4 tray 150 mm; 1x1 tray 175 mm | Tape measure, by Aaron, one reading per tray, given in cm (4, 10.5, 15, 17.5) | 2026-10-09 | One tape reading each, so a few mm either way. For the black, 4x4 and 1x1 trays the top edge is the growing-medium height (Aaron, 2026-10-09). The 4x5 is the exception: see the next row. Correction, 2026-11-02 (#327): the "4x4 tray" is a 2 x 2 tray (4 cells, 4 plants), a mislabel (Aaron, 2026-10-29); its height is unchanged |
| Growing medium height, 4x5 tray | 100 mm above the table surface; the tray lip stands 5 mm above the growing medium | Callipers, the 100 mm "normal tray" value of the height test (section 4); Aaron confirmed on 2026-10-09 that it is the growing-medium height and that the lip stands 5 mm proud of it | 2026-10-01 (callipers), 2026-10-09 (confirmed) | The height used for the 4x5 tray on the experiments page. Only the 4x5 has a lip above the growing medium |

**Where the calliper readings are.** The 2026-09-21 readings were typed by Aaron into a table and
given to a Claude Code session (2026-09-21 07:36 UTC), and given again on 2026-09-29 with the
mean rounded to 30.0 mm. The 2026-09-29 date in earlier versions of this log and in CLAUDE.md is
that second date; the measurement was made on or before 2026-09-21 (calibrations from 2026-09-21
12:12 UTC already used 30.02 mm). No other copy exists; this table is the record. The tag 500
readings were given the same way on 2026-10-06. The table does not record which 3 tags were
measured, only that they were at the left, middle and right of the sheet.

**Tray heights: lip and growing medium.** The height test of 2026-10-01 (section 4) used "normal
trays 100 mm, tall tray 175 mm", by callipers. The tape readings of 2026-10-09 gave 105 mm for the
4x5 (normal) tray. Aaron resolved the difference the same day: 100 mm is the height of the growing
medium, the height that matters for area because the plants start there, and the tray's lip stands
5 mm above it. The tape reading was to the lip.

Why tag size matters most: on the previous rig, trusting the 30 mm printed on the box (the tags
measured 29.3106 mm) caused about 4.7% area error, larger than any other source. The lesson is to
measure every printed sheet.

## 4. Camera and geometry

| Quantity | Value | How measured | Date | Notes |
|---|---|---|---|---|
| Camera | Arducam 64MP, serial SN001 from 2026-10-07 (SN000 before) | Serial as given by Aaron | 2026-10-07 | Replaced; comparison in section 8.2 |
| Image size | 9152 × 6944 px | Camera configuration | | Arducam 64MP |
| Scale at tray height | 4.858 px/mm mean (replacement camera, lens 6.04); old camera 4.85 px/mm at the image centre (2026-10-05) | Calibration fit, 355 tags, 08:18 UTC calibration | 2026-10-08 | About 0.21 mm per pixel; earlier calibrations 4.5 to 4.8 |
| Scale on the table surface | 4.52 px/mm (at the image centre), 6.79% below tray height in length, 15.1% in area | Calibration fit, 355 tags on the table, same camera position | 2026-10-05 | At 0.145% of area per mm this corresponds to about 100 mm of height (derived, not taped) |
| Camera height above the table surface | about 1482 mm, a best estimate, not a precise value | Tape measure, by Aaron, without touching the camera (stated as "around 148.2 cm", 2026-10-01 08:38 UTC). A good-faith estimate: the point on the camera measured to and the uncertainty were not recorded | 2026-10-01 | Old camera SN000, before the swap. Not re-measured since. The table-to-tray scale change (row above) is consistent with it |
| Height above tray top | about +0.145% area per mm for small heights (model); over a 75 mm step the model gives 11.8% and the one test 11.2% to 12.0% | See *The height test* below | 2026-10-01 | Bands cover flat objects at tray-top height only. Plant height adds to the uncertainty (section 7) |
| Perspective across the table | corrected by the scale field; positions mapped with a four-corner homography | Saved calibration frames | 2026-09-22 | Perspective within the table plane is modelled; lens distortion is not (section 10) |

**Label: development check** for the two scale rows (from calibration fits). The camera, image
size, camera height and perspective rows carry no label: they are camera details, a reference
measurement and method (section 12). The height row is the height test below.

**Label: development check** for the height test. The tall tray's reading is compared with a
prediction worked out from the camera and tray heights, not with a second measurement of area.

**The height test (2026-10-01, old camera SN000).** One tray 75 mm taller than the others (Aaron:
the tall tray is 175 mm, the normal trays 100 mm, both measured with callipers) was put in 3 slots in
turn, one validation round each: North 2, North 4, South 6. Lens 6.18, locked. Validation session
`20261001T082459271029`, calibration `20260930T094710139674` (the one current at that time,
identified by time). The sheets on the tall tray read 11.2% to 12.0% large.

*Prediction.* A camera at height H sees an object at distance D below it at a scale proportional
to 1/D, so area goes as 1/D². With H = 1482 mm (the tape-measure estimate, not a precise value), the normal tray top is 1382 mm from the camera and
the tall one 1307 mm: (1382 / 1307)² = 1.118, so 11.8% large. The figure **0.145% per mm** used in
this log is the slope of this model at tray-top height (2 / 1382 mm), the figure for small
heights; it is derived from Aaron's heights, not measured on its own. The effect grows as an object
comes nearer the camera, so over a larger height the average per mm is higher: over 75 mm the
model's 11.8% is 0.157% per mm. The test read 11.2% to 12.0% (0.149% to 0.160% per mm on
average), so it agrees with the model's prediction. For a plant tens of millimetres tall, the
larger average applies.

*What is stored.* The session's summary file is not in `/var/lib/npec-rig/calibration/validations/`;
the per-slot results are not stored anywhere. The 3 photos remain:
`/var/lib/npec-rig/captures/2026-10-01/082504_362942`, `082555_100396`, `082647_630918`. The
11.2% to 12.0% range comes from the session's report at the time (the chat record of that session
gives the low end as 11.3%).

*Covers.* One test, one camera (SN000), one height step (75 mm), 3 slots, one round each. The model
depends on the camera's height above the table, not on which camera unit is fitted.

## 5. Calibration

**Label: development check**, every result in this section: the residuals, their repeatability
between calibrations and the area-shape check test the calibration's own fit. The ImageJ area
check is in 5.1.

Current calibration (`20261008T081832283098`, 2026-10-08 08:18 UTC, replacement camera SN001,
lens position 6.04, 30.0 mm tags, 355 tags, 4 corner tags): scale field residual 0.50% (standard
deviation of the tags' scale about the fitted field). Made after the camera swap and the removal of
packing foam from the new camera (section 8.2). Its validation: section 8.2, "Recalibration after
the foam came off".

Before the camera swap: calibration `20261005T141101923639`, 2026-10-05 14:11 UTC, lens position
6.27, 30.0 mm tags, 355 tags, 4 corner tags: scale field residual 0.52%, holdout coverage error
0.4%.

It replaced the 07:11 UTC calibration (lens 6.15, also 0.52%), which no longer fitted after the
camera was knocked and re-framed in the roll test (section 9.3).

**How repeatable the residual is.** Each calibration is stored as
`/var/lib/npec-rig/calibration/<id>.json` (residual in `scale_field.residual_std_pct`). The file
does not record which camera made it, so the camera is assigned by date. Counting only calibrations
with the sheets on the trays and the current 30 mm sheets:

| Camera | Calibrations | Dates | Residual |
|---|---|---|---|
| SN000 | 8 | 2026-09-29 14:34 to 2026-10-05 14:11 UTC | 0.516% to 0.700% |
| SN001 | 3 (`20261007T114505498348`, `20261007T122200583188`, `20261008T081832283098`) | 2026-10-07 to 2026-10-08 | 0.491% to 0.503% |

Earlier calibrations (58 between 2026-09-21 and 09-28, sheets on the table, some with the old
rig's 29.3106 mm tag size) gave 1.48% to 2.01% and are not comparable. The holdout coverage error
(0.4%) quoted for `20261005T141101923639` is not stored in its file; its source was not found.

| Quantity | Value | Basis |
|---|---|---|
| Fitted scale field | a tilted plane over the image | **Decision**, simplest shape for a camera looking down at a slight angle |
| Local uncertainty claimed by the calibration | spread of the 5 nearest tags' residuals | **Decision** (k = 5); heatmap uses k = 40. Found too small in 7 of 12 slots (section 9.4). **Decision 2026-10-05:** removed from what the operator sees; the validation band (section 6) is the uncertainty |
| Area-shape check | worst tag -0.45%, mean -0.05% | 17 calibration frames, 2104 tags, 2026-09-21. Squaring a length scale is adequate for area at this level |
| Calibration needs focus locked and all 4 corner tags visible | | **Decision**. The focus check can be overridden. The 4 corner tags can not: a calibration is refused without them (**decision 2026-11-29**, section 31.5; before that both were overridable) |

### 5.1 ImageJ area check (2026-09-29, old camera SN000)

**Label: development check.** The ImageJ scale was set on a printed tag and the outlines were
traced by hand, so a wrongly printed sheet would affect both methods alike.

**Question.** Does a count of tag pixels made by hand, outside the rig, agree with the areas the
rig reports for the same tags?

**Method.** Aaron, 2026-09-29. In one photograph, 27 calibration tags (30 mm) were outlined by hand
in ImageJ as four-corner polygons: 3 tags at each of 9 positions (the image centre, the 4 edge
midpoints and the 4 corners of the frame). The scale was set on one tag near the image centre,
across its X side: 4.4706 px/mm (30 mm = 134.12 px). ImageJ gave each tag's area, perimeter and
Feret diameter (the longest distance across), compared with the nominal values of a 30 mm square:
900 mm², 120 mm and 42.426 mm. ImageJ's area for a polygon is the count of pixels whose centres
lie inside it. The outlines were then matched by position to the tags the rig detected (all 27
within 1.3 px), and the rig's area for each was compared with 900 mm² as well.

**Conditions.** Photo `captures/2026-09-29/122649_225311` (under `/var/lib/npec-rig/`), 12:26:49
UTC, old camera SN000, focus locked at lens 6.24, exposure 2702 µs. Rig calibration
`20260929T122605739060`, 30.0 mm tag size, made from a photo of the same tags taken 43 s earlier.
It is not among the 8 SN000 calibrations counted in section 5, which start at 14:34 UTC that day.
All 17 sheets in the photo are full scale, each checked by Aaron (2026-10-16). Whether the sheets
lay on the table or on the trays is not recorded.

**Table E2, as recorded by Aaron** (second pass; errors against the nominal values, in %):

| Tag | Area (mm²) | Perimeter (mm) | Feret (mm) | Area error | Perimeter error | Feret error |
|---|---|---|---|---|---|---|
| center0 | 913.066 | 120.865 | 42.852 | 1.452 | 0.721 | 1.003 |
| center1 | 919.871 | 121.318 | 42.899 | 2.208 | 1.098 | 1.114 |
| center2 | 917.419 | 121.141 | 42.858 | 1.935 | 0.951 | 1.017 |
| n0 | 952.793 | 123.474 | 43.659 | 5.866 | 2.895 | 2.905 |
| n1 | 973.157 | 124.593 | 44.090 | 8.129 | 3.828 | 3.921 |
| n2 | 954.494 | 123.588 | 43.738 | 6.055 | 2.990 | 3.091 |
| ne0 | 929.327 | 121.861 | 43.299 | 3.259 | 1.551 | 2.057 |
| ne1 | 955.045 | 123.595 | 43.896 | 6.116 | 2.996 | 3.464 |
| ne2 | 931.179 | 122.191 | 43.418 | 3.464 | 1.826 | 2.337 |
| e0 | 969.955 | 124.679 | 44.182 | 7.773 | 3.899 | 4.138 |
| e1 | 965.952 | 124.331 | 44.094 | 7.328 | 3.609 | 3.931 |
| e2 | 968.604 | 124.518 | 44.269 | 7.623 | 3.765 | 4.343 |
| se0 | 937.533 | 122.478 | 43.854 | 4.170 | 2.065 | 3.365 |
| se1 | 953.694 | 123.490 | 43.696 | 5.966 | 2.908 | 2.992 |
| se2 | 956.246 | 123.923 | 44.050 | 6.250 | 3.269 | 3.827 |
| s0 | 965.202 | 124.281 | 43.994 | 7.245 | 3.568 | 3.695 |
| s1 | 978.961 | 125.167 | 44.425 | 8.773 | 4.306 | 4.711 |
| s2 | 963.450 | 124.161 | 43.972 | 7.050 | 3.468 | 3.643 |
| sw0 | 930.728 | 122.170 | 43.312 | 3.414 | 1.808 | 2.087 |
| sw1 | 937.333 | 122.054 | 43.391 | 4.148 | 1.712 | 2.274 |
| sw2 | 941.235 | 122.592 | 43.866 | 4.582 | 2.160 | 3.393 |
| w0 | 961.799 | 124.071 | 44.210 | 6.867 | 3.392 | 4.204 |
| w1 | 959.248 | 123.888 | 43.851 | 6.583 | 3.240 | 3.358 |
| w2 | 972.106 | 124.719 | 44.342 | 8.012 | 3.932 | 4.515 |
| nw0 | 940.935 | 122.659 | 43.459 | 4.548 | 2.216 | 2.434 |
| nw1 | 941.886 | 122.954 | 43.655 | 4.654 | 2.462 | 2.896 |
| nw2 | 941.386 | 122.733 | 43.444 | 4.598 | 2.278 | 2.398 |

Checked against the saved outlines (2026-10-16): counting pixels as ImageJ does, every tag's area,
perimeter and Feret give 4.4706 px/mm, so the table comes from these outlines at one scale.
*Exception: the sw1 perimeter does not match its outline.* At 4.4706 px/mm the sw1 outline
measures 122.58 mm, not 122.054 mm. Its perimeter error (1.712%) was worked out from 122.054, so
the value was there before the error column. Cause not found. The sw1 area and Feret fit normally.
The number is given as recorded.

**Result.** Area error against 900 mm², mean of the 3 tags at each position:

| Position | ImageJ | Rig |
|---|---|---|
| Centre | +1.87% | -3.53% |
| North edge | +6.68% | +1.57% |
| North-east corner | +4.28% | -2.28% |
| East edge | +7.57% | +0.01% |
| South-east corner | +5.46% | -1.25% |
| South edge | +7.69% | +2.36% |
| South-west corner | +4.05% | -1.09% |
| West edge | +7.15% | +0.79% |
| North-west corner | +4.60% | -1.51% |
| All 27 tags, mean (SD) | +5.48% (2.03) | -0.55% (1.93) |
| Range | +1.45% to +8.77% | -4.05% (center0) to +3.07% (s1) |

The two methods follow the same pattern across the frame (correlation 0.90 over the 27 tags,
0.90 over the 9 positions): the centre lowest, the edge midpoints highest. ImageJ reads higher by
6.03 points on average (SD 0.89, 4.39 to 7.67).

**Where the 6 points come from.** Two parts, each measured from the saved files:

- *Tracing.* In pixels, with no scale involved, every hand outline is larger than the rig's tag,
  by 3.37% in area on average (SD 0.82, 1.73% to 4.90%). Along the middle 60% of each side, the
  outlines sit 0.79 px outside the edge at 50% brightness on average (SD 0.25, 0.28 to 1.34 px); the
  rig's tag corners sit 0.35 px inside it.
- *Scale.* ImageJ's single scale, 4.4706 px/mm, is below the rig's fitted scale field at the image
  centre, 4.5286 px/mm (x 4600, y 3670), about 2.6% in area. The scale measured from the 3 centre
  tags themselves is 4.4487 px/mm (4.4373, 4.4513, 4.4576), 0.5% below ImageJ's. So the fitted
  field lies 1.8% above the centre tags' own scale, about 3.5% in area: the central low reading
  (section 7). The centre tags' scales come from the rig's detected corners, ImageJ's from a line
  drawn by hand; which tag that line was drawn on is not recorded, so the 0.5% between them is
  not split further.

**The rig's confidence figure.** Rebuilt from the calibration file (the spread of the 5 nearest
calibration tags' residuals, turned into area; the claim section 9.4 later found too small and
that was removed): 16 of 27 tags read within it and 11 beyond. Worst: center0, -4.05% against
3.47%; largest excess: ne0, -3.71% against 2.02%. These tags built the calibration, so this is a
best case.

**The rejected first pass.** An earlier set of outlines, `ROI_Calibration Image_142533_041268.zip`,
was made on photo `captures/2026-09-28/142533_041268` (2026-09-28, 14:25:33 UTC, from its record),
which had sheets printed at 96% scale on the table. It is not used. Its outlines `se1-1` and `se2-1` are tags s1 and s2 under the wrong names.

**Raw data** (on the Pi, read only). The photo and its record (above). The outlines:
`/home/pi/scratch/ROI_Calibration_Image_122649_225311.zip` (`c0` to `c2` are center0 to
center2). The comparison, `/home/pi/scratch/imagej-comparison-2026-09-29/`: `run.json` (the
calibration), `compare.py`, `compare.out` and `comparison.csv` (matching and per-tag errors),
`check.py` and `check.out` (the confidence figure), `edges.py`, `edges.csv`, `rois.py` and
`crop_*.png` (the tracing offset). Summary: `/home/pi/scratch/122649-rig-figures.md`
(2026-10-02). Check of the table against the outlines: `/home/pi/scratch/imagej-check-179/`
(`roi_mask_check.py`, `table_e2.md`, 2026-10-16).

**Open points.**

- The corners read lower than the edge midpoints by both methods (ImageJ +4.05% to +5.46% against
  +6.68% to +7.69%; rig -2.28% to -1.09% against +0.01% to +2.36%), although the corners are
  further from the centre. Not explained.
- Tags s2 and sw2 both read as ID 351, at different positions: probably two sheets carrying the
  same ID. Not checked.
- The sw1 perimeter does not match its outline, cause not found (above).

**Covers / does not cover.** One photograph, one rig state (SN000 on 2026-09-29, before the camera
swap of 2026-10-07), 30 mm tags on the calibration sheets, and the same tags the calibration was
built from. Not plants, not other tag sizes, not SN001, not targets placed after calibration.

## 6. Validation and the per-slot bands

**Method.** After calibration, the operator moves each sheet to a different tray, leaving the trays
in place, and the rig photographs the table. This is one round. 3 rounds are required
(**decision**). A round counts only if at least 50% of tags moved more than 5 mm, so the same
layout is not counted twice (basis: a real shuffle moved 83% to 90% of tags; an untouched table
moved 0%). The calibration photograph is never a round, because the scale field was fitted to
those same tags. From 2026-10-07 the counted rounds should span at least 20 minutes, first to
last, with the chamber door closed for every round (**decision**, Aaron 2026-10-07; basis: run 3j
in section 8.1 found readings rising and falling on a cycle of about 19 minutes, and an open door
disturbed Control A). A shorter spread is not blocked: the session records its span
(`round_span_minutes`, `short_span`) and its status says "rounds spread over N min, under the
recommended 20". Counted rounds should also be at least 10 minutes apart (**decision**, Aaron
2026-10-07, first set at 6 and changed to 10 the same day so the rounds fall at 0, 10 and 20
minutes; with a cycle of about 19 minutes the first and last round then see nearly the same point
of it, so 3 rounds sample about 2 points of the cycle, and the cycle length varies with the
experiment): the page counts down to the next round and asks before a sooner one, and a session
with a shorter gap records it (`shortest_gap_minutes`, `short_gap`) and says "rounds N min apart,
under the recommended 10". The door cannot be detected by the rig; the operator confirms it for every round.

**The band.** For each tray slot, the band is the 95th percentile of the absolute area error of
all tags in that slot over all counted rounds: 95% of the tags read within that distance of
their true area. Fewer than 10 tags in a slot gives "not measured" (**decision**).

Every validation session is stored as `/var/lib/npec-rig/calibration/validations/<session>.json`,
with each round's tag errors.

**Label: validation**, every set of bands below (SN000 on 2026-10-05 twice and 2026-10-07, SN001
on 2026-10-08): routine validation sessions.

**Current bands, replacement camera SN001** (session `20261008T081846523784`, calibration
`20261008T081832283098`, lens 6.04, rounds at 08:20, 08:32 and 08:43 UTC, 23.6 minutes first to
last, door closed; 86.5%, 76.9% and 73.5% of tags moved; 30 tags per slot per round except one
slot of 25 in each round, so 85 to 90 per slot): ±1.3% (South 5) to ±2.7% (South 4); median of the
slot medians -0.14 points; per-slot table in section 8.2, "Recalibration after the foam came off".
This is one validation session; how much a slot's band changes between sessions is shown by the
two SN000 sessions of 2026-10-05 and 2026-10-07 below (up to 1.5 points, North 1).

**Bands of the old camera SN000 on 2026-10-05** (session `20261005T141310628479`, calibration
`20261005T141101923639`, lens 6.27, 3 rounds at 14:13, 14:14 and 14:15 UTC, 92% to 96% of tags moved, 85 to 90 tags per slot;
spread over 1.5 minutes, under the recommended 20, so these bands do not include the 19-minute
cycle of run 3j):

| Slot | Band | Median error | Slot | Band | Median error |
|---|---|---|---|---|---|
| North 1 | ±1.77% | -0.30 | South 1 | ±2.22% | -0.69 |
| North 2 | ±1.86% | +0.51 | South 2 | ±1.58% | +0.38 |
| North 3 | ±2.64% | -0.39 | South 3 | ±2.44% | +0.16 |
| North 4 | ±2.93% | -0.62 | South 4 | ±1.97% | +0.35 |
| North 5 | ±1.73% | +0.21 | South 5 | ±2.16% | -0.21 |
| North 6 | ±2.22% | +0.03 | South 6 | ±2.11% | -0.72 |

Slot medians moved at most 0.9 points between rounds (limit 2.5).

**Earlier bands, same day** (session `20261005T071549445423`, calibration of 07:11 UTC, lens 6.15,
3 counted rounds, 85 to 90 tags per slot; superseded when the camera moved):

| Slot | Band | Median error | Slot | Band | Median error |
|---|---|---|---|---|---|
| North 1 | ±2.12% | +0.13 | South 1 | ±1.89% | -0.01 |
| North 2 | ±1.94% | +0.71 | South 2 | ±1.63% | +0.45 |
| North 3 | ±2.69% | -0.18 | South 3 | ±2.25% | +0.52 |
| North 4 | ±3.36% | -0.48 | South 4 | ±2.38% | +0.38 |
| North 5 | ±1.43% | +0.00 | South 5 | ±1.51% | +0.09 |
| North 6 | ±2.98% | -0.53 | South 6 | ±1.78% | +0.04 |

Two calibrations and validations on the same day, at different camera positions and lens
positions, gave bands of ±1.43% to ±3.36% and ±1.58% to ±2.93%.

The bands belong to one calibration at one locked lens position. A new focus position means a new
calibration and validation.

**Validation of 2026-10-07, the first with rounds spread over time** (session
`20261007T070451149884`, same calibration `20261005T141101923639`, lens 6.27, chamber door closed;
rounds at 07:05, 07:14 and 07:26 UTC, 20.9 minutes first to last, shortest gap 9.6 minutes (the
10-minute gap was set while this session ran; the countdown then showed 6, so its status reads
"rounds 9.6 min apart, under the recommended 10"); 94%, 97% and 80% of tags moved; 80 to 90 tags
per slot). This is the old camera's last validation and the baseline for section 8.2.

| Slot | Band | Median error | Slot | Band | Median error |
|---|---|---|---|---|---|
| North 1 | ±3.3% | -0.90 | South 1 | ±2.8% | -1.33 |
| North 2 | ±2.5% | -0.80 | South 2 | ±2.2% | -0.76 |
| North 3 | ±2.9% | -1.36 | South 3 | ±1.5% | -0.16 |
| North 4 | ±2.3% | -0.25 | South 4 | ±1.6% | +0.11 |
| North 5 | ±2.4% | -0.71 | South 5 | ±3.1% | -1.20 |
| North 6 | ±3.0% | -0.91 | South 6 | ±2.2% | -0.37 |

Against the 2026-10-05 validation of the same calibration: bands ±1.5% to ±3.3% (then ±1.43% to
±3.36%); the median of the slot medians -0.78 points (then +0.07), a change of about -0.85 points,
inside the 2.5-point whole-table check. Between the two lay the cold start, the camera fault and
the lens tests of 2026-10-06 (section 8.1, runs 3 to 3j). Which of these, if any, caused the change
is not known.

**Label: development check** for the basis of these limits: an analysis of earlier validation
sessions.

**Checks on a validation**, each with the data it was set from:

| Check | Limit | Basis |
|---|---|---|
| A slot's median moves between rounds | 2.5 points | 3 validations with no known fault moved slot medians by at most 0.71, 1.48 and 1.96 points; a 96%-scale sheet reads about 7.8 points small (2026-09-30) |
| One slot reads off from the others | 3.0 points | 8 sessions: normal slots within 2.15 points of the all-slot median; an 89%-scale sheet read about 20.5 points off |
| Whole table reads off | 2.5 points | Same 8 sessions: within 0.66 points of 0 |
| Fraction of slots off together, to call it a whole-round shift | 50% | **Decision**, no data cited |

### 6.1 The percentile band compared with a normal (2 × RMS) estimate (method written 2026-10-13, before any number was computed)

**Label: development check.** An analysis of stored validation sessions, with Aaron's look at the
photographs that held the tails (item 8).

**Question.** The band is a percentile: it makes no assumption about the shape of the errors. The
usual metrology route to a 95% interval is the GUM's expanded uncertainty, U = k × u with k = 2
(JCGM 100:2008, sections 6.2.1 and 6.3.3), which is about 95% only when the errors are roughly normal, and
which treats a known bias separately. On this rig's data, do the two give the same number? Where
they differ, is the percentile catching a tail that a normal estimate would miss? No change to how
the rig computes or reports the band (issue #146).

**Data.** Stored validation sessions, read only, from
`/var/lib/npec-rig/calibration/validations/`. In each, the signed area error (%) of every tag in a
slot, pooled over the counted rounds, exactly as the rig pools them for the band:

| Session | Camera | Calibration | Lens | Note |
|---|---|---|---|---|
| `20261005T071549445423` | SN000 | 07:11 UTC | 6.15 | 3 counted rounds |
| `20261005T141310628479` | SN000 | `20261005T141101923639` | 6.27 | Rounds over 1.5 min |
| `20261007T070451149884` | SN000 | `20261005T141101923639` | 6.27 | Rounds over 20.9 min |
| `20261008T081846523784` | SN001 | `20261008T081832283098` | 6.04 | Rounds over 23.6 min |
| `20261012T070703613469` | SN001 | `20261012T070607812512` | 5.97 | Section 14.1, first session |
| `20261013T074951947771` | SN001 | `20261012T070607812512` | 5.97 | Section 14.1, repeat |
| `20261013T081945572660` | SN001 | `20261012T070607812512` | 5.97 | Third session of the same calibration |

The last three are the SN001 acceptance validations of section 14. Their pass or fail under 14.1
is reported there, not here. `20261009T073553378279` is left out: it was an interface check, not
part of acceptance (section 14.1).

**What is computed, per slot and session** (n = number of tags, 80 to 90; e = signed error in %):

1. `band`: 95th percentile of |e|, linear interpolation between order statistics (numpy's
   default, the same call the rig makes). It must reproduce the stored band and median to
   rounding; if any slot does not, the comparison stops and the mismatch is reported.
2. `median`: median of e, the slot's bias.
3. `rms`: square root of the mean of e², and `2 × rms`. RMS contains the bias: rms² is about
   bias² plus spread².
4. `gum_style`: |median| + 2 × SD, where SD = sqrt(Σ(e − median)² / (n − 1)), the spread about
   the median. This is bias plus a normal 95% spread, kept apart as the GUM keeps them.
5. `ratio`: band / (2 × rms).
6. Skewness: the sample skewness g1 (third moment about the mean over the second to the power
   1.5, divisor n). Normal errors give 0; with 90 tags its standard error is about
   sqrt(6/90) = 0.26. Tails: the share of tags below median − 2 × SD and above median + 2 × SD.
   Normal errors give 2.3% on each side, about 2 tags of 90.
7. Per-round slot medians, and the within-round SD (each tag about its own round's median), to
   show how much of the spread lies between rounds rather than between tags.

**Agreement rule (set beforehand).** Band and 2 × rms agree when they differ by 0.3 points or
less.

**What normal errors would give (worked out beforehand).** If a slot's errors were normal with
spread σ and no bias, the band would be 1.96σ and 2 × rms would be 2σ, a ratio of 0.98. With a
bias equal to σ, the band would be about 2.65σ and 2 × rms about 2.83σ, a ratio of about 0.93.
So for normal errors the ratio lies between about 0.93 and 0.98, with 2 × rms slightly the wider.
A ratio near 1 or above means a heavier tail than normal; well below 0.93 means a lighter one.

**Central slots (set beforehand).** The central low reading (section 7) is within about 1500 px
of the image centre, (4576, 3472) in the 9152 × 6944 frame. No slot centre lies that close. A slot
counts as central when its centre, as stored in the session, lies within 2000 px of the image
centre. From the stored layouts this should be North 3, North 4, South 3 and South 4 (about 1550
to 1850 px; every other slot is more than 2600 px away); the script lists them per session. They
hold the tags nearest the central error.

*Corrected after the run, 2026-10-13:* the distances above were read from one session's layout
only. Per session the four central slots lie 1231 to 1833 px from the image centre, and the
nearest other slot 2429 to 2571 px (`centre_dist_px` in `results.csv`). Some central slot
centres do lie within 1500 px: North 3 in `20261005T071549445423` (1455 px), North 3 and North 4
in `20261005T141310628479` and `20261007T070451149884` (1231 and 1481 px), South 4 in the three
sessions of calibration `20261012T070607812512` (1457 px). Which slots count as central is the
same in every session: North 3, North 4, South 3, South 4.

**What it cannot show.** 3 rounds are not 3 independent samples of 85 to 90 tags: the tags in one
photograph share the calibration, the lens position and the point in the 19-minute chamber cycle
(section 8.1, run 3j). So no confidence level is attached to any band or ratio here. Wilks (1941)
gives distribution-free tolerance limits from order statistics, which is the basis for using a
percentile without assuming a shape, but his result needs independent observations.

**Raw data and script.** `/home/pi/scratch/146-p95-vs-rms/` (`compare.py`, and its output
`results.csv` and `rounds.csv`; `tables.py` makes the tables below from `results.csv`).

**Result (computed 2026-10-13).** The script reproduced the stored band, median and tag count of
every slot in every session (84 slot-sessions: 7 sessions of 12 slots). All values are in points
of area error (%). (c) marks a central slot.

**Per-slot tables.** Band, median, 2 × RMS and |median| + 2 SD in points; ratio is band / (2 × RMS); below / above 2 SD is the share of tags (%) below median - 2 SD and above median + 2 SD; round medians are the slot's median in each counted round, in order.

**`20261005T071549445423`**

| Slot | n | Band | Median | 2 × RMS | Band - 2 × RMS | Ratio | \|Median\| + 2 SD | Skew | Below / above 2 SD | Round medians | SD within rounds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| North 1 | 85 | 2.12 | +0.13 | 2.10 | +0.02 | 1.01 | 2.24 | -0.57 | 4.7 / 1.2 | +0.33, +0.22, +0.05 | 1.08 |
| North 2 | 85 | 1.94 | +0.71 | 2.19 | -0.25 | 0.89 | 2.45 | -0.35 | 5.9 / 1.2 | +0.75, +0.61, +0.81 | 0.88 |
| North 3 (c) | 90 | 2.69 | -0.18 | 2.64 | +0.05 | 1.02 | 2.75 | -0.51 | 5.6 / 0.0 | -0.54, -0.17, +0.16 | 1.27 |
| North 4 (c) | 90 | 3.36 | -0.48 | 3.36 | -0.01 | 1.00 | 3.56 | -0.40 | 4.4 / 0.0 | -0.51, -1.07, -0.20 | 1.52 |
| North 5 | 90 | 1.43 | +0.00 | 1.53 | -0.10 | 0.93 | 1.54 | -0.05 | 1.1 / 1.1 | +0.00, -0.39, +0.22 | 0.77 |
| North 6 | 90 | 2.98 | -0.53 | 2.45 | +0.53 | 1.21 | 2.61 | -1.20 | 7.8 / 0.0 | -0.53, -0.55, -0.56 | 1.05 |
| South 1 | 90 | 1.89 | -0.01 | 1.94 | -0.05 | 0.97 | 1.96 | -0.10 | 3.3 / 1.1 | +0.16, -0.13, -0.10 | 0.99 |
| South 2 | 85 | 1.63 | +0.45 | 1.71 | -0.08 | 0.95 | 1.95 | -0.34 | 5.9 / 0.0 | +0.47, +0.50, +0.32 | 0.76 |
| South 3 (c) | 90 | 2.25 | +0.52 | 2.51 | -0.26 | 0.89 | 3.01 | -0.58 | 4.4 / 0.0 | +0.31, +0.53, +0.63 | 1.26 |
| South 4 (c) | 90 | 2.38 | +0.38 | 2.55 | -0.17 | 0.93 | 3.01 | -0.48 | 5.6 / 0.0 | +0.56, +0.38, -0.19 | 1.28 |
| South 5 | 90 | 1.51 | +0.09 | 1.64 | -0.13 | 0.92 | 1.72 | +0.23 | 2.2 / 3.3 | +0.42, -0.16, -0.01 | 0.84 |
| South 6 | 90 | 1.78 | +0.04 | 1.82 | -0.04 | 0.98 | 1.86 | -0.14 | 2.2 / 2.2 | +0.27, +0.45, -0.11 | 0.91 |

**`20261005T141310628479`**

| Slot | n | Band | Median | 2 × RMS | Band - 2 × RMS | Ratio | \|Median\| + 2 SD | Skew | Below / above 2 SD | Round medians | SD within rounds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| North 1 | 85 | 1.77 | -0.30 | 2.09 | -0.32 | 0.85 | 2.30 | -0.04 | 1.2 / 1.2 | +0.06, -0.30, -0.67 | 1.01 |
| North 2 | 90 | 1.86 | +0.51 | 1.97 | -0.11 | 0.94 | 2.33 | -0.52 | 6.7 / 1.1 | +0.52, +0.70, +0.35 | 0.91 |
| North 3 (c) | 85 | 2.64 | -0.39 | 2.82 | -0.18 | 0.94 | 3.09 | +0.09 | 2.4 / 2.4 | -0.75, -0.12, -0.45 | 1.34 |
| North 4 (c) | 90 | 2.93 | -0.62 | 3.14 | -0.21 | 0.93 | 3.56 | -0.07 | 1.1 / 1.1 | -0.53, -1.07, -0.41 | 1.50 |
| North 5 | 90 | 1.73 | +0.21 | 1.74 | -0.01 | 0.99 | 1.88 | -0.13 | 2.2 / 1.1 | +0.23, +0.19, +0.41 | 0.83 |
| North 6 | 88 | 2.22 | +0.03 | 2.51 | -0.29 | 0.88 | 2.57 | -1.34 | 3.4 / 1.1 | +0.04, -0.33, +0.24 | 1.30 |
| South 1 | 85 | 2.22 | -0.69 | 2.37 | -0.14 | 0.94 | 2.57 | -0.03 | 1.2 / 1.2 | -0.84, -0.55, -0.89 | 0.95 |
| South 2 | 90 | 1.58 | +0.38 | 1.59 | -0.01 | 0.99 | 1.91 | -0.20 | 3.3 / 1.1 | +0.37, +0.12, +0.53 | 0.77 |
| South 3 (c) | 90 | 2.44 | +0.16 | 2.60 | -0.16 | 0.94 | 2.79 | -0.65 | 4.4 / 0.0 | -0.21, +0.65, -0.12 | 1.27 |
| South 4 (c) | 90 | 1.97 | +0.35 | 2.06 | -0.08 | 0.96 | 2.34 | -0.58 | 4.4 / 0.0 | +0.32, +0.56, +0.57 | 1.02 |
| South 5 | 88 | 2.16 | -0.21 | 2.32 | -0.16 | 0.93 | 2.46 | -0.37 | 4.5 / 1.1 | +0.16, -0.21, -0.52 | 1.11 |
| South 6 | 90 | 2.11 | -0.72 | 2.27 | -0.16 | 0.93 | 2.76 | +0.48 | 0.0 / 4.4 | -0.89, -0.66, -0.72 | 1.03 |

**`20261007T070451149884`**

| Slot | n | Band | Median | 2 × RMS | Band - 2 × RMS | Ratio | \|Median\| + 2 SD | Skew | Below / above 2 SD | Round medians | SD within rounds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| North 1 | 86 | 3.26 | -0.90 | 3.35 | -0.08 | 0.98 | 3.46 | -1.45 | 4.7 / 0.0 | -1.28, -0.89, -0.58 | 1.25 |
| North 2 | 88 | 2.52 | -0.80 | 2.60 | -0.09 | 0.97 | 2.74 | -0.19 | 4.5 / 1.1 | -1.40, -0.80, -0.42 | 0.86 |
| North 3 (c) | 90 | 2.91 | -1.36 | 3.33 | -0.42 | 0.87 | 3.65 | +0.03 | 2.2 / 2.2 | -1.96, -0.83, -0.65 | 0.98 |
| North 4 (c) | 90 | 2.33 | -0.25 | 2.38 | -0.05 | 0.98 | 2.61 | -0.36 | 3.3 / 0.0 | -0.38, -0.30, -0.20 | 1.19 |
| North 5 | 80 | 2.41 | -0.71 | 2.22 | +0.19 | 1.08 | 2.64 | -0.04 | 1.2 / 1.2 | -0.89, -0.57, -0.20 | 0.92 |
| North 6 | 80 | 2.97 | -0.91 | 3.22 | -0.25 | 0.92 | 3.37 | -1.40 | 3.8 / 0.0 | -1.58, -0.57, -0.93 | 1.15 |
| South 1 | 89 | 2.82 | -1.33 | 3.28 | -0.46 | 0.86 | 3.31 | +0.09 | 3.4 / 3.4 | -1.61, -1.25, -1.20 | 0.97 |
| South 2 | 88 | 2.21 | -0.76 | 2.39 | -0.18 | 0.92 | 2.51 | -0.04 | 1.1 / 0.0 | -1.27, -0.56, -0.65 | 0.83 |
| South 3 (c) | 90 | 1.55 | -0.16 | 1.58 | -0.03 | 0.98 | 1.71 | -0.08 | 3.3 / 2.2 | -0.43, -0.07, -0.02 | 0.77 |
| South 4 (c) | 85 | 1.62 | +0.11 | 1.66 | -0.04 | 0.98 | 1.77 | -0.49 | 5.9 / 0.0 | -0.05, +0.23, +0.31 | 0.83 |
| South 5 | 81 | 3.07 | -1.20 | 3.30 | -0.23 | 0.93 | 3.29 | -0.34 | 2.5 / 1.2 | -1.72, -1.13, -0.98 | 1.00 |
| South 6 | 90 | 2.24 | -0.37 | 2.09 | +0.15 | 1.07 | 2.31 | -0.35 | 4.4 / 1.1 | -0.42, -0.42, -0.02 | 0.97 |

**`20261008T081846523784`**

| Slot | n | Band | Median | 2 × RMS | Band - 2 × RMS | Ratio | \|Median\| + 2 SD | Skew | Below / above 2 SD | Round medians | SD within rounds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| North 1 | 90 | 2.30 | +0.83 | 2.50 | -0.21 | 0.92 | 3.01 | -0.04 | 0.0 / 1.1 | +0.88, +0.47, +1.00 | 1.11 |
| North 2 | 90 | 2.46 | +0.26 | 1.90 | +0.56 | 1.29 | 2.20 | -1.51 | 6.7 / 0.0 | -0.04, +0.31, +0.33 | 0.94 |
| North 3 (c) | 85 | 1.97 | -0.45 | 2.22 | -0.25 | 0.89 | 2.44 | -0.10 | 3.5 / 0.0 | -0.48, -0.86, -0.11 | 0.96 |
| North 4 (c) | 85 | 2.46 | -0.43 | 2.34 | +0.13 | 1.05 | 2.51 | -0.61 | 4.7 / 0.0 | -0.26, -0.13, -0.83 | 1.01 |
| North 5 | 90 | 1.54 | -0.68 | 1.74 | -0.21 | 0.88 | 2.04 | +0.15 | 1.1 / 3.3 | -0.68, -0.59, -0.71 | 0.69 |
| North 6 | 90 | 1.58 | +0.17 | 1.94 | -0.36 | 0.81 | 2.08 | +0.27 | 1.1 / 3.3 | +0.36, +0.02, +0.19 | 0.97 |
| South 1 | 90 | 1.35 | -0.36 | 1.44 | -0.09 | 0.94 | 1.79 | +0.32 | 1.1 / 4.4 | -0.14, -0.36, -0.30 | 0.71 |
| South 2 | 90 | 1.37 | +0.34 | 1.66 | -0.28 | 0.83 | 1.78 | +0.84 | 0.0 / 2.2 | +0.32, +0.49, +0.30 | 0.73 |
| South 3 (c) | 85 | 2.08 | -0.13 | 2.13 | -0.05 | 0.98 | 2.24 | -0.44 | 4.7 / 0.0 | +0.02, -0.47, +0.06 | 1.02 |
| South 4 (c) | 90 | 2.70 | -0.86 | 2.99 | -0.29 | 0.90 | 3.26 | -0.10 | 2.2 / 2.2 | -0.56, -0.56, -1.24 | 1.17 |
| South 5 | 90 | 1.32 | -0.16 | 1.43 | -0.11 | 0.92 | 1.55 | +0.05 | 2.2 / 1.1 | -0.49, -0.09, -0.09 | 0.71 |
| South 6 | 90 | 2.39 | +0.77 | 2.55 | -0.15 | 0.94 | 2.84 | -0.29 | 3.3 / 0.0 | +0.93, +0.64, +0.94 | 1.04 |

**`20261012T070703613469`**

| Slot | n | Band | Median | 2 × RMS | Band - 2 × RMS | Ratio | \|Median\| + 2 SD | Skew | Below / above 2 SD | Round medians | SD within rounds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| North 1 | 90 | 2.95 | +0.67 | 2.81 | +0.14 | 1.05 | 3.46 | -1.08 | 6.7 / 0.0 | +0.62, +0.63, +0.75 | 1.41 |
| North 2 | 90 | 1.45 | -0.03 | 1.51 | -0.06 | 0.96 | 1.56 | +1.18 | 0.0 / 4.4 | +0.06, -0.09, +0.00 | 0.76 |
| North 3 (c) | 90 | 2.70 | -0.58 | 2.55 | +0.15 | 1.06 | 2.73 | -0.64 | 5.6 / 0.0 | -0.57, -0.64, -0.46 | 1.09 |
| North 4 (c) | 85 | 2.40 | -0.40 | 2.37 | +0.04 | 1.02 | 2.55 | -0.36 | 4.7 / 0.0 | -0.62, -0.19, -0.59 | 1.06 |
| North 5 | 90 | 1.39 | -0.31 | 1.51 | -0.12 | 0.92 | 1.76 | -0.01 | 2.2 / 3.3 | -0.34, -0.38, -0.19 | 0.72 |
| North 6 | 90 | 1.83 | +0.12 | 1.97 | -0.14 | 0.93 | 2.07 | +0.07 | 1.1 / 1.1 | +0.17, +0.07, -0.06 | 0.99 |
| South 1 | 90 | 1.36 | -0.07 | 2.22 | -0.86 | 0.61 | 2.28 | -2.34 | 3.3 / 0.0 | -0.32, +0.02, -0.12 | 1.10 |
| South 2 | 90 | 3.03 | +0.52 | 2.67 | +0.37 | 1.14 | 2.78 | +1.53 | 0.0 / 6.7 | +0.55, +0.58, +0.44 | 1.13 |
| South 3 (c) | 90 | 2.85 | -0.42 | 2.66 | +0.19 | 1.07 | 2.89 | -0.67 | 4.4 / 0.0 | -0.31, -0.35, -0.68 | 1.23 |
| South 4 (c) | 85 | 3.39 | -0.95 | 3.46 | -0.07 | 0.98 | 3.59 | -0.33 | 4.7 / 0.0 | -0.70, -0.78, -1.52 | 1.27 |
| South 5 | 85 | 1.30 | +0.15 | 1.49 | -0.19 | 0.88 | 1.61 | +0.28 | 1.2 / 1.2 | +0.18, +0.11, +0.19 | 0.74 |
| South 6 | 90 | 2.58 | +1.14 | 2.96 | -0.38 | 0.87 | 3.06 | -0.54 | 3.3 / 1.1 | +1.00, +1.37, +1.17 | 0.96 |

**`20261013T074951947771`**

| Slot | n | Band | Median | 2 × RMS | Band - 2 × RMS | Ratio | \|Median\| + 2 SD | Skew | Below / above 2 SD | Round medians | SD within rounds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| North 1 | 90 | 2.43 | +0.64 | 2.55 | -0.12 | 0.95 | 2.90 | +0.07 | 2.2 / 3.3 | +0.55, +0.88, +0.37 | 1.16 |
| North 2 | 90 | 1.43 | +0.11 | 1.50 | -0.07 | 0.95 | 1.63 | -0.67 | 3.3 / 0.0 | +0.11, -0.11, +0.15 | 0.75 |
| North 3 (c) | 85 | 2.51 | -0.62 | 2.71 | -0.20 | 0.93 | 2.89 | -0.40 | 3.5 / 0.0 | -0.40, -0.54, -1.17 | 1.13 |
| North 4 (c) | 85 | 2.88 | -0.62 | 2.67 | +0.22 | 1.08 | 3.04 | -0.56 | 3.5 / 0.0 | -0.58, -0.23, -0.71 | 1.22 |
| North 5 | 90 | 3.12 | +0.25 | 2.36 | +0.75 | 1.32 | 2.53 | +1.49 | 0.0 / 6.7 | +0.20, +0.56, +0.02 | 1.10 |
| North 6 | 90 | 2.13 | +0.36 | 2.22 | -0.09 | 0.96 | 2.44 | -0.17 | 3.3 / 1.1 | +0.60, +0.12, +0.12 | 1.08 |
| South 1 | 90 | 1.17 | +0.19 | 1.23 | -0.05 | 0.96 | 1.43 | -0.12 | 4.4 / 1.1 | +0.24, +0.19, +0.14 | 0.63 |
| South 2 | 90 | 1.89 | +0.58 | 2.23 | -0.34 | 0.85 | 2.68 | -2.12 | 4.4 / 0.0 | +0.44, +0.54, +0.75 | 1.05 |
| South 3 (c) | 90 | 2.45 | -0.22 | 2.34 | +0.11 | 1.05 | 2.46 | -0.62 | 5.6 / 0.0 | -0.56, +0.14, -0.18 | 1.11 |
| South 4 (c) | 85 | 3.04 | -0.86 | 3.23 | -0.19 | 0.94 | 3.42 | -0.33 | 3.5 / 0.0 | -0.86, -1.10, -0.76 | 1.28 |
| South 5 | 90 | 1.09 | +0.22 | 1.32 | -0.23 | 0.83 | 1.52 | -0.16 | 1.1 / 1.1 | +0.23, +0.21, +0.17 | 0.66 |
| South 6 | 90 | 5.69 | +1.29 | 4.83 | +0.86 | 1.18 | 5.08 | +2.12 | 0.0 / 6.7 | +1.59, +1.40, +0.91 | 1.85 |

**`20261013T081945572660`**

| Slot | n | Band | Median | 2 × RMS | Band - 2 × RMS | Ratio | \|Median\| + 2 SD | Skew | Below / above 2 SD | Round medians | SD within rounds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| North 1 | 90 | 2.80 | +0.73 | 2.69 | +0.11 | 1.04 | 2.94 | +0.48 | 1.1 / 4.4 | +0.71, +0.62, +0.78 | 1.13 |
| North 2 | 90 | 1.55 | -0.03 | 1.63 | -0.08 | 0.95 | 1.66 | +0.13 | 2.2 / 2.2 | +0.03, +0.02, -0.36 | 0.83 |
| North 3 (c) | 85 | 2.60 | -0.47 | 2.63 | -0.04 | 0.99 | 2.85 | -0.81 | 4.7 / 0.0 | +0.16, -0.72, -0.52 | 1.14 |
| North 4 (c) | 85 | 2.57 | -0.34 | 2.57 | -0.00 | 1.00 | 2.75 | -0.59 | 3.5 / 0.0 | -0.61, +0.12, -0.73 | 1.15 |
| North 5 | 90 | 1.16 | +0.00 | 1.31 | -0.16 | 0.88 | 1.32 | +0.31 | 0.0 / 2.2 | +0.07, +0.00, -0.04 | 0.67 |
| North 6 | 90 | 2.14 | +0.42 | 2.24 | -0.10 | 0.96 | 2.45 | +0.33 | 1.1 / 3.3 | +0.60, +0.19, +0.45 | 1.01 |
| South 1 | 90 | 1.54 | +0.01 | 1.68 | -0.14 | 0.92 | 1.70 | +0.25 | 0.0 / 4.4 | -0.08, +0.08, -0.19 | 0.87 |
| South 2 | 90 | 1.96 | +0.58 | 2.05 | -0.10 | 0.95 | 2.18 | +0.69 | 0.0 / 2.2 | +0.59, +0.70, +0.58 | 0.80 |
| South 3 (c) | 90 | 2.58 | -0.24 | 2.49 | +0.09 | 1.03 | 2.64 | -0.67 | 5.6 / 0.0 | -0.00, -0.82, +0.24 | 1.16 |
| South 4 (c) | 85 | 3.26 | -1.21 | 3.74 | -0.48 | 0.87 | 3.96 | -0.25 | 2.4 / 1.2 | -1.81, -0.90, -0.89 | 1.33 |
| South 5 | 90 | 1.08 | +0.27 | 1.25 | -0.17 | 0.86 | 1.47 | -0.05 | 2.2 / 1.1 | +0.27, +0.26, +0.27 | 0.61 |
| South 6 | 90 | 2.66 | +1.36 | 3.17 | -0.51 | 0.84 | 3.23 | -0.56 | 5.6 / 0.0 | +1.54, +1.43, +0.95 | 0.97 |

**Summary.**

1. **Agreement.** In 70 of 84 slot-sessions the band and 2 × RMS differ by 0.3 points or less (9
   to 11 of 12 slots per session). The median ratio is 0.95 (lowest 0.61, highest 1.32), inside
   the 0.93 to 0.98 that normal errors would give.
2. **Where they differ by more than 0.3 points.** The band is wider in 5 of 84, and 2 × RMS is
   wider in 9 of 84. Where 2 × RMS is wider, it is the more cautious number, as it is for normal
   errors with a bias.
3. **The 5 slots where the band is wider are none of the central ones** (0 of 28 central
   slot-sessions): North 6 (2026-10-05 07:15, +0.53), North 2 (2026-10-08, +0.56), South 2
   (2026-10-12, +0.37), North 5 (2026-10-13 07:49, +0.75) and South 6 (2026-10-13 07:49, +0.86).
   Each has a tail on one side only: 6.7% to 7.8% of its tags lie beyond 2 SD on that side, none
   on the other, and its skew is 1.2 to 2.1 in size. In each, the tail tags come from one or two
   of the 3 photographs. For example, South 6 on 2026-10-13 07:49 has 6 tags reading +5.6% to
   +9.4% in round 1 and none in rounds 2 and 3; North 2 on 2026-10-08 has 6 tags at -2.5% to
   -3.0%, all in round 1. So these tails are something that happened to a group of tags in one
   photograph, not scatter from tag to tag. What it was is in item 8. In these 5 slots |median| + 2 SD is also smaller than the band: a normal
   estimate, with or without the bias kept apart, would have reported a narrower band than the
   tags showed.
4. **Central slots.** Band and 2 × RMS agree in 26 of 28 (median ratio 0.98); the other 2 have
   2 × RMS wider. Their errors lean low: skew is negative in 26 of 28 (median -0.46), and on
   average 4.1% of their tags lie below median - 2 SD against 0.4% above (2.3% each for normal
   errors; the other slots: 2.6% and 1.9%). This is the pattern the central low reading (section
   7) would give, with the tags of a central slot nearest the image centre reading smallest (in 8
   of the 28 slot-sessions the slot centre itself is within 1500 px of the image centre), but
   that was not tested here. The lean is not strong enough to push the band past 2 × RMS.
5. **All slots.** Skew is below -0.52 (2 standard errors) in 24 of 84 and above +0.52 in 6. On
   average 3.1% of tags lie below median - 2 SD and 1.4% above. The errors lean towards reading
   small.
6. **|Median| + 2 SD** is wider than the band in 79 of 84 (median by 0.29 points, at most 0.92),
   and narrower in the 5 slots of item 3.
7. **Between rounds.** The SD of tags about their own round's median (median over slot-sessions
   1.01 points) is nearly the whole SD about the slot median (1.03): their ratio has a median of
   1.00 and is never below 0.86. A slot's 3 round medians differ by a median of 0.40 points, at
   most 1.31. Most of a slot's spread is between tags in the same photograph; shifts between
   rounds add little to the SD. The one-sided tails of item 3 are the exception, since each
   belongs to one photograph.
8. **Cause of the 5 tails: visual inspection (Aaron, 2026-10-13).** Aaron looked at each round
   photograph holding a tail, copied to `/home/pi/scratch/` and named by date, UTC time, slot and
   round (for example `2026-10-13_0754UTC_South6_round1_sheet-not-flat.jpg`). Method: by eye, on
   screen, one look per photograph; no measurement of flatness or sharpness. Result:

   | Slot | Session | Round photograph | Tail | Seen |
   |---|---|---|---|---|
   | South 6 | 2026-10-13 07:49 | `rig/2026-10-13/075436_099643` (round 1) | 6 tags, +5.6% to +9.4% | Sheet not flat (also recorded under #116, section 14.1) |
   | North 5 | 2026-10-13 07:49 | `rig/2026-10-13/080440_535100` (round 2) | 6 tags, +2.9% to +4.3% | Sheet not flat |
   | South 2 | 2026-10-12 07:07 | `rig/2026-10-12/070819_803320` (round 1) | 2 tags, +3.6% and +5.0% | Sheet not flat |
   | South 2 | 2026-10-12 07:07 | `rig/2026-10-12/071825_823198` (round 2) | 4 tags, +3.0% to +4.1% | Sheet not flat |
   | North 2 | 2026-10-08 08:18 | `captures/2026-10-08/082015_437774` (round 1) | 6 tags, -2.5% to -2.9% | Sheet not flat |
   | North 6 | 2026-10-05 07:15 (SN000) | `captures/2026-10-05/071633_026877` (round 1) | 4 tags, -2.9% to -4.4% | No apparent issue |
   | North 6 | 2026-10-05 07:15 (SN000) | `captures/2026-10-05/071708_248354` (round 2) | 3 tags, -2.8% to -3.3% | No apparent issue |

   Paths are under `/var/lib/npec-rig/`. A sheet not lying flat is seen in 4 of the 5 slots,
   every one on SN001; North 6 on SN000 has no cause found. The errors go both ways: lifted tags
   read large, and a tilted tag shows the camera less area and reads small (North 2). Height
   alone does not account for the size: at about 0.145% of area per mm (section 7), +9.4% would
   need about 65 mm of lift, so something more than the lift (for example blur moving the
   detected corners) is likely involved; this was not measured. None of these rounds was flagged
   by the validation checks (section 6). The session files do not record which tag gave which
   error, so the tail tags were not matched one by one to the parts of the sheets seen lifted.

**What this means.** On this rig's data the percentile band and the normal estimate 2 × RMS are
the same number to within 0.3 points in 5 of every 6 slot-sessions, so using a percentile costs
nothing where the errors are close to normal. Where they differ by more, it is in both
directions: in 9 slot-sessions 2 × RMS is the wider, as normal errors with a bias would give; in
5 the band is the wider, and every one of those 5 is a group of tags in one or two photographs
reading off together, all on the same side. In those 5 a normal estimate would have
under-reported the spread by 0.37 to 0.86 points. In 4 of the 5, all on SN001, the sheet was
seen not to lie flat (item 8): the largest departures from normal errors in this data come from
sheets not lying flat, which the validation checks do not catch. The central slots, where the known central error sits, are not among them.

**What it does not show.** No confidence level can be attached to any band or ratio here: the 3
rounds are not independent samples of 85 to 90 tags (method, above). With 85 to 90 tags the
95th percentile lies between the 4th and 5th largest |error|, so 5 or 6 tags reading off together
decide the band; in this data such groups put the band above 2 × RMS by up to
0.86 points. Whether a round with a sheet not lying flat should count is not decided here. 7 sessions from 4
calibrations, 2 cameras; nothing here covers plants, plant height or segmentation. The pass or
fail of the 14.1 repeat validation is not judged here.

**Background and sources** (checked against the primary texts on 2026-10-13 unless stated).

- GUM (JCGM 100:2008): the expanded uncertainty is U = k × u_c(y) (6.2.1); "taking k = 2
  produces an interval having a level of confidence of approximately 95 percent" when the
  distribution is "approximately normal" and the degrees of freedom are large enough (6.3.3). A
  measurement result is taken as "corrected for all recognized significant systematic effects"
  (3.2.4), and enlarging the uncertainty instead of applying a known correction "should be
  avoided" (6.3.1, note). The rig's band does the opposite on purpose: it keeps each slot's bias
  inside the band, because the bias is measured per session and not corrected.
- Wilks, S. S. (1941), "Determination of sample sizes for setting tolerance limits", Annals of
  Mathematical Statistics 12(1): 91-96, doi:10.1214/aoms/1177731788. Tolerance limits from order
  statistics are valid "for any unknown continuous distribution" (p. 93). From his one-sided
  result (Eq. 6, p. 94), the largest of 59 independent observations bounds at least 95% of the
  population with confidence 1 - 0.95^59 = 0.952 (58 gives 0.949). The figure 59 is worked out
  here, not stated by Wilks; Blatman et al. (2017, arXiv:1701.02373, Table 1) state it. It needs
  independent observations, which these tags are not (method, above).
- NDEP, Guidelines for Digital Elevation Data, Version 1.0 (2004): in open terrain, where random
  errors "typically follow a normal distribution" (1.5.2.6), accuracy at 95% is 1.96 × RMSE
  (1.5.3.1); elsewhere "a normal distribution of error cannot be assumed and, therefore, RMSE
  cannot be used to calculate the 95-percent accuracy value", and the 95th percentile is used
  (1.5.3.2).
- ASPRS Positional Accuracy Standards, Edition 1, Version 1.0 (2014; published in
  Photogrammetric Engineering & Remote Sensing 81(3), 2015, A1-A26): non-vegetated vertical
  accuracy is RMSE × 1.96, for terrain "where elevation errors typically follow a normal error
  distribution"; vegetated vertical accuracy is "the 95th percentile of the absolute value of
  vertical errors" (7.4). Edition 2 (2023, Version 2 2024) drops the 95% level and reports RMSE
  only, with vegetated accuracy "assessed and reported as found". **Not checked against the
  standard itself** (behind a login): from FGDC/NGAC slides (April 2024) and Abdullah, PE&RS
  91(5), 2025, whose reason is that the 95% level "offers no additional benefits to the RMSE while
  causing considerable confusion".

NDEP and ASPRS use 1.96, not the GUM's 2. The difference is 2% of 2 × RMS, at most 0.10 points
here. Recounted with 1.96 × RMS (not part of the method set beforehand): 72 of 84 agree within
0.3 points, the band is wider in the same 5, and 1.96 × RMS is wider in 7 instead of 9.

## 7. Known error sources

**Label: development check** for the lens position table and the SN001 check below. The Canon
comparison is recorded in `reference/arducam-central-error-2026-10.md` and carries no label here.

**Central error of the Arducam (closed investigation, `reference/arducam-central-error-2026-10.md`).**
Targets within about 1500 px of the image centre read smaller than targets in mid-field. A Canon
camera photographing the same table does not see it, so it belongs to the Arducam, not the table,
sheets, trays, lighting or detector. Its size depends on the focus lens position:

| Lens position | Ring 1000 to 1500 px from centre (points) |
|---|---|
| 6.10 | -3.63 |
| 6.18 | -2.20 |
| 6.26 | -1.10 |
| 6.36 | -0.05 |
| 6.44 | +0.49 (59 of 355 targets no longer readable) |

One photograph per position, 2026-10-01, old camera SN000, nothing else changed. On average about
1.2 points per 0.1 of lens position. With one photograph per position there is no repeat at any
one position; the photo-to-photo noise (section 8, at most about 0.2 to 0.3 points for one photo) is small
against the 4-point change across the sweep. Each value comes from one least-squares fit per
photo: every tag's area error is fitted with a tilted plane across the image plus one offset for
each ring of distance from the image centre; the value is the ring's offset against the ring 2500
to 3500 px from centre. Calibration `20261001T091727374749`. The photos record the focus lock as
off. Raw data: 12 photos,
`/var/lib/npec-rig/captures/2026-10-01/142831_730852` to `150403_404929`, listed in
`/home/pi/scratch/sweep_log.txt` (times there are chamber local time, UTC+2); script
`/home/pi/scratch/sweep_check.py`. The ring 0 to 1000 px holds only 5 tags; it reads further low
(down to -5.27 points at 6.10), which is the "-5.27" in the investigation's record.

On SN001 the central error has been checked once, at lens 6.16 with the packing foam still on
(section 8.2: ring 0 to 1000 px -2.80%); it has not been measured against lens position, and not
after the foam came off. The focus position is the experimenter's choice; the rig does not tune it for
accuracy. Validation measures the resulting error per slot, which is why central slots have wider
bands.

**Plant height.** About +0.145% area per mm above the tray top (section 4). Not included in the
bands.

**Segmentation** (separating plant from background). Not yet measured on this rig. Expected to be
several percent. Measured at milestone M5.

## 8. Repeatability and stability

**Label: development check**, every row of the table: repeated photographs of the same tags
compared with themselves, with no second instrument.

| Quantity | Result | How measured | Date |
|---|---|---|---|
| Photograph-to-photograph noise, old camera SN000 | 0.27 and 0.46 points: the standard deviation over 348 tags of the difference between two photos (12.5% light against 25%, and 50% against 25%). A difference of two photos carries about 1.4 (√2) times one photo's noise, and here also any effect of the light change, so one photo's noise is at most about 0.19 to 0.33 points (derived) | 3 photos, one per light level, auto-exposure compensating (3377, 7119 and 1714 µs), nothing else changed, calibration `20261001T091727374749`. Photos `captures/2026-10-01/113019_175501` (25%), `113116_696924` (12.5%), `113126_805785` (50%); script `/home/pi/scratch/intensity_test.py`; the output exists only in that session's chat record | 2026-10-01 |
| Photograph-to-photograph noise, replacement camera | median per-tag standard deviation 0.15 points (middle half of tags 0.12 to 0.19) | 10 photos in a row, nothing changed, fixed exposure, packing foam still on (section 8.2, step 3) | 2026-10-07 |
| App restart, replacement camera | 5 warm restarts: median -0.04 to +0.06, every slot within ±0.24 | As run 3i, foam still on (section 8.2, step 5) | 2026-10-07 |
| One photo a minute for 6.8 hours, replacement camera | no drift (each hour's median within 0.06 points of the others); the 20-minute cycle present, swing about 0.5 to 0.6 points, following the chamber's humidity (r -0.86) and temperature (r +0.61) | Overnight run after the foam came off, chamber's own record (section 8.2) | 2026-10-07 |
| Removing packing foam from the camera body | readings about 0.8 points lower and slots about 15% less sharp, lasting at least 6.8 hours; a new calibration was needed | Step 6 and overnight photos against the last photo before removal (section 8.2) | 2026-10-07 |
| Lens moved and driven back to the same position | median change -0.03 points, spread 0.28, 355 of 355 tags; over 60 min largest slot change +0.35 points (about 1/6 of that slot's band) | Autofocus moved the lens, re-locked at 6.15, photographs at +0, +15, +30, +60 min, each tag compared with itself. One run. Raw data `/home/pi/scratch/lens-return-2026-10-05/` and validation session `20261005T071549445423`, rounds 4 onward | 2026-10-05, `reference/lens-return-2026-10.md` |
| Drift at a fixed lens position after moves | central ring changed 1.3 points in 35 min | Lens sweep then return to 6.18 | 2026-10-01 |
| Change over time with nothing moved (control) | over 45 to 60 min: median within ±0.17 points, central ring within ±0.26, single slots up to 0.52 (about 1/4 of that slot's band); goes up and down, not a steady drift | Same method, lens untouched, two series (one partly disturbed by people in the chamber). Raw data `/home/pi/scratch/lens-control-2026-10-05/` | 2026-10-05, `reference/lens-return-2026-10.md` |
| One photo a minute for 2 hours, no reopen, lens locked (run 3j) | a repeating cycle of about 19 minutes: median swings by about 0.35 points (-0.08 to +0.33 against the first photo), largest slot 0.62; no drift (each cycle returns to the same low point); sharpness rises and falls with it; follows the chamber's air temperature (19.8 to 20.3 °C, every 19 min, correlation 0.84) and humidity cycle | Plain photos through the app, section 8.1 run 3j, compared with the chamber's 1-minute log | 2026-10-06 |
| App restart | right after: median +0.08 and +0.09 points (two attempts), 355 of 355 tags; over 60 min median within ±0.13, largest slot -0.29 (about 1/6 of its band); inside the control range | Server killed and restarted, lens driven back to 6.15 at start-up; repeat-photograph test (section 8.1). Two attempts. Raw data `/home/pi/scratch/lens-restart-2026-10-05/` and `lens-restart-2026-10-05b/`, validation session `20261005T111520006719` | 2026-10-05, `reference/lens-return-2026-10.md` |
| Power cut (cold start) | right after: median -1.73 points, 291 of 354 tags found, central slots blurrier; +15 min -0.41, +30 -0.38, +60 -0.14 (largest slot -0.62); recovers with no lens move | Pi off about 30 min, camera not opened until the run; repeat-photograph test (run 3) | 2026-10-06 |
| Two calibrations in a row | scale fields agreed within 0.02% to 0.16% | 332 and 340 tags, lens moved away and back, 2026-09-25 | Before the current lens-drive method |

On 2026-10-05, the changes after moving the lens and driving it back (run 1) and after an app
restart (run 2) were inside the ordinary change over time measured by the control, so neither
added anything detectable. The 2026-10-01
drift (1.3 points) was about 5 times larger than anything seen on 2026-10-05. The reason is not
known.

**Label: development check** for the checks of these flags on the rig.

**Photos flagged as not covered by the validation bands (built 2026-10-08, #49).** Two
conditions measured above (a lens away from its locked position, and the hour after a cold start)
are not covered by the bands, so every photo record now says whether it was taken under one of
them. This is a record of conditions, not a correction: a flagged photo is kept, not changed.

- *Lens check.* The lens position the camera reports in the photo's own data is compared with the
  focus lock. The photo is flagged when focus is not locked, when no position is reported, or when
  the two differ by more than 0.005. The 0.005 is the tolerance the app already uses to confirm a
  lens move, a decision, not a measurement. Limit: a camera that ignores lens commands reports the
  old position (section 11, open point 3), so this catches a lens reported elsewhere, not a lens
  that moved while the report did not.
- *Cold-start window.* Each photo records the Linux boot ID, the seconds since the Pi booted (the
  kernel's own count, which does not depend on the clock), the seconds since the app started, and
  the gap before the app started. A photo is flagged when the Pi has been up less than 60 minutes.
  **The 60 minutes is a decision, not a measurement.** It comes from one cold start on the old
  camera (Pi off about 30 min, recovered over about an hour, table above). Measured once on SN001
  (2026-10-14, section 14.3): readings back by +15 minutes. The 60 minutes stays a decision. A reboot without a power cut is flagged too, because
  it is not known whether the camera stays warm through one. Checked on the rig, 2026-10-08: a
  photo with focus locked at 6.04 reported 6.04 and was not flagged; one with focus unlocked was
  flagged. The cold-start flag itself is checked by unit tests only, because the Pi was not
  rebooted to test it.
- *Camera-fault window (#51, built 2026-10-09).* The camera runs in its own program. Every camera
  call has a time limit; when one runs out, the program is ended, a new one opens the camera, and
  the app restores the settings and drives the lens back the one consistent way (the lock is kept
  only if the camera confirms the lens there). The fault and the restart are saved with the boot ID
  and uptime (`camera_events`, `docs/database.md`), and a photo taken within 60 minutes after the
  restart is flagged as not covered by the bands. The window counts from the restart, which reopens
  the camera and drives the lens again, so after a long outage the photos once the camera is back
  still get the whole hour. **The 60 minutes is a
  decision, not a measurement**: on 2026-10-06 a camera fault left the central trays about half as
  sharp at the same reported lens position (section 8.1, run 3g), and how long such a change lasts
  has not been measured, so the cold-start window is used until it is. **The time limits are
  decisions too**: 30 s for a full-res photo (measured 2.7 to 2.8 s, section 8.2, step 3), 20 s for
  reopening the camera (Reset camera measured 2.3 to 2.5 s), 90 s for autofocus (above its own 60 s
  limit), 10 s for every other call, and 30 s to open the camera. They are set several times above
  the measured calls because a false alarm costs more (the lens is moved and an hour of photos is
  flagged) than a late one (one photo). Limit: only a call that does not finish counts. A camera
  fault that libcamera recovers from by itself, without a call hanging, is not seen.
  Checked on the rig, 2026-10-09 (SN001, focus locked at 6.04): the camera program was frozen
  (`kill -STOP`) and a photo asked for. The app answered after 30.1 s that the camera stopped
  responding; the new camera program was ready 1.1 s later, with focus locked again at 6.04, and the
  next photo was flagged as taken after a camera fault (lens reported 6.040, not flagged). Killing
  the app with SIGKILL also ended the camera program. A full-res photo took 2.70 to 2.81 s (3
  photos), against 2.67 to 2.71 s before this change; the live preview and focus zoom kept 10 and 5
  frames per second; free memory stayed above 12.8 GB of 16 GB during photos.
- *Validation.* A validation round whose photo is flagged is held back from the bands, with the
  reason shown; the operator can still count it (Aaron, 2026-10-08).
- *Not covered.* A camera fault in the middle of a run (frontend timeout, run 3g) is not detected
  yet: it happens inside the camera software and the app does not see it.

### 8.1 The repeat-photograph stability test

**Label: development check**, every run below. The chamber's own log (run 3j) records the
climate, not the area, so it is not a reference for the area.

This is the test behind the lens-return, control, restart and power-cut results. It asks whether
the rig reads the same area for the same object after a disturbance, compared with how much the
reading changes when nothing is disturbed.

**Procedure**

1. Calibration and validation are done, focus is locked, and the calibration sheets lie on the
   trays. Nothing on the table is touched for the rest of the test; the chamber stays closed.
2. **Reference photograph:** one validation-round photograph taken through the app, right before
   the disturbance (or at the start, for a control).
3. **Disturbance:** the event being tested (or none, for a control). The time is recorded in UTC.
4. **Follow-up photographs:** validation-round photographs at +0, +15, +30 and +60 minutes after
   the disturbance, taken by a script calling the app's own round endpoint. The app holds them
   back as "not moved", so they never count towards a validation; their measurements are stored.
   Focus status (locked, lens position) is recorded with each photograph.
5. **Comparison:** each calibration tag is matched to itself in the reference photograph (same
   tag ID, within 20 px; IDs repeat across sheets, so position is needed). For each photograph:
   the median and standard deviation of the change in area error over all matched tags, the
   median for the ring 1000 to 1500 px from the image centre (where the lens-dependent central
   error is largest), and the median per tray slot. Tags that do not match (moved or hidden) are
   left out and counted.
6. **Judgement:** the disturbance added nothing detectable if its changes fall within the
   control's range. Every slot change is also compared with that slot's own validation band.

Script and analysis: `reference/lens-return-2026-10-analyse.py` (reads stored tag detections,
changes nothing).

**Runs**

| Run | Disturbance | Date (UTC) | Status | Result |
|---|---|---|---|---|
| 1 | Autofocus moved the lens 4 times (distance not recorded), then re-locked at 6.15 | 2026-10-05, 07:34 | Done | Inside the control range (section 8 table) |
| Control A | None; people working in the chamber, door opened, one sheet moved, 23 tags hidden | 2026-10-05, 09:02 to 10:02 | Done, disturbed | 332 tags compared |
| Control B | None; undisturbed | 2026-10-05, 10:02 to 10:47 | Done | Median within ±0.10, slots up to 0.52 |
| 2 | App restart: the server process is killed and started again. At start-up the app drives the lens to the locked position the same way as Lock focus (0.3 below, pause, target) and waits until the camera reports it there | 2026-10-05, 10:53 and 11:15 | Done (first attempt disturbed after +0) | Inside the control range |
| 3 | Power cut at the rig: the Pi is switched off long enough to cool (for example 30 minutes), then on | 2026-10-06, 08:30 to 09:31 | Done | Large change right after, recovering within an hour (below) |

**Run 3 method, written before the run (2026-10-06).** The Pi was shut down on the evening of
2026-10-05 and left off for about 30 minutes, then booted; the app was not started and the camera
not opened until the run, so the camera did not warm up and the focus motor had been without
power. Lights at full, door closed, nothing on the table touched since the last validation round.
Two differences from steps 2 and 4 above: (1) the reference is the last validation round before
the shutdown, `2026-10-05/141511_466090` (session `20261005T141310628479`, round 3, 14:15:11 UTC),
because a fresh reference would have opened the camera; (2) the follow-up photographs are plain
captures through the app (`POST /capture`, the same full-res capture path as a round), because
that session is closed and a new session would count the first photograph as a validation round.
The app is started by hand; at start-up it drives the lens to the persisted 6.27 and restores the
lock. Photographs at +0, +15, +30 and +60 minutes after the lock is restored. Analysis as above,
each tag compared with itself in the reference.

**Run 3b method, written before it runs (2026-10-06), added after the +0 photograph** showed the
central slots blurrier than in the reference. Question: does driving the lens to both ends of its
range before driving it to the focus position restore the sharpness? Right after the +60
photograph, nothing else changed: the lens is set to the minimum, then the maximum of the
camera's probed range, then to 6.27, each held 30 s, with the reported position and the focus
score read every second (which also shows whether the lens follows commands after a full-res
capture, the open lens bug). Then Lock focus (the app's usual 0.3-below approach), then one
capture. Compared with the +60 photograph: sharpness on the tag sheets at each slot centre, tags
detected, and the per-tag area change against the reference.

**Run 3 results** (app started 08:30:54 UTC; lens reported 6.27 and locked at 08:31:01; reference
`2026-10-05/141511_466090`, 354 tags). Sharpness is the Laplacian variance of a 600 px square at
each slot centre on the tag sheets, as a ratio to the reference (1.00 unchanged).

| Photo | Time (UTC) | Tags matched | Median change | Spread (SD) | Ring 1000 to 1500 px | Largest slot median | Sharpness, median of 12 slots | Sharpness, North 3 / South 3 / South 4 |
|---|---|---|---|---|---|---|---|---|
| +0 | 08:31:03 | 291 | -1.73 | 1.03 | -1.07 | -2.81 (North 2) | 0.82 | 0.43 / 0.38 / 0.43 |
| +15 | 08:46:06 | 348 | -0.41 | 0.57 | -0.02 | -0.88 (South 1) | 0.94 | 0.79 / 0.78 / 0.82 |
| +30 | 09:01:04 | 346 | -0.38 | 0.66 | -0.08 | -1.00 (South 1) | 0.95 | 0.80 / 0.79 / 0.83 |
| +60 | 09:31:03 | 352 | -0.14 | 0.50 | +0.02 | -0.62 (South 1) | 0.97 | 0.90 / 0.91 / 0.92 |

The image did not move (tags within about 3.5 px of the reference, scale change 0.02%) and the
reported lens position was 6.27 throughout. Right after a cold start the central trays are
blurrier, fewer tags are found, and areas read about 1.7 points low; North 2 (-2.81) is outside
its band (±1.86%). Without any lens move the picture sharpens and the readings return: by +15
min most of the change is gone, by +60 the median is -0.14 and the largest slot -0.62, close to
the control's 0.52. The likely cause is the camera warming up after being cold; it was not
measured directly. **Practical consequence:** after a power cut, readings in roughly the first
15 minutes after the app opens the camera are not covered by the bands; by 60 minutes they are
close to the ordinary change over time.

**Run 3b result: the sweep did not happen; the lens bug reproduced instead.** After the 4
full-res captures of run 3 (plain `POST /capture`, no calibration, no knock, no Autofocus), the
lens was set to 0.0 and to 15.0 and held 30 s at each: every command returned 200, but all 100
per-second readings of the reported position were 6.27 and the focus score stayed between 374 and
380, so the lens did not move. Lock focus then reported success at 6.27, the position the lens
already reported. The after-sweep photograph (09:32:52) matches +60 (median -0.11, sharpness
0.96). So whether a sweep to both ends improves sharpness is still not known.

**Run 3c method, written before it runs (2026-10-06):** the run 3b sequence repeated in a freshly
restarted app (server killed and started again, start-up drive to 6.27 and lock), before any
full-res capture in that process, so the lens follows commands. Compared with the +60 and
after-sweep photographs and the reference, as in run 3b.

**Run 3c result** (restart 09:36:16 UTC, locked 6.27 at 09:36:20). The lens followed every
command: focus score 375 before, 3.1 at 0.0, 2.3 at 15.0, 336 to 340 back at 6.27 (the focus-aid
square is at table height, below the trays). Photograph 09:38:07 against the reference: 354 of
354 tags matched, median change +0.30 points (spread 0.48), ring 1000 to 1500 px +0.04, slots
-0.06 (North 4) to +0.59 (North 1). Sharpness, median of 12 slots, 1.03 (0.96 just before the
sweep); North 3 / South 3 / South 4 1.02 / 1.08 / 1.05; North 4 fell from 1.13 to 0.84.

Reading: after the sweep every tag was found again and most slots were as sharp as in the
reference, but the readings moved by about +0.4 points from just before (-0.11 to +0.30), more
than the control's median change (within ±0.17). One run, 7 minutes after +60, with a restart in
between (a restart alone moved readings +0.08 and +0.09 on 2026-10-05), so the sweep's own effect
is not separated from warming up and the restart. It does show the lens lands slightly
differently after a different route to the same reported position.

**Run 3d method, written before it runs (2026-10-06, about 11:40 UTC).** Photographs at 11:18 to
11:19 UTC (after the lens diagnosis, several app restarts and the slice 1 fix) found 318 tags
against 359 at 09:38, with the central slots about half as sharp (North 3 / South 3 / South 4
0.51 / 0.46 / 0.51), lens reported 6.27 both times and no tag moved (318 of 318 within 20 px,
median 2.2 px). Question: does driving the lens to both ends of its range, then to 6.27 and Lock
focus, restore the sharpness? With the slice 1 fix the lens follows commands after a capture.
Steps, nothing else changed, door closed: one capture; lens to 0.0, 15.0, 6.27 (15 s each, reported
position and focus score read twice a second); Lock focus; two captures. Compared: tags found,
sharpness per slot against the 2026-10-05 reference, and per-tag area change against the first
capture. Raw data: `/home/pi/scratch/lens-fix-check-2026-10-06/`.

**Run 3d result.** Before the run Aaron had moved the lens and locked it again at 6.27 (after a
capture, through the app). The lens followed every command (focus score 3.1 at 0.0, 2.3 at 15.0,
375 back at 6.27).

| Photo | Time (UTC) | Tags found | Sharpness, median of 12 slots | North 3 / South 3 / South 4 | Median change against P1 |
|---|---|---|---|---|---|
| (11:18, before Aaron's lock) | 11:18:32 | 318 | 0.90 | 0.51 / 0.46 / 0.51 | |
| P1, before the sweep | 11:30:03 | 341 | 0.93 | 0.66 / 0.63 / 0.69 | |
| P2, after sweep and lock | 11:31:01 | 339 matched | 0.93 | 0.82 / 0.81 / 0.86 | +0.39 (spread 0.43) |
| P3, 5 s later | 11:31:06 | 338 matched | 0.95 | 0.85 / 0.87 / 0.90 | +0.50 (spread 0.50) |
| (09:38, after run 3c's sweep) | 09:38:07 | 359 | 1.03 | 1.02 / 1.08 / 1.05 | |

Reading: with the lens reported at 6.27 every time, the sharpness of the central slots ranged
from about half to fully that of the reference over the day, depending on the lens's history.
The sweep raised it, but not to the 09:38 level. Readings moved with it: +0.39 points after the
sweep, and P3 moved a further +0.11 from P2 with no command between them except the drive back
after P2's capture. This does not reopen the closed central-error investigation, but it measures
that the error at one reported lens position is not fixed from one lens history to the next.

**Run 3e method, written before it runs (2026-10-06, about 11:55 UTC): does the static tag 500
show it?** During an experiment no one will re-validate, so a change in the lens landing has to
be seen in the photographs themselves. Tag 500 (section 3) never moves, so a change in its
apparent area or sharpness between photographs comes from the camera side. Question: when the
calibration tags' readings change with the lens history, does tag 500 change too, and by more
than its photograph-to-photograph noise (0.15% in area between two photographs at 11:45)? Four
conditions, 2 captures each, nothing on the table touched, door closed: (1) nothing changed;
(2) lens to 0.0, 15.0, 6.27 (10 s each), Lock focus; (3) app restart (start-up drive to 6.27);
(4) the sweep of (2) again. For each capture: tag 500's area in pixels and the sharpness of a
500 px square around it; the calibration tags' median area error with the current calibration,
for all tags, the North row and the central slots (North 3, North 4, South 3, South 4). Compared
as changes against the first capture of condition 1. Raw data:
`/home/pi/scratch/lens-fix-check-2026-10-06/tag500-test/`.

**Run 3e result** (11:53 to 11:55 UTC; the lens followed every command, Lock focus confirmed 6.27
each time). Changes against the first capture; calibration tags in points of area error:

| Capture | Tag 500 area | Tag 500 sharpness | Tags | All tags | North row | Central slots |
|---|---|---|---|---|---|---|
| 1 nothing changed, a | 0.00% | 30.8 | 350 | 0.00 | 0.00 | 0.00 |
| 1 nothing changed, b | -0.26% | 30.8 | 345 | -0.03 | -0.16 | +0.02 |
| 2 sweep and lock, a | -0.27% | 30.1 | 349 | +0.03 | -0.02 | +0.06 |
| 2 sweep and lock, b | -0.12% | 32.4 | 350 | +0.18 | +0.03 | +0.13 |
| 3 app restart, a | -0.13% | 34.2 | 351 | +0.40 | +0.19 | +0.25 |
| 3 app restart, b | +0.13% | 35.9 | 352 | +0.29 | +0.15 | +0.16 |
| 4 sweep again, a | +0.14% | 34.2 | 352 | +0.33 | +0.20 | +0.30 |
| 4 sweep again, b | +0.07% | 36.6 | 351 | +0.40 | +0.22 | +0.32 |

Reading: none of the four conditions moved the calibration tags by more than 0.40 points this
time, much less than the cold start (-1.73) or the 11:18 photographs. Tag 500's area varied
-0.27% to +0.14% with no pattern; two photographs 5 s apart differed by 0.26%, so its area cannot
show a change of this size. Its sharpness rose 19% (30.8 to 36.6) while the tags rose 0.40 points,
which may track the change but is not shown by 8 photographs. Not answered: whether tag 500 shows
a larger change. That needs a condition that is known to move the readings by about a point or
more.

**Run 3f method, written before it runs (2026-10-06, about 12:10 UTC).** A change of known size:
lens set to 6.17 and Lock focus, 2 captures; set to 6.37 and Lock focus, 2 captures; set to 6.27
and Lock focus, 2 captures. From the central-error investigation, 0.1 of lens position moves the
central readings by about 1.2 points. These are test settings, not recommended positions; the
experimenter's 6.27 is restored at the end. Same quantities as run 3e, as changes against the
first 6.27 capture. Raw data: `/home/pi/scratch/lens-fix-check-2026-10-06/tag500-test-3f/`.

**Run 3f result** (12:07 to 12:08 UTC; every lock confirmed). Changes against the first 6.27
capture; calibration tags in points of area error:

| Capture | Tag 500 area | Tag 500 sharpness | Tags | All tags | North row | Central slots |
|---|---|---|---|---|---|---|
| 6.27, a | 0.00% | 28.5 | 341 | 0.00 | 0.00 | 0.00 |
| 6.27, b | -0.25% | 28.7 | 346 | -0.01 | -0.07 | -0.06 |
| 6.17, a | +0.27% | 49.2 | 355 | +0.58 | +0.67 | -0.09 |
| 6.17, b | +0.16% | 48.8 | 355 | +0.69 | +0.71 | +0.14 |
| 6.37, a | -0.41% | 22.5 | 274 | -0.97 | -1.03 | -0.90 |
| 6.37, b | -0.35% | 22.6 | 279 | -1.01 | -1.18 | -1.00 |
| 6.27 again, a | -0.26% | 28.6 | 346 | -0.00 | -0.04 | -0.12 |
| 6.27 again, b | -0.44% | 28.1 | 342 | -0.05 | -0.03 | -0.08 |

Reading: a lens change that moves the calibration tags by +0.6 to -1.0 points changes tag 500's
**sharpness** by +72% and -21%, against about 2% between repeated photographs at one position;
returning to 6.27 brought it back to within 1% (28.1 to 28.6). Tag 500's **area** changed by
only +0.2% and -0.4%, about as much as its repeat noise (0.25%), so its area is not a usable
signal. Tag 500's sharpness is a usable detector of a change in the lens landing. Not measured:
its relation to the readings is not a straight line, so it can say "changed", not by how many
points; the sharpness score also depends on
light, so a change of chamber lighting would show too.

**Run 3g (2026-10-06, 12:46 UTC): a case tag 500 does not show.** At 12:37 UTC the camera stopped
delivering frames ("Camera frontend has timed out") just after three app reloads in about a
minute (code edits) while the preview was being read; the app was restarted at 12:44. Then, with
nothing else changed, lights as before (exposure 3.4 ms, same mean brightness), the tag 500
reference was set (12:46:32) and the lens locked at 6.37 and back at 6.27, one capture each.
Sharpness per slot against the 2026-10-05 reference, and changes against the reference capture:

| Capture | North 3 / South 3 / South 4 | Tags found | Calibration tags, all / central | Tag 500 sharpness (app's check) |
|---|---|---|---|---|
| 12:07 (run 3f, 6.27, before the timeout) | 0.67 / 0.61 / 0.74 | 341 | | |
| 12:46:32, 6.27 (reference set) | 0.36 / 0.31 / 0.39 | 257 | 0.00 / 0.00 | 33.5 (reference) |
| 12:46:37, 6.27 | | 257 | -0.03 / +0.07 | +2.9%, OK |
| 12:46:44, 6.37 | 0.27 / 0.26 / 0.33 | 155 | -0.99 / -1.13 | +3.7%, OK |
| 12:46:50, 6.27 | | 264 | +0.05 / +0.21 | +1.1%, OK |

Reading: after that restart the central slots were about half as sharp as at 12:07, at the same
reported 6.27, and a lens change that moved the readings by -1.0 points did not change tag 500's
sharpness by more than 4%. So tag 500 at the north table edge does not reliably show a change in
the central trays; in run 3f it did. The reference set at 12:46 was taken in the blurred state and
is not a valid reference. Where a reference target sits matters: tag 500 is at tray height but at
the north edge of the frame, and its sharpness did not stand for the trays in the middle.
(Corrected 2026-10-06: an earlier version of this section said tag 500 sits at table height; it
sits at tray height.)

**Tag 500 focus sweep (2026-10-06, 13:38 to 13:39 UTC).** Can tag 500 serve as a focus target?
The app's focus-aid square was put on tag 500 (preview coordinates 719, 181; 64 px, about the
tag and a margin) and the lens stepped upward from 5.50 to 7.00 in steps of 0.05, approached from
5.2, 0.8 s after each step, focus score read 3 times per step (repeat readings within about 2%).
Afterwards the focus-aid square was put back and the lens locked at the experimenter's 6.27.

| Lens | 5.50 | 5.75 | 5.90 | 6.00 | 6.05 | 6.10 | 6.15 | 6.20 | 6.25 | 6.30 | 6.35 | 6.45 | 6.60 | 6.80 | 7.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Score (mean of 3) | 73 | 196 | 333 | 538 | 451 | 544 | 576 | 497 | 563 | 653 | 522 | 371 | 244 | 114 | 66 |

Result: tag 500's sharpness rises 10 times from the ends of the sweep to the top, so it is a
usable focus target. The top is broad and uneven: above half the highest score from 5.90 to 6.45,
the highest single step at 6.30, and lower steps at 6.05 and 6.20 inside the peak. A parabola fit
over 5.75 to 6.65 puts the peak at 6.20 (6.19 over 5.90 to 6.50). The lens position is reported on
the camera's 0 to 15 scale; it is not a calibrated distance, so no camera-to-tag distance follows
from it. One sweep; repeatability not measured. Raw data:
`/home/pi/scratch/lens-fix-check-2026-10-06/tag500-sweep.txt`.

**Run 3h method, written before it runs (2026-10-06, about 14:10 UTC): can the tray tags correct
a lens-landing change?** Every tray now carries an identity tag (IDs 1 to 12, nominal 30 mm,
east-west calliper readings of a sample 30.00, 29.96, 30.27, 29.99, 29.84, 30.01, 29.92, 30.01 mm,
mean 30.00, SD 0.12; a few mm above the tray surface; 9 of 12 found in a photograph at 14:07).
Lens locked at 6.27, 6.37, 6.17 and 6.27 again (test settings), 2 captures each. For each capture
and each tray with a found tray tag: the tray tag's side length in pixels against the first 6.27
capture gives a correction factor (old side / new side)², and the calibration tags in that tray
are compared with the first capture before and after multiplying their area by it. Question: does
the correction bring the calibration tags back to their 6.27 readings? Raw data:
`/home/pi/scratch/lens-fix-check-2026-10-06/traytag-test/`.

**Run 3h result** (14:08 UTC; the lens was locked at 6.17 before 6.37, the reverse of the order
written above, which does not change the comparison). 9 tray tags found in every capture (1, 2,
4, 5, 7, 8, 9, 10, 11; about 144 to 148 px across), each in its own slot. Mean absolute change of
the slot medians against the first capture, in points:

| Capture | Uncorrected | Each tray corrected by its own tag | All corrected by the median tray-tag factor | Median tray-tag area factor |
|---|---|---|---|---|
| 6.27, repeat | 0.18 | 0.46 | 0.23 | +0.16% |
| 6.17, a | 0.61 | 0.53 | 0.56 | -0.66% |
| 6.17, b | 0.67 | 0.72 | 0.69 | -0.95% |
| 6.37, a | 0.69 | 0.78 | 0.59 | +0.13% |
| 6.37, b | 0.56 | 0.66 | 0.27 | +0.41% |
| 6.27 again, a | 0.14 | 0.55 | 0.19 | -0.12% |
| 6.27 again, b | 0.12 | 0.65 | 0.13 | +0.07% |

Reading: **correction does not work with these tags.** Correcting each tray by its own tag made
the slots worse (0.18 to 0.46 even with nothing changed; South 3 was pushed off by about 1 to 2
points in every capture after the first), because a single 30 mm tag's size is too noisy for it.
One table-wide factor changed little, because a lens change does not move all trays the same way
(at 6.17 North 2 rose 1.0 point while North 4 fell 0.9). **Detection is one-sided:** the median
tray-tag factor moved -0.66% and -0.95% at 6.17 (repeat noise ±0.16%), but only +0.13% and
+0.41% at 6.37, while the calibration tags moved -0.6 to -0.8 points. One run.

**Run 3i method, written before it runs (2026-10-06, about 14:20 UTC): how far does an app
restart move the readings?** The remaining risk during an experiment is a restart or power cut,
after which the lens is driven back to the stored position but may land differently. Steps,
chamber closed and untouched, lens locked at 6.27: 2 reference captures; then 5 times: app
restart (server process killed and started again; at start-up it drives the lens to 6.27 the one
consistent way and restores the lock), 2 captures. For each capture, against the first reference
capture: median change of the calibration tags' area error (all, central slots North 3, North 4,
South 3, South 4, and the largest slot), tags found, and the median tray-tag area factor (11 tray
tags; tag 6 at the frame edge is not found). Raw data:
`/home/pi/scratch/lens-fix-check-2026-10-06/restart-test/`.

**Run 3i result** (14:20 to 14:21 UTC; 5 fresh server processes, each locked at 6.27 within about
3 s, no camera errors). Against the first reference capture, in points:

| Capture | Tags matched | All tags | Central slots | Largest slot | Tray-tag area factor |
|---|---|---|---|---|---|
| reference b | 337 | +0.00 | +0.01 | -0.15 (South 2) | -0.01% |
| restart 1 a / b | 339 / 339 | +0.05 / -0.02 | +0.09 / -0.01 | +0.18 / -0.23 | -0.08% / -0.38% |
| restart 2 a / b | 338 / 337 | -0.01 / +0.02 | +0.08 / +0.02 | -0.32 / -0.24 | -0.30% / -0.16% |
| restart 3 a / b | 340 / 340 | +0.02 / -0.03 | +0.08 / +0.05 | -0.38 / -0.22 | -0.12% / -0.40% |
| restart 4 a / b | 338 / 340 | +0.01 / +0.03 | +0.06 / +0.04 | +0.17 / -0.39 | -0.06% / -0.17% |
| restart 5 a / b | 337 / 338 | +0.01 / -0.02 | +0.02 / +0.04 | -0.30 / -0.21 | -0.08% / -0.14% |

Reading: **an app restart, with the camera warm, does not move the readings.** Across 5 restarts
the median stayed within ±0.05 points, the central slots within +0.09, and every slot within
±0.39, inside the change over time seen with nothing done (slots up to 0.52). This agrees with
the 2026-10-05 restart runs (+0.08, +0.09). The large changes of 2026-10-06 came with other
events: the cold start (-1.73, recovering over an hour), the camera frontend timeout at 12:37 UTC
followed by a restart (central slots about half as sharp), and the lens diagnosis with many full
sweeps (11:18). Which of those features (a cold camera, a stalled camera, many lens moves) causes
the shift is not separated; these tests show what is safe (restarts) and what is not (a cold
start, and a camera fault).

**Run 3j method, written before it runs (2026-10-06, about 19:10 UTC): do readings stay steady
over 2 hours of one photo a minute, when photos no longer reopen the camera or move the lens?**
Since commit `5f068bf` a photo switches the camera back to its preview setting and leaves the lens
alone; the camera is reopened only before a lens command (TODO.md, "Plan: nothing moves the lens
during an experiment", slice 1). This is the path every photo will take during an experiment,
unattended. Steps: chamber closed and untouched, calibration sheets on the trays as in run 3i,
lens locked at 6.27, server running `5f068bf` (restarted warm at 19:07 UTC). A script calls the
app's own `POST /capture` once a minute for 120 photos (2 hours) and records for each: UTC time,
capture duration, the lens position, exposure time and gain from the photo's record, and the focus
status. Comparison against the first photo, as in run 3i (`analyse.py` adapted): calibration tags
matched by ID and position (within 20 px), median change in area error for all tags, for the
central slots (North 3, North 4, South 3, South 4) and per slot; tags matched. Sharpness
(Laplacian variance, as the focus score) of a 500 px square at the centre of each slot box of the
2026-10-05 validation (`20261005T141310628479`), as a percentage of the first photo.
Judgement, fixed before any data: the photo path adds nothing detectable if every photo's all-tag
median stays within ±0.10 points and every slot within ±0.52 points of the first photo, the range
of Control B (45 minutes, nothing done), and no sharpness square falls by more than 20% (a decision,
not a measurement: the camera fault in run 3g halved the central sharpness). The reported lens
position is recorded but not judged: on this path a camera that ignores lens writes reports the
old position whatever happens, so it cannot show a change. Photos taken while focus is not locked
at 6.27 (someone unlocks it) are left out; a photo whose exposure time differs from the first by
more than a factor 2 (chamber lights changing) is flagged, and if the lights go off the run ends
there and is reported as shorter. Limits: there is no 2-hour control without photos, so a slow
drift could come from time and temperature, not from the photo path; this run can show the path
is safe, and a drift would not by itself show it is unsafe. One run, one lens position, chamber
lights on, warm camera; it does not cover a cold start or a camera fault. At the end the live
preview is checked for frames (on 2026-10-05 it stopped once after a calibration on this path).
Raw data: `/home/pi/scratch/lens-noreopen-2026-10-06/`.

**Run 3j result** (19:10:46 to 21:09:46 UTC; 120 of 120 photos, no errors, focus locked at 6.27 in
every photo, capture 2.66 to 2.94 s, live preview still streaming at the end). One change to the
method after the run started and before any result was looked at: auto exposure was off
(exposure time 3429 in every photo), so exposure time could not show the lights going out; the
mean brightness of each photo was used instead (below half the first photo's counts as dark).
Brightness stayed between 104.5 and 105.1, so the lights stayed on and no photo was left out.
Tags matched 328 to 337. Against the first photo, in points:

| Photos (10 a block) | Start (UTC) | All tags, median of block | All tags, range | Central slots, median | Largest slot | North 3 sharpness, median |
|---|---|---|---|---|---|---|
| 0 to 9 | 19:10 | +0.12 | -0.06 to +0.29 | +0.07 | 0.62 | +11% |
| 10 to 19 | 19:20 | +0.09 | -0.05 to +0.14 | +0.04 | 0.44 | +6% |
| 20 to 29 | 19:30 | +0.12 | -0.05 to +0.28 | +0.09 | 0.55 | +10% |
| 30 to 39 | 19:40 | +0.05 | -0.06 to +0.10 | +0.02 | 0.31 | +3% |
| 40 to 49 | 19:50 | +0.13 | -0.06 to +0.27 | +0.07 | 0.53 | +11% |
| 50 to 59 | 20:00 | +0.03 | -0.03 to +0.10 | +0.01 | 0.30 | +5% |
| 60 to 69 | 20:10 | +0.12 | +0.05 to +0.31 | +0.07 | 0.57 | +11% |
| 70 to 79 | 20:20 | +0.04 | -0.07 to +0.11 | +0.02 | 0.41 | +4% |
| 80 to 89 | 20:30 | +0.15 | +0.04 to +0.30 | +0.06 | 0.55 | +12% |
| 90 to 99 | 20:40 | +0.02 | -0.04 to +0.21 | +0.00 | 0.44 | +2% |
| 100 to 109 | 20:50 | +0.11 | +0.02 to +0.33 | +0.06 | 0.53 | +10% |
| 110 to 119 | 21:00 | +0.01 | -0.08 to +0.27 | +0.01 | 0.59 | +3% |

Judged against the limits fixed before the run: **not passed.** The all-tag median reached +0.33
(limit ±0.10) and the largest slot +0.62 (North 5; limit ±0.52). Sharpness passed: no square fell
by more than 5.2% (limit 20%).

What the excess is: **a repeating cycle of about 19 minutes**, not a drift. Six times in the 2
hours the all-tag median rose within 2 or 3 photos to about +0.25 to +0.33, then fell slowly over
about 16 minutes to about -0.05 (time shift with the highest correlation: 19 photos, 0.75). The
sharpness of the slot squares rose and fell with it (correlation 0.87 with the all-tag median;
North 3 up to +23%, South 3 up to +21%). The cycle did not grow: the peaks were +0.29 in the first
cycle and +0.27 in the last, the low points about -0.05 throughout, and the last 10 photos read
+0.01. The photo path does the same thing every minute, so it does not by itself explain a
19-minute cycle; the chamber's own log shows it goes with the chamber's temperature and humidity
cycle (see "Run 3j against the chamber's own record" below). The first photo fell near a low point of the
cycle, which is why the medians are mostly positive.

Reading: over 2 hours of unattended photos without reopening the camera, the readings did not
wander away; they returned to the same low point every cycle, and the lens did not lose
sharpness. But readings at a fixed lens position swing by about 0.35 points in the median and up
to about 0.6 points in a slot, with a period of about 19 minutes, more than the control range used
as the limit. The control (Control B, photos every 15 minutes) would not have shown a 19-minute
cycle as one. This is the same photo path the 2026-10-05 validation, the controls and the bands
were measured with: the camera was reopened per photo only from commit `a58e720` (2026-10-06,
11:20 UTC) until `5f068bf`, and that path was never run at one photo a minute. One run; whether the cycle is also there with the camera reopened per photo, at
other times of day, or with the chamber lights off was not measured.

**Run 3j against the chamber's own record, method written 2026-10-07 before the comparison.**
Does any chamber reading follow the 19-minute cycle? The chamber controller logs once a minute in
local time (Amsterdam, UTC+2): temperature, humidity and CO2 (set and actual), 9 light channels
and `Bath_H1` (export `/home/pi/scratch/D6_2026.09.07-2026.10.07.csv`, made 2026-10-07 about
10:00 local). The rows for run 3j's window (2026-10-06 21:10 to 23:10 local, 19:10 to 21:10 UTC)
are matched to each photo by the nearest minute after converting to UTC. For each chamber column:
its range in the window, the time shift (5 to 40 minutes) at which it best matches itself (its own
period), and its correlation with run 3j's all-tag median at shifts of -10 to +10 minutes (the
chamber may lead or lag the photos). A column is said to follow the cycle if its own period is 15
to 25 minutes and its best correlation with the all-tag median is above 0.5 in size (**decision**).
A column that does not change in the window is reported as constant. This only shows whether a
chamber reading moves with the cycle; it does not show that it causes it.

**Result** (149 chamber rows, 18:56 to 21:24 UTC; script and output
`/home/pi/scratch/lens-noreopen-2026-10-06/chamber_compare.py`, `chamber_compare.json`):

| Column | Range in the window | Own period | Best correlation with the all-tag median | Shift | Follows the cycle |
|---|---|---|---|---|---|
| T_Actual (air temperature) | 19.8 to 20.3 °C | 19 min (r 0.81) | +0.84 | chamber 1 min ahead | **yes** |
| RH_Actual (humidity) | 57 to 62% | 19 min (r 0.78) | -0.76 | chamber 1 min behind | **yes** |
| CO2_Actual | 430 to 460 ppm | 5 min | +0.29 | 0 | no |
| Bath_H1 | 0 to 100 | 37 min (r 0.20) | -0.22 | +4 min | no |
| T_Set, RH_Set, CO2_Set, all 9 light channels | constant (20 °C, 60%, 300 ppm; CoolWhite 25.02, others 0) | | | | constant |

Reading: **the 19-minute cycle in the readings goes with the chamber's own temperature and
humidity cycle.** When the air was warmer (by up to 0.5 °C) the areas read larger and the photos
were sharper; humidity moved the opposite way, as it does when air warms. The lights did not change.
This shows that the readings move with the chamber's climate cycle, not which part of it, or what
in the camera, causes the change. Since the chamber's cycle depends on the experiment and the air
handler (Aaron, 2026-10-07), the size and period of this swing may differ between experiments.

Raw data for runs 3 to 3c:
`/home/pi/scratch/lens-coldstart-2026-10-06/` (`log.txt`, `log3b.txt`, `watch3b.txt`, scripts).

Detailed results: `reference/lens-return-2026-10.md`.

![The 12-sheet table photographed at 09:38 and at 11:18](figures/8.1/overview-0938-vs-1118.jpg)

*Figure 8.1-a. The table with the 12 validation sheets in their slots, the photograph of 09:38:07 UTC (left) and of 11:18:32 UTC (right) on 2026-10-06, as compared in run 3d above (sides by the file name; the image carries no labels). Copied into `docs/figures/` on 2026-10-23 from `~/scratch/lens-fix-check-2026-10-06/overview_0938_vs_1118.jpg`, scaled down.*

### 8.2 Camera swap comparison (method written 2026-10-07, before any step runs)

**Labels:** development check for steps 0, 1 and 3 to 6, the overnight run, the packing foam and
the central check; validation for the step 2 session and the validation after the recalibration,
each also marked at its result.

**Why.** The Arducam used since the rebuild may have been damaged (Aaron, 2026-10-07): after a
full-res photo its lens stops following commands (section 8.1, run 3b and the diagnosis), a camera
fault on 2026-10-06 left the central trays about half as sharp, and the 2026-10-07 validation read
about 0.85 points lower than the 2026-10-05 one. A new camera of the same model is fitted and the
key tests are repeated, so each result can be compared with the old camera's. This compares the
two cameras; it does not look for causes.

**Before starting.** Record both cameras' serial numbers and the lens position the new camera is
locked at (the operator's choice). The old camera is kept untouched. Swapping means switching the
Pi off, so the first hour after power-on is a cold start (section 8, table): no step starts until
60 minutes after the Pi is switched on with the new camera. Same printed sheets (30.0 mm tags),
same trays and table, chamber door closed for every photograph, lights on. Raw data:
`/home/pi/scratch/camera-swap-2026-10/`.

**Steps and how each is judged** (limits fixed now; "different" means larger than the old camera
showed with nothing done):

| Step | What | Old camera | Judged |
|---|---|---|---|
| 0 | Swap, square, focus and lock (operator) | lens 6.27 | Recorded only |
| 1 | Calibrate with the wizard | tags found and fit as in section 5 | Recorded and compared; no pass or fail |
| 2 | Validate: 3 rounds, 10 minutes apart, door closed | 2026-10-07 validation above | Per slot: the band and median compared. A slot median differing by more than 0.62 points (the largest slot change with nothing done, run 3j) counts as different, but only if the lens position matches 6.27 within 0.01; otherwise the comparison is reported with the lens difference noted (the central error changes about 1.2 points per 0.1) |
| 3 | Photo-to-photo noise: 10 photos in a row, nothing touched | per-tag standard deviation 0.27 to 0.46 points | Different if the median per-tag standard deviation is outside 0.27 to 0.46 |
| 4 | Stuck lens: `reference/lens-unresponsive-2026-10-diagnose.py`, server stopped | after one photo, lens writes accepted and not followed; follows after a close and reopen | Follows or does not follow (yes or no); tells whether the fault belongs to the old camera or to the model |
| 5 | Restarts: 5 warm restarts, 2 photos each (as run 3i) | median within ±0.05 points, every slot within ±0.39 | Different if a median exceeds ±0.10 or a slot ±0.52 (Control B) |
| 6 | 2 hours unattended: one photo a minute (as run 3j) | a cycle of about 19 minutes, median swing about 0.35 points, largest slot 0.62 | Cycle present if the median's correlation with itself 15 to 25 photos later peaks above 0.5; swing and largest slot compared. Present again means it comes from the chamber, not the camera |

**Optional, only if Aaron asks for them:** a planned cold start (as run 3: Pi off about 30
minutes, photos at +0, +15, +30, +60 minutes), and the two-height test (section 9.1).

Each step's result is added here when it is done, with its date, times (UTC), session or capture
IDs and the raw data path.

**Step 0 result (2026-10-07, recorded only).** Old camera serial SN000 (kept untouched), new
camera serial SN001 (serials as given by Aaron). The Pi was switched on with the new camera at
11:20 UTC, so the cold start ended at 12:20 UTC. The server ran from the m2-camera-swap branch.
Aaron fitted, squared and focused the new camera and first locked it at 6.23. After the cold-start
data below, he unlocked, refocused and locked at **6.16** (between 11:59 and 12:22 UTC, server
log), and confirmed 6.16 as his chosen position for every remaining step. The old camera was at
6.27: a difference of 0.11, which at about 1.2 points of central error per 0.1 (step 2 above) is
about 1.3 points.

*Cold-start data, not used to judge any step:* a calibration made 25 minutes after power-on
(`20261007T114505498348`, 11:45 UTC, residual 0.50%, 30.0 mm tags, lens 6.23) and a validation
of it (session `20261007T114611264170`, rounds at 11:46 and 11:58 UTC). Both started inside the
first hour after power-on, so under the rule above they do not count; step 1 was repeated after
12:20 UTC.

**Step 1 result (2026-10-07, recorded and compared, no pass or fail).** Calibration
`20261007T122200583188`, 12:22 UTC (62 minutes after power-on), lens 6.16, focus locked, 30.0 mm
tags, 50 mm corner tags, table span 1494 x 1171 mm as entered. Calibration files:
`/var/lib/npec-rig/calibration/20261007T122200583188.json` and its `frames/` and `heatmaps/`.

| | Old camera SN000 (`20261005T141101923639`) | New camera SN001 (`20261007T122200583188`) |
|---|---|---|
| Calibration tags found | 355 | 355 |
| Corner tags found | 4 | 4 |
| Scale field residual | 0.52% | 0.49% |
| Holdout coverage error | 0.4% | 0.4% |
| Mean scale | 4.856 px/mm | 4.865 px/mm (+0.17%) |
| Lens position | 6.27 | 6.16 |

The new camera finds the same tags and the plane fits them as well as for the old camera. The
mean scale differs by 0.17%, which is expected when a camera is refitted and squared again; no
limit was set for it. The wizard also reported: scale varies 1% across the calibrated area, worst
top-left, 0.6% higher top-left than bottom-right; area-scale error 0.8% mean over 355 tags; shape
distortion 0.01% mean, worst tag 395 at -0.06%. The 11:45 cold-start calibration at lens 6.23 gave
4.864 px/mm and 0.50%, close to this one.

**Label: validation.**

**Step 2 result (2026-10-07).** Validation session `20261007T122525038952` of calibration
`20261007T122200583188`, lens 6.16 locked, chamber door closed. Rounds at 12:26, 12:38 and
12:51 UTC (24.8 minutes first to last, shortest gap 11.8 minutes); 93%, 93% and 86% of tags
moved; 85 to 90 tags per slot. The rig's checks: validated, no problems, no flagged or
inconsistent slots; the largest move of a slot median between rounds 0.60 points (old camera
1.31). Raw data: `/home/pi/scratch/camera-swap-2026-10/step2/` (`validation_sessions.json`, all
sessions as the server reported them at 12:51 UTC, and `compare.py`, which makes the table below).

| Slot | Band, old | Band, new | Median, old | Median, new | Change |
|---|---|---|---|---|---|
| North 1 | ±3.3% | ±2.7% | -0.90 | +0.88 | +1.78 |
| North 2 | ±2.5% | ±1.7% | -0.80 | +0.51 | +1.31 |
| North 3 | ±2.9% | ±1.7% | -1.36 | -0.22 | +1.14 |
| North 4 | ±2.3% | ±2.1% | -0.25 | -0.38 | -0.13 |
| North 5 | ±2.4% | ±1.8% | -0.71 | -0.50 | +0.21 |
| North 6 | ±3.0% | ±1.9% | -0.91 | +0.33 | +1.24 |
| South 1 | ±2.8% | ±1.9% | -1.33 | -0.05 | +1.28 |
| South 2 | ±2.2% | ±1.3% | -0.76 | +0.22 | +0.98 |
| South 3 | ±1.5% | ±2.0% | -0.16 | -0.05 | +0.11 |
| South 4 | ±1.6% | ±2.5% | +0.11 | -0.58 | -0.69 |
| South 5 | ±3.1% | ±1.7% | -1.20 | -0.34 | +0.86 |
| South 6 | ±2.2% | ±1.9% | -0.37 | +0.64 | +1.01 |

*Against the limit fixed above.* The lens position (6.16) does not match the old camera's (6.27)
within 0.01; it differs by 0.11. So, as fixed beforehand, the 0.62-point limit is not applied and
no slot is called the same or different; the comparison is reported with the lens difference
noted (about 1.3 points of central error at 1.2 points per 0.1). For the record, 9 of 12 slot
medians changed by more than 0.62 points (from -0.69 to +1.78).

*What the comparison does show.* Bands: ±1.3% to ±2.7% on the new camera against ±1.5% to ±3.3%
on the old; 10 of 12 slots narrower, 2 wider (South 3, South 4). Median of the slot medians: -0.05
points against -0.78 (the old camera read +0.07 on 2026-10-05). This compares two cameras at two
lens positions; it does not say which of the two, if either, caused the change.

**Step 3 result (2026-10-07): different, lower.** 10 photos in a row through the app's
`POST /capture`, 12:57:31 to 12:57:58 UTC (2.7 to 2.8 s each), captures `2026-10-07/125733_446195`
to `2026-10-07/125758_010168`, nothing touched, chamber door closed, lens 6.16 locked in every
photo, exposure 3793 µs and gain 1.0 in every photo, calibration `20261007T122200583188`. Method:
each calibration tag matched by ID and position (within 20 px of the first photo); the standard
deviation (n-1) of its area error over the 10 photos; the median over tags. Raw data and scripts:
`/home/pi/scratch/camera-swap-2026-10/step3/` (`step3.py` took the photos, `analyse.py` makes
`results.json`).

| | Old camera SN000 | New camera SN001 |
|---|---|---|
| Median per-tag standard deviation | 0.27 to 0.46 points (2026-10-01; a different statistic, see the note below) | **0.15 points** |
| Tags followed through every photo | | 355 of 355 |
| Per-tag spread, middle half of tags | | 0.12 to 0.19 points |
| Largest tag | | 0.37 points |
| Per-slot medians | | 0.12 to 0.17 points |
| Whole-photo median error, photo to photo | | -0.09 to +0.00 points |

*Against the limit fixed above.* 0.15 is outside 0.27 to 0.46, so the new camera is different: its
photo-to-photo noise is about half the old camera's. One caution about the comparison itself: the
old figure came from the light-level test of 2026-10-01 (`reference/arducam-central-error-2026-10.md`,
test 6), with automatic exposure compensating three light levels, and its record does not give the
number of photos or how the standard deviation was summarised. Today's photos had fixed exposure.

*Note added 2026-10-08.* The old figure's method has since been found (section 8, first row): one
photo per light level, and 0.27 and 0.46 are standard deviations of the difference between two
photos, not of one photo, and each pair also differed in light level. For one photo that is at
most about 0.19 to 0.33 points. The new camera's 0.15 is still lower, but by less than half, and the two tests differ in exposure (automatic over three
light levels against fixed), so the size of the difference is not established.
So the difference may come partly from the conditions, not only from the camera. The limit was
applied as written, not changed.

**Step 4 result (2026-10-07): does not follow, as the old camera.** Server stopped 13:02 UTC,
`reference/lens-unresponsive-2026-10-diagnose.py` run with the camera-swap branch's code, one case
per process (a fresh camera each time), chamber door closed, lights on. Lens positions used: the
persisted 6.16 and 4.66 (1.5 below, chosen only for a large sharpness change). Each write watched
for 90 s: the position the camera reports, frames flowing, and the sharpness of the central third.
Raw data: `/home/pi/scratch/camera-swap-2026-10/step4/` (one `.csv` and `.json` per case).

| Case (UTC start) | Lens write | Reported position | Sharpness | Followed |
|---|---|---|---|---|
| No photo (13:03) | 6.16 to 4.66 | 4.66 in 0.58 s | 1067 to 19 | yes |
| | 4.66 to 6.16 | 6.16 in 0.57 s | 19 to 1103 | yes |
| After 1 full-res photo (13:07) | 6.16 to 4.66 | stayed 6.16 for 90 s | 1105 to 1104 | **no** |
| After 1 photo, camera closed and reopened (13:12) | 6.16 to 4.66 | 4.66 in 0.57 s | 1087 to 19 | yes |
| | 4.66 to 6.16 | 6.16 in 0.58 s | 19 to 1098 | yes |

Frames kept flowing in every case. The write after a photo was accepted without an error and not
followed, and the camera kept reporting the old position, exactly as the old camera did (section
8.1, run 3b and the diagnosis). A close and reopen cures it on both cameras. So the fault is not
peculiar to the old camera: it comes with this camera model or with the software shared by both
setups; this step does not separate those two. The app already works around it (photos do not move
the lens; the camera is reopened before any lens command, TODO "Plan: nothing moves the lens during
an experiment", slice 1). Every case ended with the lens driven back to 6.16. The server was
restarted at 13:18 UTC and reported focus locked at 6.16.

**Step 5 result (2026-10-07): same as the old camera.** As run 3i: 2 reference photos, then 5
times (warm app restart by killing the whole server process family, relaunch from the camera-swap
branch, wait until focus reports locked; 2 photos). 13:21:56 to 13:22:47 UTC, about 3.4 s per
restart (as in run 3i), lens 6.16 and locked after every restart and in every photo, chamber door
closed, calibration `20261007T122200583188`, slots from validation `20261007T122525038952`. Each
calibration tag compared with itself in the first reference photo (matched by ID and within
20 px). Raw data: `/home/pi/scratch/camera-swap-2026-10/step5/` (`step5.sh`, `log.txt`,
`photos.txt`, `analyse.py`, `results.json`).

| Photo | Tags | Median change | Central slots | Largest slot change |
|---|---|---|---|---|
| Reference b | 355 | -0.03 | -0.04 | North 5 -0.15 |
| Restart 1 a / b | 355 / 355 | +0.01 / -0.04 | +0.01 / -0.03 | South 4 -0.11 / North 5 -0.16 |
| Restart 2 a / b | 355 / 355 | +0.02 / -0.01 | +0.05 / +0.02 | North 3 +0.11 / North 6 -0.24 |
| Restart 3 a / b | 355 / 355 | +0.05 / -0.02 | +0.06 / +0.01 | North 3 +0.11 / North 5 -0.16 |
| Restart 4 a / b | 355 / 355 | +0.06 / +0.02 | +0.10 / +0.05 | South 5 +0.18 / North 3 +0.15 |
| Restart 5 a / b | 355 / 355 | +0.05 / -0.00 | +0.09 / +0.06 | North 3 +0.19 / South 5 +0.19 |

*Against the limits fixed above.* Median within -0.04 to +0.06 (limit ±0.10), every slot within
±0.24 (limit ±0.52): not different. The old camera gave a median within ±0.05 and every slot within
±0.39 (run 3i). A warm restart does not change the new camera's readings either.

**Extra check, asked for by Aaron (2026-10-07): is the central low reading there on the new
camera?** Not one of the steps above; no limit set, compared only. *Method (written before it
ran):* the same analysis as `reference/arducam-central-error-2026-10.md` section 4.1, on each
camera's 2026-10-07 validation. Every calibration tag in the 3 validation rounds, its area error
under that camera's own calibration (old: rounds `070505_471367`, `071439_917590`,
`072601_309111` with calibration `20261005T141101923639`; new: `122619_085413`, `123805_311325`,
`125109_812791` with `20261007T122200583188`), grouped by distance from the image centre (4576,
3472 px): median error per band, and the dip (median within 1500 px minus median beyond 2500 px,
as in that record's section 4.3, where the old camera gave about -2.6 points on 2026-10-01).
Saved data only; no photos. Raw data: `/home/pi/scratch/camera-swap-2026-10/centre-check/`.

*Result (run 13:27 UTC):*

| Distance from image centre (px) | Old camera SN000: tags, median error | New camera SN001: tags, median error |
|---|---|---|
| 0 to 1000 | 24, -2.42% | 10, -2.80% |
| 1000 to 1500 | 119, -0.88% | 123, -1.15% |
| 1500 to 2000 | 158, +0.17% | 173, -0.08% |
| 2000 to 2500 | 164, -0.07% | 138, +0.10% |
| 2500 to 3500 | 256, -1.11% | 271, +0.06% |
| 3500 to 4500 | 287, -0.77% | 332, +0.50% |
| 4500 and beyond | 29, -1.44% | 18, -0.55% |
| Dip (within 1500 minus beyond 2500) | -0.27 points | -1.50 points |

The central low reading is present on the new camera: tags within 1000 px of the image centre read
about 2.8% small and the reading returns to about zero beyond 1500 px, the same shape as on the old
camera. So it is not peculiar to the old camera, in line with its record (it belongs to the
Arducam). The old camera's dip on this day is only -0.27 because its outer bands also read low
(-0.77 to -1.44%), the whole-table shift of about -0.85 points noted in section 6; its innermost
band (-2.42%) is close to the new camera's. Cautions: the innermost band holds only 10 and 24
tags; the two cameras were at different lens positions (6.16 and 6.27), and the size of this
error follows the lens position. The North 4 slot median does not stand out on either camera
because only the slot's inner corner lies within 1500 px of the image centre; the per-slot band
from validation includes it.

**Packing foam found on the new camera (2026-10-07, during step 6).** Aaron found packing foam
left on the camera body over the lens, present for every photo since the swap (calibration,
validation, steps 2 to 5 and step 6 photos 0 to 12). He removed it with the door open 13:41 to
13:42 UTC (15:41 to 15:42 local), without touching the lens. Step 6 photos compared with photo 11
(13:40 UTC, the last before the door opened); raw data and script:
`/home/pi/scratch/camera-swap-2026-10/foam-check/` (`analyse.py`, `results.json`).

| Photo (UTC) | Exposure (µs) | Tags | Tag shift, median / largest (px) | Area change, median | Largest slot | North 4 sharpness |
|---|---|---|---|---|---|---|
| 0 (13:29) | 3793 | 355 | 0.97 / 1.64 | +0.19 | North 5 +0.46 | |
| 10 (13:39) | 3793 | 355 | 0.16 / 0.69 | +0.04 | North 5 +0.13 | |
| 13 (13:42, Aaron at the rig) | 3897 | 314 | 0.22 / 3.75 | -0.04 | | |
| 14 (13:43) | 3533 | 355 | 0.89 / 3.07 | -0.53 | North 5 -0.83 | -21.4% |
| 15 (13:44) | 3533 | 355 | 0.94 / 3.72 | -0.52 | North 5 -0.77 | -20.2% |
| 16 (13:45) | 3533 | 355 | 0.86 / 3.36 | -0.47 | North 1 -0.60 | -16.6% |
| 17 (13:46) | 3533 | 355 | 0.78 / 3.55 | -0.43 | North 3 -0.54 | -15.5% |

After the foam was removed, the camera's view moved by under 4 px, the exposure dropped by 7% (more
light reaching the sensor), the readings dropped by about 0.5 points (beyond the step 5 limits of
0.10 for the median and 0.52 for a slot) and the centre lost about a fifth of its sharpness; the
change was getting smaller each minute. Whether the readings return to their earlier level is not
known yet. Until that is known, the step 2 validation is not relied on.

*Later step 6 photos, same comparison (checked 16:30 UTC):*

| Photo (UTC) | Tag shift, median / largest (px) | Area change, median | Largest slot | Least sharp slot |
|---|---|---|---|---|
| 25 (13:54) | 0.94 / 3.19 | -0.62 | North 4 -0.81 | North 4 -25.6% |
| 35 (14:04) | 1.21 / 4.24 | -0.51 | North 4 -0.65 | North 4 -21.5% |
| 50 (14:19) | 1.05 / 3.63 | -0.85 | North 5 -1.17 | South 3 -39.2% |
| 70 (14:39) | 1.07 / 3.42 | -0.93 | North 4 -1.37 | South 3 -41.9% |
| 90 (14:59) | 0.96 / 3.51 | -0.85 | North 5 -1.13 | South 3 -40.0% |
| 105 (15:14) | 0.92 / 3.10 | -0.85 | North 4 -1.14 | South 3 -39.4% |
| 119 (15:28) | 0.91 / 2.86 | -0.69 | North 5 -0.92 | South 3 -31.3% |

The readings did not return within 1 hour 46 minutes. From about 14:19 UTC they settled about 0.7
to 0.9 points below their level before the foam was removed, with single slots up to 1.37 points
below, and the central slots about a third to two fifths less sharp. This is larger than every
change measured with nothing done on either camera (section 8, table). The calibration and the
step 2 validation therefore describe the camera as it was with the foam on, not as it is now. The
overnight run shows whether this changes further. Steps 1 to 5 and the
centre check were all taken with the foam in place; they compare the cameras as they were set up,
foam included. Step 6 is affected from photo 13: its photos 0 to 12 are 13 minutes only, and from
photo 14 on it includes the recovery, so it is reported with that noted.

**Overnight run (method written 2026-10-07 13:50 UTC, before it starts; agreed by Aaron).** Not
one of the steps above; recorded only, no limit. Purpose: does the reading return to its level
before the foam was removed, and does it drift over about 15 hours with nobody at the chamber.
Same script as run 3j (`/home/pi/scratch/camera-swap-2026-10/overnight/overnight.py`), started
automatically when step 6 ends (about 15:29 UTC), 916 photos, one a minute, to about 06:45 UTC on
2026-10-08 (08:45 local). Door closed, lights on (Aaron), lens 6.16 locked. Analysed as step 6:
each tag against itself in a reference photo, median and per-slot change, sharpness per slot;
reported against both step 6 photo 11 (before the foam came off) and the first overnight photo.
Raw data: `/home/pi/scratch/camera-swap-2026-10/overnight/`.
*Start as run:* the automatic start failed (the launcher waited for step 6 by looking for its name
among running processes, and a second waiter of Claude's own carried the same name, so it never
saw step 6 end). Started by hand at 16:26 UTC on Aaron's request, 858 photos to about 06:44 UTC.
No photos were taken from 15:28 to 16:26 UTC (58 minutes).

**Step 6, extra analysis of photos 14 to 119 (method written 2026-10-08 before it ran; agreed by
Aaron; information only, the as-written result stands).** The same analysis and chamber comparison
as step 6, on photos 14 to 119 only (after the foam came off), each tag against itself in photo 14
(`2026-10-07/134311_803312`). Reason: the foam step at photo 13 dominates the as-written series and
could hide a cycle of the old camera's size (0.35 points).

**Step 6 result (2026-10-07, 13:29 to 15:28 UTC, analysed 2026-10-08).** 120 photos, one a minute,
through `POST /capture` (`step6.py`, a copy of run 3j's script), no errors, lens 6.16 locked in
every photo, chamber door closed except 13:41 to 13:42 UTC (foam removal, above). Calibration
`20261007T122200583188`. Chamber record: Aaron's export
`/home/pi/scratch/Aaron-D6-2026.09.08-2026.10.08.csv` (1-minute rows, local time). Raw data and
scripts: `/home/pi/scratch/camera-swap-2026-10/step6/` and the shared `series_analyse.py` and
`chamber_compare.py` in `/home/pi/scratch/camera-swap-2026-10/` (adapted from run 3j's
`analyse.py` and `chamber_compare.py`).

| | Old camera, run 3j | New camera, as written (photos 0 to 119, against photo 0) | New camera, extra (photos 14 to 119, against photo 14) |
|---|---|---|---|
| Median's correlation with itself 15 to 25 photos later, peak | above 0.5, period about 19 | **0.20** (17 photos) | **0.67** (19 to 20 photos) |
| Median swing | about 0.35 points | 1.15 points | 0.57 points |
| Largest slot change | 0.62 | 1.85 (North 5) | 0.74 (North 5) |
| Least sharp slot | no loss | -53% | -31% |
| Chamber air temperature | 19.8 to 20.3 °C, period 19 min, r +0.84 | 19.7 to 20.3 °C, period 19 min, r -0.26 | 19.7 to 20.3 °C, period 19 min, r -0.59 (chamber 5 min ahead) |
| Chamber humidity | 57 to 62%, period 19 min, r -0.76 | 57 to 62%, period 19 min, r +0.33 | 57 to 62%, period 19 min, r -0.73 |

*Against the rule fixed above, as written:* the peak correlation is 0.20, under 0.5, so the cycle
counts as **not present**. This is the official step 6 result. The swing and the largest slot are
dominated by the foam removal and the settling after it, so they do not compare the cameras.

*Extra analysis (information only):* without the foam step, the cycle is there on the new camera:
peak correlation 0.67 at 19 to 20 photos, and the readings follow the chamber's 19-minute
humidity cycle (r -0.73, the same as the old camera's -0.76) and its temperature cycle (r -0.59;
the old camera's was +0.84, opposite in sign). The swing (0.57) still includes some settling after
the foam came off. In the terms of 8.2, a cycle present on both cameras comes from the chamber, not
the camera; this rests on the extra analysis, not on the as-written result. The opposite sign
against temperature is recorded, not explained. The chamber ran the same climate cycle on both
days (19.7 to 20.3 °C, 57 to 62%).

**Overnight run result (2026-10-07 16:26 to 23:14 UTC, analysed 2026-10-08).** 858 photos taken to
06:43 UTC, no errors, lens 6.16 locked in every photo. The chamber lights went off at photo 409
(23:15 UTC; exposure jumped from 3533 to about 66000 µs), so the run is analysed to photo 408:
409 photos, 6.8 hours. Every tag compared with itself in step 6 photo 11 (13:40 UTC, the last
photo before the foam came off). Same scripts as step 6; raw data:
`/home/pi/scratch/camera-swap-2026-10/overnight/` (`analysis_vs_before_foam.json`,
`chamber_compare.json`).

| Hour from (UTC) | Median change, hour median | Lowest / highest photo | Sharpness, median slot |
|---|---|---|---|
| 16:26 | -0.84 | -1.04 / -0.58 | -15.8% |
| 17:26 | -0.78 | -1.01 / -0.55 | -15.0% |
| 18:26 | -0.80 | -1.04 / -0.49 | -15.2% |
| 19:26 | -0.80 | -1.08 / -0.48 | -15.4% |
| 20:26 | -0.78 | -1.04 / -0.54 | -15.2% |
| 21:26 | -0.78 | -1.02 / -0.46 | -15.4% |
| 22:26 | -0.80 | -1.04 / -0.60 | -16.2% |

Largest slot change -1.57 points (North 5); largest swing of one slot 1.06 points. The median's
correlation with itself peaks at 0.83 at 20 photos. Against the chamber record over the same
window: air temperature 19.7 to 20.4 °C, period 20 min, r +0.61 (chamber 2 min behind); humidity
56 to 62%, period 20 min, r -0.86. Light level (CoolWhite) changed from 25.02 to 13 within the
window with no effect on the readings (r +0.04).

What it shows: (1) the readings did not return to their level before the foam came off: they sat
about 0.8 points lower, and the slots about 15% less sharp, for the whole 6.8 hours; so the foam's
removal changed the camera's readings lastingly, and the calibration of 2026-10-07 12:22 UTC and
its validation no longer describe the camera. (2) With nothing done for 6.8 hours, there was no
drift: each hour's median lay within 0.06 points of the others. (3) The 20-minute cycle is present,
swinging about 0.5 to 0.6 points, and follows the chamber's humidity and temperature cycle with the
same signs as the old camera's (humidity negative, temperature positive); the opposite temperature
sign in step 6's extra analysis came during the settling after the foam came off. Present on both
cameras, the cycle comes from the chamber, not the camera.

**Label: validation.**

**Recalibration after the foam came off (2026-10-08).** Before it, Aaron moved the trays slightly,
moved the tray tags to inside each tray's boundary, and refocused: the lens was locked at **6.04**
(the operator's choice) when the calibration ran. Calibration `20261008T081832283098`, 08:18 UTC,
30.0 mm tags, 50 mm corner tags. Validation session `20261008T081846523784`, rounds at 08:20, 08:32
and 08:43 UTC (23.6 minutes first to last, shortest gap 11.8 minutes), 87%, 77% and 74% of tags
moved, 85 to 90 tags per slot, chamber door closed. Raw data: `/home/pi/scratch/camera-swap-2026-10/recal/`
(`validation_sessions.json` as the server reported it, `compare.py`).

| | With foam (step 1 and 2, lens 6.16) | Foam removed (lens 6.04) |
|---|---|---|
| Calibration tags | 355 | 355 |
| Scale field residual | 0.49% | 0.50% |
| Mean scale | 4.865 px/mm | 4.858 px/mm (-0.14%) |
| Validation | validated, no flags | validated, no flags |
| Largest move of a slot median between rounds | 0.60 | 0.76 |
| Bands | ±1.3% to ±2.7% | ±1.3% to ±2.7% |
| Median of the slot medians | -0.05 | -0.14 |

| Slot | Band, foam | Band, no foam | Median, foam | Median, no foam | Change |
|---|---|---|---|---|---|
| North 1 | ±2.7% | ±2.3% | +0.88 | +0.83 | -0.06 |
| North 2 | ±1.7% | ±2.5% | +0.51 | +0.26 | -0.25 |
| North 3 | ±1.7% | ±2.0% | -0.22 | -0.45 | -0.24 |
| North 4 | ±2.1% | ±2.5% | -0.38 | -0.43 | -0.04 |
| North 5 | ±1.8% | ±1.5% | -0.50 | -0.68 | -0.18 |
| North 6 | ±1.9% | ±1.6% | +0.33 | +0.17 | -0.15 |
| South 1 | ±1.9% | ±1.4% | -0.05 | -0.36 | -0.31 |
| South 2 | ±1.3% | ±1.4% | +0.22 | +0.34 | +0.12 |
| South 3 | ±2.0% | ±2.1% | -0.05 | -0.13 | -0.07 |
| South 4 | ±2.5% | ±2.7% | -0.58 | -0.86 | -0.28 |
| South 5 | ±1.7% | ±1.3% | -0.34 | -0.16 | +0.18 |
| South 6 | ±1.9% | ±2.4% | +0.64 | +0.77 | +0.13 |

The lens differs (6.04 against 6.16) and the trays and tray tags were moved, so by the step 2 rule
no slot is called the same or different. For the record, every slot median changed by less than
0.62 points (from -0.31 to +0.18). Compared with the 2026-10-07 calibration as it read after the
foam came off (about 0.8 points low, overnight run), a fresh calibration brings the camera back to
a validation as close to zero as before. This calibration and validation are the current ones for
the new camera and replace those of 2026-10-07.

## 9. M2 physical acceptance tests (2026-10-05)

The four tests PLAN.md lists for M2, run in the chamber on 2026-10-05 (times UTC; the chamber is
UTC+2). The two-baseline test was run earlier (2026-09-25, section 8 table).

| Test | Pass criterion | Result |
|---|---|---|
| 9.1 Two heights | Scale field shapes at two heights agree within the residual | **Pass**: largest difference 0.16%, residuals 0.52% and 1.10% |
| 9.2 Tape measure | App agrees with a tape within 2% | **Pass**: +1.6% to +1.7% (tag to tag), about +1.4% (tape in the photo, after height correction); both read long |
| 9.3 Roll and knock | Roll read correctly; a hard knock gives FAIL | **Pass**: -3.01 deg read against about -3.0 to -3.1 deg measured; knock gave FAIL |
| 9.4 Claimed against actual error | The calibration's claimed uncertainty matches the measured error | **Fail for the claim, which is removed**; no corner pattern |

### 9.1 Two-height test

**Label: development check.** Two calibrations of the rig compared with each other.

**Question.** Does the shape of the scale field (how scale changes across the image) stay the same
at a different height, so one paper calibration covers every tray height?

**Method.** Two calibrations, same camera position, 30.0 mm tags, 355 tags and 4 corner tags each:

| Run | Sheets on | File | Lens | Centre scale | Residual |
|---|---|---|---|---|---|
| A | the table surface | `20261005T140433441775` (14:04), not made current | 6.07 | 4.522 px/mm | 1.10% |
| B | trays at experiment height | `20261005T141101923639` (14:11), current | 6.27 | 4.852 px/mm | 0.52% |

For each run, the scale at each corner of the calibrated area (pixels (1000, 1000), (8150, 1000),
(1000, 5950), (8150, 5950)) is divided by the same run's scale at the image centre (4576, 3472).
This removes the overall change of scale with height and leaves the shape.

| Position | Table | Trays | Difference (points) |
|---|---|---|---|
| Top-left | -1.15% | -1.16% | +0.01 |
| Top-right | -0.82% | -0.66% | -0.15 |
| Bottom-left | +0.83% | +0.67% | +0.16 |
| Bottom-right | +1.18% | +1.19% | -0.01 |

**Result.** The shapes agree within 0.16 points, below both runs' residuals. One paper calibration
covers every tray height: a new tray height needs no new paper calibration for its shape. The
residual on the table (1.10%) is twice that on the trays, possibly because sheets lie less flat on
the table surface; it makes this test less strict, not more.

**Covers.** Table surface to tray top (about 100 mm, derived from the centre scale change, 15.1% in
area, and 0.145% of area per mm, not taped). Lens moved between runs (6.07 and 6.27), as in a real change of height.

### 9.2 Tape-measure check

**Label: reference comparison.** The steel tape does not use the printed tags.

**Question.** The scale rests on the tag size typed in (30.0 mm). If that were wrong, every reading
would be wrong by the same proportion, and validation would not notice, because it checks against
the same number. A tape measure is an independent instrument.

**Instrument.** Steel tape, 1 mm divisions. It reads 180 mm on a sheet's 180 mm scale bar
(callipers 179.93 and 180.03 mm), so it shows no fixed offset and no 1.6% scale error over that
length.

**Method A, tag to tag.** Tape from the western (outer) edge of a tag on the South 1 sheet to the
eastern (outer) edge of a tag on the South 6 sheet, on the tray tops. The app's distance is
computed from the tags' detected corners and the current scale field, integrated along the line.
Tag numbers repeat across sheets, so the tag is identified by position as well as number.

| Tags | Photo | Tape | App | App reads long by |
|---|---|---|---|---|
| 355 (S1) to 329 (S6) | 12:59:40 | 1720 to 1721 mm | 1750.1 mm | 1.7% |
| 380 (S1) to 354 (S6) | 13:07:52 | 1713 mm | 1741.0 mm | 1.6% |

**Method B, tape in the photo** (13:12:53). The tape lay along the north edge of the South trays,
zero at the edge of South 1, and was photographed. The app's distance between the centres of the
red 10 cm boxes printed on the tape (found by colour, about 5 px per mm) was computed with the
scale field:

| Span | Tape | App | App reads long by |
|---|---|---|---|
| 10 to 180 cm | 1700 mm | 1736.7 mm | 2.16% |
| 20 to 170 cm | 1500 mm | 1531.3 mm | 2.09% |
| 30 to 160 cm | 1300 mm | 1325.0 mm | 1.92% |

Near the frame centre, Aaron measured 4.8504 px/mm along the tape in ImageJ; the app's field
gives 4.844 px/mm there (0.1%). Toward both ends of the row the app reads the tape about 3% long
(10 to 50 cm: 2.99%; 140 to 180 cm: 2.92%).

**Height correction.** The tape lay on the tray lips, about 10 mm above the sheets. The height
effect, 0.145% per mm (section 4, derived from the camera height and checked by one test), is for
area; for a length it is half, about 0.072% per mm. 10 mm is
therefore about +0.72% in length, so the full 1700 mm span corrected is about +1.4% (about ±0.15%
for "about 10 mm"; 20 to 170 cm about +1.4%, 30 to 160 cm about +1.2%). Method A needs no
correction: the tags lie on the sheets.

**Result.** Pass against 2% by both methods, which agree within about 0.3 points: over about
1700 mm the app reads distances 1.4% to 1.7% long. The pattern along the tape (centre about -0.6%
after correction, ends about +2.2%) fits the known central error (section 7). **Open point:** in
the same photos the tags at the ends of the row read 29.4 to 30.1 mm, slightly small or correct,
while distances spanning the row read long. The reason is not known.

*Correction, 2026-10-05:* a first version of this section applied the area figure (0.145% per mm)
to lengths, which gave +0.7% and a false 1% disagreement between the two methods. Found in review.

**Covers.** Left to right along the South row only, about 1700 mm, at tray-top height. Not front to
back. Not the North row.

### 9.3 Roll and knock (tripwire)

**Labels:** roll: reference comparison (the table's aluminium rails, fixed to the chamber). Knock:
development check (how the tripwire responds).

**Question.** After calibration, the app compares the 4 corner tags in each photo with the
calibration's (the tripwire). Does it read a camera roll correctly, and does a knock give FAIL?

**Limits** (code, marked provisional): roll DRIFT at 1 deg, FAIL at 10 deg; corner scale DRIFT at
3%, FAIL at 8%; any corner tag missing gives FAIL.

**Independent reference.** The table's aluminium rails, fixed to the chamber. The angle of a rail
edge is fitted with a straight line over x = 1500 to 7600 px (RANSAC, about 1000 edge points),
standard error 0.003 to 0.004 deg per photo. A camera that tips as well as rolls makes lines
above and below the image centre lean in opposite directions, so the top and bottom rails are
both measured and their change interpolated to the image centre.

| Step | App (Check tripwire now) | Photo |
|---|---|---|
| Baseline | OK, roll 0.00 deg | 13:31:08 |
| Knock on the camera mount | FAIL: corner tag 452 missing (pushed to the bottom edge of the frame) | 13:32:54 |
| Camera re-framed by hand | DRIFT: rolled 3.0 deg counterclockwise, near corner tag 455 7% closer (roll -3.01 deg) | 13:35:04 |

| Rail | Before | After | Change |
|---|---|---|---|
| Top (image y about 1100 to 1330) | +0.27 deg | -4.02 deg | -4.28 deg |
| Bottom (image y about 5940 to 6160) | -0.37 deg | -2.05 deg | -1.68 deg |
| Interpolated to the image centre | | | about -3.0 to -3.1 deg |

**Result.** Pass. The app's roll (-3.01 deg) agrees with the rails within 0.06 deg (criterion
0.2 deg, set for this test). The knock gave FAIL, through the lost corner tag; the roll and scale
FAIL limits were not reached by this knock.

**Observation, not acted on.** Each rail edge bends about 0.5 deg between its left and right halves,
in both photos: straight lines near the top and bottom of the frame are slightly curved.

**Covers.** One roll of about 3 deg, not 5 deg. The camera can only be nudged by hand, with no
measure of its own, which is why the rails are the reference.

![Eight crops of the table rails with the fitted edge line](figures/9.3/rail-edge-lines.jpg)

*Figure 9.3-a. The independent reference for roll: 8 crops of the table's aluminium rail edges, with the straight line fitted to each edge drawn in red (RANSAC over x = 1500 to 7600 px, as above). Copied into `docs/figures/` on 2026-10-23 from `~/scratch/roll-rail-lines.jpg` (made 2026-10-05; which photographs the 8 crops come from is not recorded).*

### 9.4 Claimed uncertainty against actual error (honesty plot)

**Label: development check.** The claim is judged against validation tags, not against a second
instrument.

**Question.** The calibration claims an uncertainty at each position: the spread of the 5 nearest
tags about the fitted field. Is that claim honest, that is, does it match the error actually
found on targets it was not fitted to? And is the error worse toward the corners (the evidence
gate for a lens distortion model, section 10)?

**Method.** Instead of 6 positions, all 12 slots, using validation session `20261005T071549445423`
(calibration of 07:11 UTC; 3 counted rounds of moved tags, 85 to 90 tags per slot). Three further
photographs in that session (07:35, 07:49, 08:05) were a lens-drift check with nothing moved and
were not counted. Claimed: the calibration's local uncertainty at the slot centre, a length
percentage. Actual: root mean square of the slot's area errors, halved to give a length
percentage (area error is about twice length error).

| Slot | Claimed | Actual | Slot | Claimed | Actual |
|---|---|---|---|---|---|
| North 1 | 0.36% | 0.52% | South 1 | 0.49% | 0.49% |
| North 2 | 0.56% | 0.55% | South 2 | 0.58% | 0.43% |
| North 3 | 0.52% | 0.66% | South 3 | 0.42% | 0.63% |
| North 4 | 0.50% | 0.84% | South 4 | 0.78% | 0.64% |
| North 5 | 0.31% | 0.38% | South 5 | 0.28% | 0.41% |
| North 6 | 0.32% | 0.61% | South 6 | 0.50% | 0.46% |

**Result.** The claim is lower than the actual error in 7 of 12 slots, about equal in 1, higher in
4; the median slot's actual error is 1.25 times its claim, the worst 1.9 times (North 6). The
claim is overconfident because it is judged against the same tags it was fitted to. **Decision
(Aaron, 2026-10-05):** remove the claimed uncertainty, the confidence heatmap and the honesty-plot
panel from what the operator sees. The validation band is the uncertainty.

**Corners.** The 4 outer corner slots average 0.52% actual error, the 4 central slots 0.69%. The
error is not worse toward the corners; the central excess is the known central error (section 7).
The lens distortion gate stays closed. The trays do not reach the extreme frame corners; plants
only sit on trays.

## 10. Techniques deliberately not used, and what would justify them

| Technique | Adopt when | Evidence so far |
|---|---|---|
| Lens distortion model (intrinsic calibration) | Errors are structured, worse toward the corners, not random | Radial fit R² 0.33 to 0.45 on repeat runs (2026-09-22). 2026-10-05: validation errors are not worse at the corner slots (section 9.4), so the gate stays closed. Rail edges near the frame top and bottom bend about 0.5 deg (section 9.3), noted only |
| Correction for height above the plane | A measured depth source exists | None |
| Orthophoto, second camera | A second viewpoint exists, and in-plane accuracy proves insufficient | Canon used once, as a check only |
| Learned tray identification | Tag identity measurably fails often enough to matter | Not measured |

## 11. Not yet measured, and open inconsistencies

**Not yet measured:** whether driving the lens to both ends of its range before focusing changes
sharpness (run 3b could not test it, section 8.1). The M2 acceptance tests are
done (section 9).

**Open points from the acceptance tests:**

1. Tape check: distances across the South row read 1.4% to 1.7% long by both methods, while the
   tags at its ends read 29.4 to 30.1 mm (section 9.2). Not explained.
2. Tripwire: a knock gave FAIL only through a lost corner tag; the roll (10 deg) and scale (8%)
   FAIL limits are still provisional (section 9.3).
3. Lens control stops responding after a full-res capture (calibration, capture or tripwire
   check) until the app is restarted. Seen twice on 2026-10-05. Lens commands return success while
   the lens does not move. A measurement-relevant risk: the lens position recorded with a capture
   may not be the actual one. Tracked as a bug, not a measurement. Since 2026-10-06 photos do not
   move the lens and the camera is reopened before any lens command. The replacement camera shows
   the same fault (2026-10-07, section 8.2, step 4), so it is not peculiar to one unit.

**Inconsistencies found between project files, to be checked and resolved:**

1. Median-movement limit: 1.5 points in TODO.md, 2.5 in the code.
2. *Resolved 2026-10-08.* Calliper tolerance: "within 0.5 mm" (TODO.md, 2026-09-27) described a
   frame covered with tags, not a calliper tolerance; ±0.1 mm stands. Calliper date: the readings
   were made on or before 2026-09-21; 2026-09-29 is when they were given again (section 3).
3. Camera height: about 1482 mm, measured by Aaron with a tape measure on 2026-10-01 without
   touching the camera (section 4); the "not yet measured" note was written earlier the same
   morning. *Still open:* it is a best estimate, not a precise value, with no stated uncertainty,
   and it has not been re-measured since the camera swap.
4. Tray height: about 100 mm in some notes, a survey of 50 to 56 mm in another (the reference
   point of the survey is not stated). The 2026-10-05 two-height test implies about 100 mm from
   table surface to tray top (derived from scale, not taped), matching the 100 mm notes.
   *Resolved 2026-10-09:* the 4x5 tray's growing medium is 100 mm above the table (callipers) and
   its lip 5 mm higher (105 mm by tape, section 3). The 100 mm notes and the two-height test refer
   to the growing medium. For the other trays the top edge is the growing medium (Aaron, same day).
5. *Resolved 2026-10-08.* Central error size: "up to about 4%" (CLAUDE.md) is the ring 1000 to
   1500 px (-3.63 points at 6.10, the lowest lens position tested); -5.27 is the ring 0 to 1000 px,
   which holds only 5 tags (section 7).
6. Image width: 9152 px (configuration) and 9248 px (hardware probe, sensor size).

## 12. Terms

- **Area error:** (area read − true area) / true area, in percent.
- **Point:** a difference between two percentages (1.00% to 1.03% is 0.03 points).
- **Median:** the middle value when sorted; not pulled by a few odd values.
- **Standard deviation (SD):** how far values typically sit from the middle. About 2 in 3 values
  lie within one SD, about 19 in 20 within two.
- **95th percentile, band:** the distance from the true value that 95% of tags fall within.
- **Lens position:** the focus setting reported by the camera (dioptres).
- **Root mean square (RMS):** the square root of the average squared error; a typical size of the
  error, sign ignored. About 2 in 3 values lie within it.
- **Roll:** rotation of the camera about its viewing direction, seen as the whole image turning.
- **Tripwire:** the check of the 4 corner tags against the calibration, giving OK, DRIFT or FAIL.
- **Labels.** Each result carries one, saying what kind of evidence it is (decided 2026-10-16,
  issues #157 and #176):
  - **Validation:** the routine printed-target check per slot (section 6).
  - **Reference comparison:** a check against an independent measurement of the same real thing,
    one that does not pass through the printed tags' size, such as the steel tape or the table
    rails. A wrongly printed sheet would show up in it. Where the reference depends on printed
    tags in part, the label line says so (15.5b).
  - **Development check:** any other check made while building the rig. It shows that the rig
    agrees with itself or with a model, not that its areas are right.

  Calliper and tape readings of the sheets, trays, camera height and benchmark are the reference
  measurements the rig is checked against; they carry no label. Neither do camera details (serial
  number, image size), decisions, method text and the summary tables (the table at the top of section 9, sections 13 and 14.7), which repeat
  results labelled where they are given.

## 13. Which results cover the current camera (SN001)

The camera was replaced on 2026-10-07 (section 8.2). Most tests were run on the old camera SN000.
This table says, for each result, whether it has been repeated on SN001.

| Result | Section | SN000 | SN001 |
|---|---|---|---|
| Tag and sheet sizes | 3 | | Property of the printed sheets, not of the camera; applies |
| Camera height, about 1482 mm | 4 | Tape-measure best estimate, not precise | Not re-measured |
| Height effect, 0.145% per mm | 4 | One test, 3 slots | Not repeated. Depends on camera height, not on the camera unit |
| Calibration residual | 5 | 8 calibrations, 0.516% to 0.700% | 3 calibrations, 0.491% to 0.503% |
| Validation bands | 6 | 3 sessions | 8 sessions; repeat on another day passes (14.1); current bands from 2026-10-14, lens 6.05 (14.6) |
| Validation checks and their limits | 6 | Limits set from SN000 sessions | Both SN001 validations passed with no flags; limits not re-derived |
| Central error against lens position | 7 | Sweep, 5 positions, one photo each | Checked once at lens 6.16 with foam on; not against lens position |
| Photo-to-photo noise | 8, 8.2 step 3 | 3 photos at 3 light levels | 10 photos, fixed exposure, foam on |
| Lens moved and driven back | 8 | One run | Not repeated |
| Control (nothing done, 45 to 60 min) | 8 | Two series | Covered by the 6.8 hour overnight run |
| App restart | 8, 8.2 step 5 | 2 attempts, then 5 restarts | 5 restarts, foam on |
| Power cut, cold start | 8 | One run | One run, 14.3: recovered by +15 min |
| One photo a minute, the chamber cycle | 8.1 run 3j, 8.2 | 2 hours | 2 hours (step 6) and 6.8 hours (overnight) |
| Lens ignores commands after a full-resolution photo | 11 | Seen twice | Seen (step 4) |
| Two-height test | 9.1 | Pass | Pass, 14.4 |
| Tape-measure check | 9.2 | Pass | Pass, 14.2 |
| Roll and knock | 9.3 | Pass | Pass (signed off): roll within 0.03 deg; knocks read DRIFT; covered corner tag gave FAIL, 14.5 |
| Claimed uncertainty against actual error | 9.4 | Fail; the claim was removed | Not repeated (the claim is no longer shown) |
| ImageJ area check | 5.1 | One photo, 2026-09-29 | Not repeated |

Removing packing foam from SN001 changed its readings by about 0.8 points (section 8.2), so the
SN001 results taken with the foam on (noise, restarts, the step 2 validation) describe the camera
before that change. The current calibration and bands were made after it.

## 14. M2 acceptance tests on the current camera SN001 (method written 2026-10-09, before any test runs)

**Status:** method agreed with Aaron, 2026-10-09. No test in this section has run yet.

**Why.** The section 9 tests ran on the old camera SN000. Section 13 lists them as not repeated on
SN001, so M2 cannot close on them. PLAN.md's M2 *You verify* also asks for a repeat validation on
another day (added 2026-10-09). This section repeats each section 9 method unchanged, so each
result compares directly with the old camera's.

**Order.** Each test is run before the tests that disturb what it measures:

| Step | Test | Disturbs |
|---|---|---|
| 1 | 14.1 Repeat validation | Nothing |
| 2 | 14.2 Tape measure | Nothing |
| 3 | 14.3 Two calibrations with a cold start between | The whole rig (switched off and on) |
| 4 | 14.4 Two heights | The lens, the sheets |
| 5 | 14.5 Roll and knock | The camera |
| 6 | 14.6 Closing calibration and validation | Leaves the rig with current bands |

**Common conditions.** Camera SN001. Lens wherever Aaron focuses it; the value is recorded, never
chosen by the rig. Same printed sheets (30.0 mm tags), trays and table; chamber door closed for
every photograph; lights on. No step starts within 60 minutes of the Pi being switched on (cold
start, section 8). Camera faults are listed from `camera_events` in `rig.db` for the whole test
period. Raw data and scripts: `/home/pi/scratch/m2-acceptance-2026-10/`.

### 14.1 Repeat validation

**Labels:** validation for each validation session (2026-10-12, 2026-10-13 twice, 2026-10-14);
development check for the repeat test: its pass rule, the SN000 basis table and the comparison
between days.

**Question.** A slot's band is measured in one validation session. Does it still describe the
same calibration on another day?

**Method.** Two complete validation sessions (section 6 rules: 3 counted rounds, at least 20
minutes first to last, at least 10 minutes apart) of the same calibration, on different days.
Between them: no recalibration, no lens move, no cold start, no camera fault. The trays stay in
their slots; the small nudges from moving the sheets are part of every validation and so part of
this test. The first session's bands are the reference; the second session's tag errors are
checked against them.

**Which first session (decision, Aaron 2026-10-09).** A fresh validation on a day with no camera
fault, repeated on a later day. Not the newest complete session, `20261009T073553378279`
(calibration `20261009T073108292325`, lens 6.04, rounds at 07:37, 07:48 and 07:58 UTC, 21.2
minutes, 78% to 83% of tags moved, 85 to 90 tags per slot): that calibration and validation were
run to check interface changes, with nothing physical changed (Aaron), and two camera faults
followed the same day (`capture_full_res` did not finish within 30 s, 08:29 and 09:25 UTC, each
followed by an automatic restart, lens 6.04).

**Pass rule (decision, Aaron 2026-10-09).** At least 90% of all the second session's tags fall
inside their slot's first-session band, and no slot below 75%. Reported in full whatever the
outcome: each slot's fraction inside, and each slot's change in band and median. If it fails, the
bands drift between days by more than they show, and how to include that drift becomes its own
task. Weak point: the basis below is from the old camera, and the conditions between some of its
sessions were not recorded. Why 90% and not 95%: each band is itself estimated from about 90 tags,
so a new session is expected to fall somewhat short of 95% even when the band is right. Basis, measured on the old camera SN000 (pairs of
consecutive complete sessions of the same calibration, read from the stored session files; the
conditions between sessions are not all recorded):

| First session | Second session | Whole table inside | Lowest slot |
|---|---|---|---|
| 2026-09-30 10:02 | 10:11 | 94.1% | 89% |
| 2026-09-30 10:11 | 11:35 | 94.1% | 78% |
| 2026-09-30 11:35 | 14:21 | 84.4% | 56% |
| 2026-09-30 14:21 | 2026-10-01 08:11 | 95.2% | 89% |
| 2026-10-01 08:11 | 08:14 | 86.6% | 59% |
| 2026-10-01 08:14 | 08:20 | 94.0% | 83% |
| 2026-10-01 08:20 | 08:54 | 95.5% | 87% |
| 2026-10-05 14:13 | 2026-10-07 07:04 (cold start, fault and lens tests between) | 89.4% | 76% |

The 2026-09-30 and 10-01 sessions predate the 20-minute rule. Under this rule 5 of the 8
pass. A rule per slot (at least 90% in at least 11 of 12 slots) would fail 6 of the 8, including
two sessions 3 and 6 minutes apart, so it is not proposed.

**First session, done 2026-10-12.** Pi on since 2026-10-07 (no cold start); app restarted at
06:54 UTC, before the session (a warm restart, section 8); no camera events on 2026-10-12. Lens
locked at 5.97 at 07:05 UTC, a focus point Aaron chose deliberately slightly different from the
previous one (6.04); the images stayed sharp. Calibration `20261012T070607812512` (07:06 UTC, made
current, 30.0 mm tags, all 4 corner tags, residual 0.66%: higher than SN001's previous four,
0.49% to 0.54%, inside SN000's 0.52% to 0.70%). Validation session `20261012T070703613469`: rounds
at 07:08, 07:18 and 07:29 UTC, 21.0 minutes first to last, shortest gap 10.1 minutes, door closed;
93.5%, 96.9% and 79.2% of tags moved; 85 to 90 tags per slot.

| Slot | Band | Median error | Slot | Band | Median error |
|---|---|---|---|---|---|
| North 1 | ±2.9% | +0.67 | South 1 | ±1.4% | -0.07 |
| North 2 | ±1.5% | -0.03 | South 2 | ±3.0% | +0.52 |
| North 3 | ±2.7% | -0.58 | South 3 | ±2.8% | -0.42 |
| North 4 | ±2.4% | -0.40 | South 4 | ±3.4% | -0.95 |
| North 5 | ±1.4% | -0.31 | South 5 | ±1.3% | +0.15 |
| North 6 | ±1.8% | +0.12 | South 6 | ±2.6% | +1.14 |

Median of the slot medians -0.05 points. These are the reference bands for the second session.

**Between the sessions.** Camera events: the camera failed to open twice, 2026-10-12 08:27 and
08:28 UTC ("Camera __init__ sequence did not complete"), and opened at 08:29. Whether an app
restart caused the failed opens is not recorded. Warm app restarts known (app only, page-only
code): 2026-10-12 13:40, 14:07, 14:27 and 19:09 UTC, and 2026-10-13 07:42 UTC (the last four
reported on #116 by the tasks that borrowed the hardware label, each with focus locked at 5.97
after it). No lens move, no recalibration, no cold start
(Pi on since 2026-10-07). Trays and sheets were nudged and the tape measure removed (allowed).

**Second session, 2026-10-13: recorded two ways (decision, Aaron 2026-10-13).** Because of the
failed camera opens, the "no camera fault" condition was not met. The session is therefore (1) the
repeat of the 2026-10-12 session, with that deviation stated, and (2) the first session of a
clean pair, repeated on 2026-10-14 before any test that disturbs the rig.

Session `20261013T074951947771`, same calibration `20261012T070607812512`, lens 5.97 locked; rounds
at 07:54, 08:04 and 08:15 UTC, 21.2 minutes first to last, shortest gap 10.1 minutes, door closed;
92.7%, 85.6% and 51.5% of tags moved; 85 to 90 tags per slot.

| Slot | 10-12 band | Inside it on 10-13 | 10-13 band | 10-12 median | 10-13 median |
|---|---|---|---|---|---|
| North 1 | ±2.9% | 98% (88 of 90) | ±2.4% | +0.67 | +0.64 |
| North 2 | ±1.5% | 96% (86 of 90) | ±1.4% | -0.03 | +0.11 |
| North 3 | ±2.7% | 95% (81 of 85) | ±2.5% | -0.58 | -0.62 |
| North 4 | ±2.4% | 92% (78 of 85) | ±2.9% | -0.40 | -0.62 |
| North 5 | ±1.4% | 88% (79 of 90) | ±3.1% | -0.31 | +0.25 |
| North 6 | ±1.8% | 88% (79 of 90) | ±2.1% | +0.12 | +0.36 |
| South 1 | ±1.4% | 99% (89 of 90) | ±1.2% | -0.07 | +0.19 |
| South 2 | ±3.0% | 98% (88 of 90) | ±1.9% | +0.52 | +0.58 |
| South 3 | ±2.8% | 97% (87 of 90) | ±2.4% | -0.42 | -0.22 |
| South 4 | ±3.4% | 96% (82 of 85) | ±3.0% | -0.95 | -0.86 |
| South 5 | ±1.3% | 97% (87 of 90) | ±1.1% | +0.15 | +0.22 |
| South 6 | ±2.6% | 82% (74 of 90) | ±5.7% | +1.14 | +1.29 |

Median of the slot medians +0.21 points (2026-10-12: -0.05).

**Result as the repeat: pass, with the deviation above.** 93.7% of the whole table (998 of 1065
tags) fell inside the first session's bands (rule: at least 90%); lowest slot South 6, 82% (rule:
no slot below 75%). Bands changed by -1.1 to +3.1 points.

**South 6 and North 5, observed.** South 6's wider band comes from round 1 alone (photo
`rig/2026-10-13/075436_099643`): 6 of its 30 tags read +5.6% to +9.4%, all in the sheet's
south-east corner, growing down the last column (tags 329 to 354: 0.0, +0.3, +2.1, +5.6, +7.9,
+9.4%). That corner looks less sharp than the rest of the sheet, which fits a sheet not lying flat
there; a scrap of tape sits on the tray edge beside it. Rounds 2 and 3 in that slot stayed within
2.8%. North 5's wider band comes from round 2 (5 tags at +3.3% to +4.3%). Neither was flagged by
the validation checks (section 6). Script: `/home/pi/scratch/m2-acceptance-2026-10/slot_tags.py`.

**Change of reference for the clean pair (decision, Aaron 2026-10-13, written at 08:19 UTC,
before the session it names exists).** In round 1 of `20261013T074951947771` the South 6 sheet
was not lying flat (confirmed by Aaron), which widened that slot's band to ±5.7%, so it is not a
fair reference. A third session of the same calibration is run on 2026-10-13 after it, with every
sheet pressed flat and the tape scrap removed from the South 6 tray edge. That third session is
the first session of the clean pair; its repeat on 2026-10-14 is judged against its bands with the
same rule. It is also compared with `20261013T074951947771` as a same-day pair, for information.
The morning session stays the repeat of 2026-10-12, with its deviation.

**Third session, 2026-10-13: the first session of the clean pair.** Session
`20261013T081945572660`, same calibration, lens 5.97 locked; every sheet pressed flat and its
corners checked, tape scrap removed; rounds at 08:22, 08:32 and 08:50 UTC, 28.1 minutes first to
last, shortest gap 10.6 minutes, door closed; 100%, 90.4% and 69.0% of tags moved; 85 to 90 tags
per slot. No camera events since the morning session.

| Slot | Band | Median error | Slot | Band | Median error |
|---|---|---|---|---|---|
| North 1 | ±2.8% | +0.73 | South 1 | ±1.5% | +0.01 |
| North 2 | ±1.5% | -0.03 | South 2 | ±2.0% | +0.58 |
| North 3 | ±2.6% | -0.47 | South 3 | ±2.6% | -0.24 |
| North 4 | ±2.6% | -0.34 | South 4 | ±3.3% | -1.21 |
| North 5 | ±1.2% | +0.00 | South 5 | ±1.1% | +0.27 |
| North 6 | ±2.1% | +0.42 | South 6 | ±2.7% | +1.36 |

Median of the slot medians 0.00 points. These are the reference bands for the 2026-10-14 repeat.

Checked round by round before the session was closed (Aaron asked whether any round should be
redone): none. South 4 in round 1 read lower than in rounds 2 and 3 (median -1.81 against -0.90
and -0.89, 7 tags beyond 3%), but its tags read smoothly lower toward the image centre (from about
0% at the sheet's far corner to -4.8% at the corner nearest the centre), the known central error
(section 7) with the sheet sitting nearer the centre than usual, not a sheet off the tray.

**Same-day pair, for information** (this session against the morning session's bands, the same
rule): 93.6% of the whole table (997 of 1065) inside; lowest slot South 1, 86%. It would pass. The
morning bands of North 5 (±3.1%) and South 6 (±5.7%) were widened by single rounds, so those two
slots hold 100% here and say little.

**Clean repeat, 2026-10-14: pass.** Between the reference session (ended 2026-10-13 08:52 UTC)
and this one: no camera events; no lens move, recalibration or cold start (Pi on since
2026-10-07); warm app restarts, all reported on #116 with focus locked at 5.97 after each:
2026-10-13 11:49, 11:51 and later during the #139 loan (shutdown change only), 12:04 (main pulled
to `1df69c7`), 13:05, 13:52 and 14:12 UTC (#134 loans, page and plot code only). A second server
from another task ran on port 8134 with the synthetic camera and its own data folders; it did not
hold the camera.

Session `20261014T070107213176`, same calibration `20261012T070607812512`, lens 5.97 locked; sheets
pressed flat; rounds at 07:05, 07:16 and 07:27 UTC, 22.6 minutes first to last, shortest gap 11.0
minutes, door closed; 97.7%, 77.7% and 74.4% of tags moved; 85 to 90 tags per slot.

| Slot | Reference band (10-13) | Inside it on 10-14 | 10-14 band | 10-13 median | 10-14 median |
|---|---|---|---|---|---|
| North 1 | ±2.8% | 99% (84 of 85) | ±2.3% | +0.73 | +0.46 |
| North 2 | ±1.5% | 97% (87 of 90) | ±1.3% | -0.03 | -0.19 |
| North 3 | ±2.6% | 97% (87 of 90) | ±2.1% | -0.47 | -0.66 |
| North 4 | ±2.6% | 98% (88 of 90) | ±2.1% | -0.34 | -0.42 |
| North 5 | ±1.2% | 81% (73 of 90) | ±1.4% | +0.00 | -0.38 |
| North 6 | ±2.1% | 100% (90 of 90) | ±1.6% | +0.42 | +0.30 |
| South 1 | ±1.5% | 93% (79 of 85) | ±1.8% | +0.01 | -0.22 |
| South 2 | ±2.0% | 95% (81 of 85) | ±1.9% | +0.58 | +0.45 |
| South 3 | ±2.6% | 96% (86 of 90) | ±2.2% | -0.24 | -0.12 |
| South 4 | ±3.3% | 97% (87 of 90) | ±3.1% | -1.21 | -0.81 |
| South 5 | ±1.1% | 82% (74 of 90) | ±1.2% | +0.27 | -0.01 |
| South 6 | ±2.7% | 96% (86 of 90) | ±2.6% | +1.36 | +1.32 |

**Result: pass.** 94.1% of the whole table (1002 of 1065 tags) fell inside the reference bands
(rule: at least 90%); lowest slot North 5, 81% (rule: no slot below 75%). Median of the slot
medians -0.16 points (reference 0.00). Bands changed by -0.5 to +0.3 points. A slot's band
measured on one day still described the same calibration on the next day.

The two narrowest slots, North 5 (±1.2%) and South 5 (±1.1%), had the lowest fractions inside
(81%, 82%): a narrow band leaves little room for a day-to-day shift of a few tenths of a point
(North 5's median moved -0.38). Each slot's band comes from about 90 tags, so the narrowest ones
are the least certain; this is the kind of result the per-slot floor (75%) was set to allow.

**South 6, observed again.** In round 3 (photo `rig/2026-10-14/072749_451484`) three tags at the
sheet corner in the south-east of the slot read +3.4%, +4.1% and +6.8%; the rest of the sheet read
-0.0% to +2.6%. It was a different sheet from 2026-10-13's, at the same spot, so the tray may be
lifting sheets there (not checked). It did not change the result: South 6 kept 96% inside.

### 14.2 Tape measure

**Label: reference comparison.** The steel tape, as in 9.2.

Section 9.2 method A unchanged: steel tape from the outer edge of a tag on the South 1 sheet to the
outer edge of a tag on the South 6 sheet, two tag pairs, against the app's distance along the same
line. **Pass:** the app agrees with the tape within 2% (PLAN.md). Optional, to close a gap in 9.2:
the same along the North row, and one span front to back.

**As run (Aaron, 2026-10-12, written before the run).** The sheets are placed for convenience and
the western-most and eastern-most sheets are taped down at their edges (no tag covered) so laying
the measuring tape does not move them. The steel tape runs from the outer edge of the
eastern-most tag to the outer edge of the western-most tag in one row, read looking straight down
at each edge, and is left in place, as close to the tag edges as it lies, for one photograph. The
tape sits a few mm above the sheets (the tray construction); Aaron measures that height, ±2 mm.
The same photograph also gives section 9.2 method B (the tape's own marks read in the photo, with
the height correction of 0.072% of length per mm, so ±2 mm is about ±0.15%).

**Result, 2026-10-12: pass by both methods.** Calibration `20261012T070607812512`, lens 5.97
locked. The sheets were placed for convenience, so they do not sit in their validation slots; the
end sheets were taped down. Photos (full resolution, saved in the test experiment's folder
`experiments/2026-10-09_68cdf210/stills/2026-10-12/`): `074846_006450` with the tape in place,
`075738_490795` with the tape lifted. Scripts: `/home/pi/scratch/m2-acceptance-2026-10/tape_a.py`
and `tape_b.py`.

*Method A* (photo 07:57:38 UTC, tape lifted; with the tape in place the tape hid the west end tag
and its row). Tag 325, top row of the western-most sheet, to tag 359, same row of the
eastern-most sheet (centres 20 px apart in height over 8400 px), outer edge to outer edge:

| Tape | App | App reads long by | Old camera (9.2) |
|---|---|---|---|
| 1736 mm | 1759.0 mm | **1.3%** | 1.6% and 1.7% |

*Method B* (photo 07:48:46 UTC). The tape's red boxes at 10 to 170 cm were found by colour (the
180 cm box is next to the tape case and was not found). The tape is curved across its width; its
marks lie about 3 to 5 mm (centre line) to 10 to 12 mm (edges) above the tray top, so 3 to 12 mm
is used (Aaron; the centre could not be measured directly). The height correction is therefore
0.22% to 0.86% of length; the middle, 0.54%, is applied, with ±0.32%.

| Span | Tape | App as read | Corrected |
|---|---|---|---|
| 10 to 170 cm | 1600 mm | +1.82% | **+1.3%** (+1.0% to +1.6%) |
| 20 to 160 cm | 1400 mm | +1.70% | +1.2% |
| 30 to 150 cm | 1200 mm | +1.54% | +1.0% |

Each 10 cm step, as read, west to east: +3.0, +3.2, +2.6, +2.7, +2.4, +1.7, +1.2, +0.3, -0.3,
+0.1, +0.6, +2.4, +2.6, +1.9, +2.2, +2.3% (subtract about 0.54 for height). Near the centre the
app reads about 0.5% short to correct, toward both ends about 2% long: the known central error
(section 7), as on the old camera.

The two methods agree within 0.1 points: over about 1600 to 1740 mm the app reads distances about
1.3% long on SN001 (old camera SN000: 1.4% to 1.7%). The open point of 9.2 remains: measured by
the app, the end tags themselves read 29.87 mm (west) and 30.85 mm (east), while the distance
across the row reads long.

**Covers.** The South row only, west to east, at tray-top height. The North row and a span front
to back cannot be reached without moving the table (Aaron, 2026-10-12), so they are not covered,
as on the old camera.

![The tape measure lying across the sheets](figures/14.2/tape-strip-074846.jpg)

*Figure 14.2-a. A strip of photo `074846_006450` (2026-10-12, 07:48:46 UTC), the tape measure lying across the sheets of the South row, as used by method B above. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/m2-acceptance-2026-10/tape_strip_0748.jpg`.*

### 14.3 Two calibrations with a cold start between

**Label: development check**, both parts: readings after a cold start against the same tags before
it, and two calibrations compared with each other.

**Question.** Two independent calibrations of the same unmoved table: how far apart are their
scale fields, compared with the validation bands? And, in the same hour, how do readings change
after a cold start on SN001?

**Method (decision, Aaron 2026-10-09: cold start, as PLAN.md asks, run while Aaron is at the
chamber, weekdays 8:30 to 16:30 local).** The sheets lie on the trays and are not touched from
calibration A to calibration B; the chamber stays closed.

1. Calibration A, with "Set as current" off.
2. Reference photograph (section 8.1, step 2).
3. Pi shut down and left off about 30 minutes to cool (as run 3, section 8.1), then switched on.
4. Settling-hour photographs at +0, +15, +30 and +60 minutes after the app opens the camera
   (section 8.1, steps 4 and 5), compared with the reference. This repeats the power-cut test on
   SN001 and measures the 60-minute cold-start window, which is a placeholder until then
   (section 8, *Cold-start window*).
5. Calibration B, at least 60 minutes after power-on, with "Set as current" off.

*Photo method as run (written 2026-10-14 before the run).* The reference and settling-hour photos
are full-resolution photos taken through the app (`POST /capture`, the same `take_photo` path as a
validation round) instead of validation rounds, because no validation session is open across a
power cut. The settling photos are taken by
`/home/pi/scratch/m2-acceptance-2026-10/settling_photos.sh`, started by Aaron once the server is up
after power-on (nothing starts the server automatically); it takes the +0 photo as soon as the
server answers and the others 15, 30 and 60 minutes after it, and logs the times, focus status
and Pi uptime to `settling_log.txt`. The comparison is section 8.1 step 5 (each calibration tag
matched to itself in the reference photo, same ID within 20 px), with the sheets untouched from
the reference photo to the +60 photo.

**Pass (calibrations):** at each of the 12 slot centres, the difference between the two fields'
scales, doubled to give area (area error is about twice length error), is smaller than that slot's
band from 14.1. **Settling hour:** no pass or fail; the result is compared with the old camera's
run 3 (section 8 table), and says when the readings return to within the control range.

**Run, 2026-10-14 (part A, before the power cut).** Calibration A `20261014T073752589144`
(07:38 UTC, "Set as current" off, lens 5.97 locked, 30.0 mm tags, residual 0.55%); the current
calibration stayed `20261012T070607812512`. Reference photo 07:39:09 UTC,
`experiments/2026-10-12_631bb6b5/stills/2026-10-14/073909_652339` (saved in a test experiment's
folder), no flags; Pi up 591512 s. Sheets pressed flat and not touched from calibration A on.

**Run, parts B and C.** Pi shut down by Aaron after the reference photo and unplugged, off about
30 minutes (Aaron); table untouched. The app's own record gives 2132 s (35.5 min) from its last run
before the shutdown to its next start. Power on: Pi booted 08:17:19 UTC (boot
`de439e0f-5bb8-4db1-8348-efad2a5a7513`). Nothing started automatically; at 08:18:50 UTC the server
(the usual command) and `settling_photos.sh` were started from this session. The +0 photo was
taken at 08:18:59 UTC, Pi up 99 s, app up 5 s, lens check passed (reported 5.97, locked 5.97),
photo flagged "inside the 60 min cold-start window". No camera events. Photos are saved in the
test experiment's folder `experiments/2026-10-12_631bb6b5/stills/2026-10-14/`. Comparison script:
`/home/pi/scratch/m2-acceptance-2026-10/settling_compare.py` (area errors with calibration A's
scale field; slot boxes from session `20261014T070107213176`; calibration sheet tags only).

| Photo | Time (UTC) | Tags found, matched (of 359 in the reference) | Median change | Spread (SD) | Ring 1000 to 1500 px | Largest slot median |
|---|---|---|---|---|---|---|
| +0 | 08:18:59 | 331, 331 | -2.73 | 1.03 | -1.80 | -3.69 (North 1, North 5) |
| +15 | 08:34:03 | 359, 359 | +0.08 | 0.22 | +0.10 | +0.31 (South 1) |
| +30 | 08:49:06 | 359, 359 | +0.10 | 0.25 | +0.00 | +0.28 (South 1) |
| +60 | 09:19:05 | 359, 359 | +0.07 | 0.25 | -0.01 | +0.27 (South 1) |

Focus read locked at 5.97 at every photo; no camera events in the hour.

**Settling hour result.** Right after the cold start the readings were 2.73 points low on average
(every slot low, -1.02 to -3.69), and 28 of 359 tags were not found. By +15 minutes they were back:
median +0.08, every slot within 0.31 of the reference, all tags found; +30 and +60 stayed there
(medians +0.10 and +0.07, slots within 0.28). From +15 on the changes are inside the range of
undisturbed photos (old camera control B: median within ±0.10, slots up to 0.52; new camera, 5 app
restarts: largest slot 0.29, section 8). Against the old camera's run 3 (+0 -1.73, +15 -0.41,
+30 -0.38, +60 -0.14), SN001 starts lower and recovers sooner. One run.

For the 60-minute cold-start window (section 8, *Cold-start window*, a placeholder from one old
camera run): on SN001 the readings had recovered somewhere between +0 (100 s after power-on) and
+15 minutes; this run does not say exactly when within that time. The 60-minute window covers it
with room to spare. Whether to shorten it is a decision, not made here.


**Calibration B and the comparison.** Calibration B `20261014T092907984792` (09:29 UTC, 70 minutes
after power-on, "Set as current" off, lens 5.97 locked, 30.0 mm tags, residual 0.58%; A 0.55%);
the current calibration stayed `20261012T070607812512`. Sheets untouched since calibration A.
Script: `/home/pi/scratch/m2-acceptance-2026-10/two_cal.py`. Difference in area (B against A,
twice the scale difference) at each slot centre, against the clean pair's reference bands
(session `20261013T081945572660`):

| Slot | B against A | Band | Slot | B against A | Band |
|---|---|---|---|---|---|
| North 1 | +0.19 | ±2.8% | South 1 | +0.06 | ±1.5% |
| North 2 | +0.17 | ±1.5% | South 2 | +0.04 | ±2.0% |
| North 3 | +0.13 | ±2.6% | South 3 | -0.00 | ±2.6% |
| North 4 | +0.11 | ±2.6% | South 4 | -0.02 | ±3.3% |
| North 5 | +0.09 | ±1.2% | South 5 | -0.05 | ±1.1% |
| North 6 | +0.06 | ±2.1% | South 6 | -0.08 | ±2.7% |

**Result: pass.** Every slot's difference is smaller than its band; the largest is about 0.11 of
its band (North 2, 0.17 against ±1.5%). Two calibrations of the same table with a cold start
between them agree far inside the validation bands, so the bands are not too narrow on this
account. Old camera, 2026-09-25, without a cold start: 0.02% to 0.16% (section 8 table).

### 14.4 Two heights

**Label: development check**, as 9.1.

Section 9.1 unchanged: one calibration with the sheets on the table surface, one on the trays at
experiment height, lens refocused by Aaron for each. **Pass:** the scale-field shape (each corner's
scale divided by the centre scale) differs between the two by less than both runs' residuals.

**Result, 2026-10-14: pass.** Two calibrations, same camera position, 30.0 mm tags, 359
calibration tags and 4 corner tags each; lens focused and locked by Aaron for each height:

| Run | Sheets on | Calibration | Lens | Centre scale | Residual |
|---|---|---|---|---|---|
| A | the table surface (trays moved as needed) | `20261014T094151646606` (09:41 UTC), not made current | 5.99 | 4.535 px/mm | 0.66% |
| B | trays at experiment height, pressed flat | `20261014T095016381511` (09:50 UTC), made current | 6.05 | 4.859 px/mm | 0.50% |

Each run's scale at the corners of the calibrated area divided by its own scale at the image centre
(points and method as section 9.1; script `/home/pi/scratch/m2-acceptance-2026-10/two_heights.py`):

| Position | Table | Trays | Difference (points) |
|---|---|---|---|
| Top-left | +0.70% | +0.30% | +0.39 |
| Top-right | -0.26% | -0.30% | +0.03 |
| Bottom-left | +0.27% | +0.30% | -0.04 |
| Bottom-right | -0.69% | -0.30% | -0.39 |

The largest difference (0.39 points, top-left and bottom-right) is below both residuals (0.50%
and 0.66%): one paper calibration's shape covers the tray height. Less margin than the old camera
(largest 0.16). The centre scale changed by 7.14% in length, 14.78% in area (old camera 15.1%),
about 100 mm of height at 0.145% per mm (derived, not taped). The lens moved between runs (5.99,
6.05), as in a real change of height. Run B is the tripwire baseline for 14.5.

### 14.5 Roll and knock

**Labels:** roll: reference comparison (the table rails, as in 9.3). Knocks and the covered corner
tag: development check.

Section 9.3 unchanged: tripwire baseline, a knock on the camera mount, then the camera rolled by
hand, measured against the table rails. To reach the camera Aaron climbs on the table, so contact with
the table is expected (Aaron, 2026-10-14, written before the run). Disturbed sheets and trays do
not matter for this test; a shifted table or corner tag would show as a disagreement between the
app's roll and the rails', and is then written up as a disturbed run.

**Run, 2026-10-14.** Baseline: calibration `20261014T095016381511` (14.4 run B, current, lens
6.05). The app returns the verdict to the browser and saves only the photo, so each verdict is
recomputed from the saved photo with the app's own `check_tripwire`
(`/home/pi/scratch/m2-acceptance-2026-10/tripwire_replay.py`).

| Step | Photo (UTC) | Verdict | Roll | Corner scale changes |
|---|---|---|---|---|
| Baseline | `rig/2026-10-14/095152_652234`, 09:51:52 | OK, "no significant drift detected" | 0.00 deg | -0.06% to +0.05% |
| Knock on the camera mount (one firm knock by hand) | `rig/2026-10-14/095420_606701`, 09:54:20 | DRIFT, "rolled 5.9 deg clockwise" | 5.86 deg | -0.46% to +0.44% |
| Second, harder knock (Aaron) | `rig/2026-10-14/095610_032904`, 09:56:10 | DRIFT, "rolled 6.9 deg clockwise" | 6.85 deg | -1.35% to +1.21% |

Each knock rolled the camera; neither moved a corner tag out of view. The FAIL limits (roll 10 deg,
corner scale 8%, a missing corner tag) were not reached, so both knocks read DRIFT. Aaron decided
to stop there rather than knock harder (risk to the mount) and to use the two knock photos as the
roll test, which PLAN.md sets at about 5 deg (2026-10-14).

Rail angles (script `/home/pi/scratch/m2-acceptance-2026-10/rail_angles.py`: the strongest
near-horizontal edge in each rail's region found by a Hough search, then fitted by least squares
to its edge points over x = 1500 to 7600 px, about 3800 to 4300 points per rail, standard error
0.0004 to 0.0007 deg; top and bottom rails interpolated to the image centre as in section 9.3):

| Photo | Top rail | Bottom rail | At the image centre | Change from baseline | App's roll | Difference |
|---|---|---|---|---|---|---|
| Baseline | +0.228 deg | -0.396 deg | -0.082 deg | | 0.00 deg | |
| First knock | +6.007 deg | +5.539 deg | +5.773 deg | +5.86 deg | 5.86 deg | 0.00 deg |
| Second knock | +6.919 deg | +6.563 deg | +6.734 deg | +6.82 deg | 6.85 deg | 0.03 deg |

**Result.** Roll: **pass**, the app's roll agrees with the rails within 0.03 deg at about 5.9 and
6.9 deg (criterion 0.2 deg). Knock: **detected, but not FAIL**: both knocks were flagged DRIFT and
neither was passed as OK; PLAN.md's wording asks for FAIL, which the tripwire gives only at a 10
deg roll, an 8% corner scale change or a missing corner tag. On the old camera FAIL came from a
corner tag pushed out of view. Whether a knock of this size should read FAIL is a question about
the tripwire's provisional limits, not about the camera, and is not decided.

**Missing corner tag, checked after the closing calibration (Aaron, 2026-10-14).** Against
calibration `20261014T111147292361`, verdicts recomputed as above:

| Step | Photo (UTC) | Verdict |
|---|---|---|
| Baseline | `rig/2026-10-14/115539_140848`, 11:55:39 | OK, roll 0.00 deg |
| Corner tag 455 covered by hand | `rig/2026-10-14/115707_089824`, 11:57:07 | FAIL, "corner tag(s) [455] present at calibration are missing now" |
| Tag uncovered | `rig/2026-10-14/115721_414161`, 11:57:21 | OK, roll 0.00 deg |

**Decision (Aaron, 2026-10-14): roll and knock signed off.** The knocks were detected (DRIFT) and
the missing-corner-tag path gives FAIL; a harder knock was not tried, being costly and a risk to
the mount. PLAN.md's M2 line was changed to match: a hard knock is flagged (DRIFT or FAIL, never
OK), and a missing corner tag gives FAIL.

**Covers.** Rolls of about 5.9 and 6.9 deg, both clockwise, produced by knocks. No table contact
was reported.
 PLAN.md asks for about 5 deg (section 9.3 reached about
3). **Pass:** the app's roll agrees with the rails within 0.2 deg, and the knock gives FAIL.

### 14.6 Closing calibration and validation

**Labels:** validation for the validation session; development check for the closing calibration.

After 14.5 the camera has moved. A new calibration at experiment height, made current, and a
complete validation give the bands the rig then runs with. Not a pass or fail test.

**Run, 2026-10-14.** Aaron turned the camera back by hand after 14.5; the rails then read +0.64 deg
at the image centre, against -0.08 deg at the 14.5 baseline, so the camera ended about 0.7 deg from
its morning position (a new calibration follows, so this does not matter). Lens 6.05, Aaron's
choice. Calibration `20261014T111147292361` (11:11 UTC, made current, 30.0 mm tags, residual
0.48%). Validation session `20261014T111253582634`: counted rounds at 11:14, 11:35 and 11:47 UTC,
33.5 minutes first to last, shortest gap 12.7 minutes; a round at 11:45 was not counted (49.6% of
tags moved, under the 50% rule); 84.2%, 75.8% and 63.9% of tags moved in the counted rounds; 85 to
90 tags per slot; no camera events.

| Slot | Band | Median error | Slot | Band | Median error |
|---|---|---|---|---|---|
| North 1 | ±2.5% | +0.05 | South 1 | ±1.8% | +0.42 |
| North 2 | ±1.6% | +0.56 | South 2 | ±1.5% | +0.13 |
| North 3 | ±2.0% | -0.22 | South 3 | ±2.1% | -0.09 |
| North 4 | ±2.6% | -0.62 | South 4 | ±2.6% | -0.55 |
| North 5 | ±1.3% | -0.04 | South 5 | ±1.5% | -0.51 |
| North 6 | ±1.9% | +0.40 | South 6 | ±2.2% | +0.90 |

Median of the slot medians 0.00 points. **These are the current bands of SN001** (lens 6.05). Two
small groups of high readings look like sheet corners not lying flat: North 1 in round 1 (2 tags,
up to +6.1%) and South 6 in round 3 (3 tags, up to +5.5%, the third time at that slot in three
days). Neither was flagged by the validation checks, and neither widened its slot's band much.
The tray at South 6 has not been checked.

### 14.7 Summary

| Test | Pass criterion | Result on SN001 | SN000 (section 9) |
|---|---|---|---|
| 14.1 Repeat validation | Whole table at least 90% inside the first day's bands, no slot below 75% | **Pass**: 94.1%, lowest slot 81% (clean pair, 2026-10-13 and 10-14); also 93.7%, lowest 82% with a stated deviation (10-12 and 10-13) | Not run |
| 14.2 Tape measure | App within 2% of the tape | **Pass**: about 1.3% long, both methods | Pass: 1.4% to 1.7% long |
| 14.3 Two calibrations, cold start between | Difference at every slot centre smaller than its band | **Pass**: -0.08 to +0.19 points, at most 0.11 of a band | 0.02% to 0.16%, no cold start |
| 14.3 Settling hour | None (measurement) | -2.73 points at +0, back within 0.31 by +15 min | -1.73 at +0, -0.41 at +15, -0.14 at +60 |
| 14.4 Two heights | Shape difference below both residuals | **Pass**: 0.39 points against 0.50% and 0.66% | Pass: 0.16 |
| 14.5 Roll | App within 0.2 deg of the rails | **Pass**: within 0.03 deg at 5.9 and 6.9 deg | Pass: 0.06 deg at 3.0 deg |
| 14.5 Knock | A hard knock is flagged (PLAN.md as changed 2026-10-14; was "gives FAIL") | **Signed off**: both knocks read DRIFT (rolls of 5.9 and 6.9 deg); a covered corner tag gave FAIL | FAIL, through a corner tag pushed out of view |
| 14.6 Closing calibration and validation | None | Bands ±1.3% to ±2.6%, lens 6.05 | |

Every result that has a pass criterion passed. The knock read DRIFT, not FAIL; Aaron signed it off
on 2026-10-14 with the covered-corner-tag check, and PLAN.md's wording was changed to match.

## 15. CRISP-DM round 1: trays, tags and green area on the benchmark (method written 2026-10-15, before the photo session)

**Status:** method agreed with Aaron, 2026-10-15. The 15 October photo session ran on 15 October (15.3a to 15.3d).
Issue #153. The plan behind the rounds is summarised in issue #153 and in PLAN.md, *Rounds*.

**Why.** The academic supervisor recommended running the whole loop (photo, segmentation, area,
review) early, with loose targets, so problems with the setup and the expectations show up early
(CRISP-DM). PLAN.md expects segmentation to be the largest error source, and it has not been
measured. This round is the first look.

**Bar for this round (decision, Aaron 2026-10-14).** The pipeline runs end to end and gives a
number per tray. Everything is recorded; nothing is judged against a target yet. Targets for
round 2 are set in the round 1 review at the end of this section.

### 15.1 The benchmark "Benchy Yellow-4"

A 3D-printed plant benchmark. Its design file is not available, so its true leaf area is not
known. Measured by Aaron on 2026-10-15 with vernier callipers (not trusted beyond 0.1 mm).
Number of readings per figure (Aaron, 2026-10-16): the rosette figures were measured twice, every
other figure once. Heights were taken with the callipers' depth rod
from the surface of the yellow base; the base is 4.27 mm thick and sits on the blue tray top, so
height above the tray = h + 4.27 mm.

| Feature | Colour | Measured | Area seen from above (computed) | Height above tray |
|---|---|---|---|---|
| Circle, embedded, NE corner | red | ⌀ 10 mm, h 0 | 78.5 mm² | 4.27 mm |
| Sphere, SE corner | red | ⌀ 8.85 mm, h 6.78 mm | 61.5 mm² | widest outline about 6.6 mm |
| Cylinder, SW corner | red | ⌀ 8.39 mm, h 7.73 mm | 55.3 mm² | 12.00 mm |
| Rectangular prism, NW corner | red | 6.34 x 8.14 mm, h 10.77 mm | 51.6 mm² | 15.04 mm |
| Rosette NW | green | h-max 21.88, h-centre 14.12, ⌀-max 50.87 mm | at most 2032 mm² | top 26.15 mm |
| Rosette NE | green | h-max 28.00, h-centre at least 19.05, ⌀-max 67.20 mm | at most 3547 mm² | top 32.27 mm |
| Rosette SW | green | h-max 19.35, h-centre 12.78, ⌀-max 38.68 mm | at most 1175 mm² | top 23.62 mm |
| Rosette SE | green | h-max 24.21, h-centre at least 15.41, ⌀-max 59.64 mm | at most 2794 mm² | top 28.48 mm |

The solid areas are computed from the calliper dimensions (π r² for the round solids, X x Y for the
prism). The sphere's outline seen from above is its widest circle, at h minus the radius. The
rosette limits are a full circle of the widest diameter; the leaves cover less, so these are upper
limits, not areas.

*Correction, 2026-10-15:* the SE and SW rosette diameters were first written the wrong way round; the stills showed it and Aaron confirmed (SW 38.68 mm, SE 59.64 mm; the table above is corrected). The rosette diameters are vernier calliper estimates with no check of their accuracy (Aaron), so the upper limits made from them are estimates too.

**What it can and cannot show.** The red solids are known areas at known heights, but small: at 50
to 80 mm² most of their pixels lie near an edge, so edge pixels will dominate their error. The
rosettes show repeatability (the same object in every slot and rotation should read the same) and
plant-like colour on a blue tray, not accuracy. Plastic is shinier and a different green than
leaves. Expected effect of height alone (0.145% of area per mm, section 4): 0.6% to 2.2% on the
solids, 3.4% to 4.7% at the rosette tops.

### 15.2 Data

- 39 gallery stills of the benchmark taken on 15 October (12 and 27, from two experiments), moved
  through the frame and rotated on each tray. Capture names recorded with the results. The
  benchmark analysis (15.5) used these and the 53 photo session stills, 92 in all.
- The 15 October photo session (15.3).
- Tray tag designs in the chamber, all 36h11, IDs 1 to 12 (the 4x5 series; IDs 1 to 3 are the 20 mm tags by their size in the image), tag in cell A1 of a 4x5 tray, trays at mixed
  orientations: 3 x 30 mm black on white paper extending past the tray corner, 3 x 20 mm black on
  white paper extending past the tray corner, 6 x 30 mm green 3D-printed on white inside the tray.

Photos in `/var/lib/npec-rig/rig/`; scripts in `experiments/round1/`. Calibration, validation and
lens position of every still are read from `rig.db` and recorded with the results.

### 15.3 The 15 October photo session

Aaron is in the chamber on 15 October only, so every photo that needs a move is taken then. Door
closed and lights on for every photograph. In this order:

| Step | Stills | What | Taken (record step, stills) |
|---|---|---|---|
| a | 10 | Nothing moved (repeatability of tag detection and area); taken 07:57 to 07:58 UTC, experiment "tag-testing" | 1, 10 |
| b1 | 1 | Every tray turned 180° in its own slot (trays fit their slots at 0° or 180° only) | 2, 4 |
| b2 | 1 | Trays swapped between the North and South rows, orientation kept from b1 (optional) | 3, 3 |
| b3 | 1 | Trays moved to other slots in their row, so each tag design reaches the frame centre and both ends (optional) | 4, 3 |
| c | 1 | Trays pushed as close together as they go (worst case for splitting trays) | 5, 2 |
| d | up to 12 | Benchmark on each slot, filling slots the gallery stills miss, frame centre and corners at least | 6, 12 (one per slot) |
| e | 5 | Benchmark on one slot, nothing moved (area repeatability) | dropped (15.3a) |
| f | 1 | Trays without the benchmark (background) | dropped (15.3a) |

*Taken column added 2026-10-16* from the record file `experiments/round1/session-2026-10-15.csv`,
which numbers the steps 1 to 6; the planned columns are left as written before the session. After
step 6 the record continues with R2-1 to R2-4, the second tag round (19 stills, 15.3a and 15.3b),
and R3, the one-hour run (123 stills, 15.3d).

### 15.3a Session 1 outcome and the second tag round (method written 2026-10-15, before the second round)

**Label: development check** for the session 1 tag counts: tags found or missed, with no true
area.

**Calibration, validation and lens of every tag still (read 2026-10-16).** From the `capture` table of
`rig.db`, matched by still name to `experiments/round1/session-2026-10-15.csv`: all 34 session 1
stills, all 19 round 2 stills (15.3b) and all 123 stills of the one-hour run (15.3d) were taken under
calibration `20261014T111147292361` and validation `20261014T111253582634`, at lens position 6.05,
with no capture flags. These are the same as the benchmark stills (15.5).

**Session 1 (steps 1 to 6, 34 stills, record in `experiments/round1/session-2026-10-15.csv`).**
Steps 7 (benchmark repeated on one slot) and 8 (trays without the benchmark) were dropped: step 1
already repeats the benchmark on one slot 10 times, and in every still 11 of 12 trays carry no
benchmark (Aaron). Tray tags found: 399 of 408 sightings. Misses: tag 1 (20 mm paper) 5 of 34,
tag 2 (20 mm paper) 3 of 34, tag 5 (30 mm green) 1 of 34. Tag 1 was prepared without an adequate
quiet zone (Aaron) and is replaced.

**Why a second round.** The final tray tags must be about 20 mm, 3D printed, on the outside edge
of the tray: the hard clearance at the tray side is 27 mm, and 30 mm edge tags collide with
equipment elsewhere in the lab (Aaron, 2026-10-15). Three 20 mm tags, one badly prepared and all
on the right half of the frame when missed, are too few to judge the size. The supervisor is open
to changing the design given good evidence of a problem.

**Design (paired).** Each of the 6 green-tag trays keeps its 30 mm green tag and gains a 20 mm
paper tag on its outside edge, IDs 13 and up (one ID per tag, never a duplicate in the frame).
Pairs recorded by Aaron before the photos (green 30 mm : 20 mm paper): 4:0, 5:14, 6:16, 7:17, 8:13, 11:15. So the green 30 mm tags are 4, 5, 6, 7, 8 and 11; the black 30 mm reference tags are 9, 10 and 12; the 20 mm tags are 0, 1, 2, 3, 13, 14, 15, 16 and 17. Tag 1 is replaced by a properly
prepared print with the same ID; the old print leaves the chamber. The 3 black 30 mm trays stay
as a reference. Steps, stills taken by the agent through the rig's capture API: nothing moved
(10), North and South rows swapped (3), trays swapped within rows (3), trays pushed together (3).

**Decision rule (accepted by Aaron, 2026-10-15, before the photos).** A *pair* is the 20 mm and the
30 mm tag on the same tray in the same still; a *position* is one layout step of at least 3 stills
with nothing moved. 20 mm has a problem if either:

- **A. Persistent miss (main rule).** A properly prepared 20 mm tag is missed in every still of a
  position while the 30 mm tag on the same tray is read in at least one of them.
- **B. Higher miss rate (supporting rule).** In at least 5% of pairs the 20 mm tag is missed while
  its partner is read, and the reverse happens less than a fifth as often.

Otherwise: no problem shown. The 5% and the fifth are decisions, not measurements. Every miss is
listed with its still name and position. A tag found badly prepared afterwards is reported
separately with the reason, never dropped. Limit: paper tags, not 3D prints; the 3D-printed tag
needs its own check (issue #70).

### 15.3b Result of the paired 20 mm round (2026-10-15, 09:06 to 09:28 UTC)

**Label: development check.** Tags found or missed, with no true area.

19 stills, experiment "tag-testing", steps R2-1 to R2-4 in `experiments/round1/session-2026-10-15.csv`:
nothing moved (10), North and South rows swapped (3), trays swapped within rows (3), trays pushed
together (3). Detector: `npec_rig.tags.detect_tags`, unchanged. Stills taken through `POST /capture`;
no lens flag on any.

**Rule A (persistent miss): met, 4 cases.** A 20 mm tag missed in every still of a position while its
30 mm partner on the same tray was read:

| Step | 20 mm tag | 30 mm partner | Stills |
|---|---|---|---|
| R2-1 nothing moved | 14 | 5 | 10 |
| R2-2 rows swapped | 0 | 4 | 3 |
| R2-3 swapped within rows | 14 | 5 | 3 |
| R2-3 swapped within rows | 15 | 11 | 3 |

**Rule B (miss rate): met.** In 40 of 114 pairs (35%) the 20 mm tag was missed while its partner was
read; the reverse happened 0 times.

**Misses per tag in 19 stills.** 20 mm: tag 0 11, tag 1 (new print) 0, tag 2 5, tag 3 1, tag 13 1,
tag 14 15, tag 15 7, tag 16 0, tag 17 7. 30 mm: tag 5 1, all others 0. So 48 misses in 171 20 mm
sightings against 1 in 171 30 mm sightings.

**What it does and does not show.** Under the rule agreed before the photos, 20 mm paper tags have a
problem on this rig: some are missed persistently at positions where a 30 mm tag on the same tray is
read. Every tag that was missed persistently was read at some other position (tag 14 in R2-2, tag 0 in
R2-3 and R2-4, tag 15 in R2-2 and R2-4), so the prints are readable and the misses depend on where the
tag sits. The tags were prepared that morning by Aaron; no tag has been found badly prepared. Not
shown: the cause (position in the frame, light, how the paper lies, or detector settings), or how
3D-printed 20 mm tags behave (issue #70).

### 15.3c Detector settings on the same 19 stills (2026-10-15, from saved photos)

**Label: development check.** Tags found or missed, with no true area.

**Question.** Are the 20 mm misses in 15.3b caused by the tags, or by the detector settings? The
rig's settings (`npec_rig.tags._detector_parameters`) were tuned for calibration tags and are
frozen; this test ran a copy with one change at a time, in a scratch script, without changing
`tags.py`. Same 19 stills, OpenCV 4.10.0 ArUco detector, AprilTag 36h11, images read as grayscale
by OpenCV. Also counted: any tag ID that is not on the table (IDs other than 0 to 17 and the corner
tags 450 to 499), since looser settings can report tags that are not there.

| Setting | 20 mm missed (of 171) | 30 mm missed (of 171) | Persistent misses (rule A) | IDs not on the table |
|---|---|---|---|---|
| A the rig's settings | 50 | 0 | 4 | none |
| B error correction rate 1.0 | 50 | 0 | 4 | none |
| C bit sampling 8 px per cell, ignored margin 0.2 | **0** | **0** | **0** | none |
| D threshold windows 3 to 53 px, constant 5 | 39 | 0 | 3 | none |
| E polygon accuracy 0.05 | 50 | 0 | 4 | none |
| F B, C, D and E together | 0 | 1 | 0 | none |

Setting A gives 50 and 0 here against 48 and 1 in 15.3b: 15.3b converted colour to grey with the
rig's own conversion (`camera.to_grayscale`), this test with OpenCV's. The difference is 3
sightings in 342.

**What it shows.** On these 19 stills the 20 mm paper tag misses come from how the detector reads
the tag's pattern (OpenCV's default reads each pattern square from 4 x 4 pixels after removing
perspective; setting C uses 8 x 8 and ignores more of each square's edge), not from the tag size.
With setting C, rules A and B of 15.3a are not met.

**What it does not show.** Whether setting C changes the calibration corner positions (it should
not: it affects only how the pattern is read, but that is not measured, so the calibration keeps
its frozen settings); whether it holds on other stills (session 1, calibration frames) and on
3D-printed 20 mm tags (issue #70).

### 15.3d One-hour unattended run (method written 2026-10-15, before the run)

**Label: development check.** Tags found or missed and the steadiness of the stills, with no true
area.

**Question.** With nothing moved for an hour, how steady are tag detection and the benchmark's
green and red areas from one still to the next, and does anything drift? **Setup.** The layout of
round 2 step 4 (trays pushed together, 20 mm tags on the 6 green trays, benchmark on its tray), door
closed, nobody in the chamber (Aaron at lunch). **Method.** One still every 15 seconds, start to
start, for 60 minutes, about 240 stills, taken by the agent through `POST /capture` into experiment
"tag-testing", step R3 in `experiments/round1/session-2026-10-15.csv`. Every sidecar records lens
position, exposure and colour gains, so drift in those is read from the stills. **Analysed:**
tag detection per still with the rig's settings and with setting C (15.3c); benchmark areas through
issue #154's method. Not covered: the chamber light cycle (the run is shorter than it).

**As run.** Stopped early by decision (Aaron back early; 30 minutes judged enough for round 1): 123 stills, 10:01:50 to 10:32:19 UTC, no capture error, no lens flag.

**Results.** Script `experiments/round1/run_analysis.py`, per still in `experiments/round1/run-2026-10-15-tags.csv`. Grey from the rig's own conversion (`camera.to_grayscale`); setting A is the rig's detector, setting C is A with finer bit sampling (15.3c).

| | Setting A (rig) | Setting C |
|---|---|---|
| 20 mm tags missed (9 tags x 123 stills) | 165 of 1107 (14.9%): tag 14 55, tag 2 46, tag 3 42, tag 15 22 | 0 of 1107 |
| 30 mm tags missed | 1 of 1107 (tag 11, once) | 1 of 1107 (the same) |
| Detection time per still, mean (SD), min to max | 4.20 s (0.23), 3.99 to 6.33 | 4.17 s (0.11), 3.86 to 4.57 |

With nothing moved, the rig's settings missed 4 of the 9 20 mm tags in many stills, tag 14 in 55 of 123; setting C missed none. Detection time is the same within its spread, so setting C costs no measurable time (one pass per still on the Pi 5, grey image already made; issue #156 repeats the timing).

**Steadiness over the 30 minutes.** Exposure 6651 microseconds, analogue gain 1.0 and lens 6.05 did not change in any still. The colour gains moved slightly: red 1.994 to 2.012 (0.9%), blue 1.620 to 1.633 (0.8%). Their effect on the green and red areas is not measured here.

**A tag that was not a tray tag.** Both settings read ID 29, which is in the tray ID range, in 3 (A) and 4 (C) stills. It is a real printed tag: an offcut of a tag sheet in a yellow waste bin at the bottom edge of the frame (about x 7047, y 6688). So a tag print lying anywhere in view is read as a tray. Discarded prints must leave the chamber, or the app must ignore tags outside the table.

### 15.3e Tray tag detector check: timing, all 53 stills, calibration unchanged (issue #156, method written 2026-10-16, before the analysis)

**Label: development check** for parts 1 and 2 (tags found or missed, with no true area). Part 3 is a
**measurement** of corner positions in pixels, from saved photos.

**Question.** 15.3c and 15.3d found that setting C (setting A, the rig's detector, with
`perspectiveRemovePixelPerCell = 8` and `perspectiveRemoveIgnoredMarginPerCell = 0.2`) reads every
20 mm paper tray tag the rig's settings miss. Before tray tags get their own detector settings:
what does it cost in time, does it hold on all 53 tag-test stills, and does it leave calibration
tags and corner tags exactly as they were?

**Common to all parts.** Saved photos only, no camera. Each JPEG is decoded with Pillow to RGB and
turned to grey with the rig's own `camera.to_grayscale`, as `tags.detect_tags` does. OpenCV
4.10.0 ArUco detector, AprilTag 36h11. Setting A is `tags._detector_parameters()` unchanged;
setting C is a copy with the two changes above. Script `experiments/round1/tag_detector_check.py`,
results per still in CSV files beside it. Commit id, OpenCV version, OpenCV thread count and the
Pi's load average are recorded with the results.

**Part 1. Timing.** On the 19 round 2 stills (R2-1 to R2-4) and the 7 calibration stills of part 3:
for each still, one grey image, then A, C, A, C, A, C in turn (3 runs each, interleaved so a change
in load affects both settings alike). Reported: time per still for A, for C, and for A followed by
C (two passes, which is the cost if calibration keeps setting A and tray tags use C on the same
photo), as mean, standard deviation, minimum and maximum, plus the paired per-still difference C
minus A. Only the detector call is timed; decoding and grey conversion are not. Whether the time
found is acceptable is a decision, not a measurement, and is labelled as one.

**Part 2. All 53 stills.** Setting A and setting C on each still. Expected tags:

- Session 1 (steps 1 to 6, 34 stills): tags 1 to 12. 20 mm paper: 1, 2, 3. 30 mm: 4 to 12. Tag 1
  is the old print, badly prepared (15.3a); its misses are reported separately, never dropped.
- Round 2 (R2-1 to R2-4, 19 stills): tags 0 to 17 as in 15.3a; 20 mm 0, 1, 2, 3, 13 to 17; 30 mm 4 to
  12. Pairs as recorded in 15.3a.

Reported for each setting: misses per tag and step; rule A and rule B of 15.3a on round 2. Session 1
had no 20 mm and 30 mm pairs on one tray, so for session 1 rule A is read as: a 20 mm tag missed in
every still of a step while the 30 mm tags in those stills are read. Step 5 has 2 stills, fewer
than the 3 that 15.3a requires for a position, and is reported but flagged. Any ID found that is
not an expected tag and not a corner tag (450 to 499) is listed with its still and position, then
checked on the photo: a real printed tag in view (such as ID 29 in 15.3d) is reported as such, and
an ID with no tag at that place is an invented tag.

**Part 3. Calibration unchanged.** Every still in `/var/lib/npec-rig/rig/*/` whose sidecar says
`"purpose": "calibration"`: 7 stills, 2026-10-09 to 2026-10-14. (The old `calibration/frames/`
folder stops at 2026-10-08 and is not used.) For calibration tags (300 to 449) and corner tags
(450 to 499), compared between A and C: the set of IDs found, and, matched by ID, the largest
absolute difference of any corner coordinate in pixels, per still and overall. Expected: the same
IDs and a difference of 0.0 px, because C changes only how the pattern inside a tag is read, after
the corners are found. Measured, not assumed: any difference larger than 0.0 is reported with its
tag and still.

**Decision rule (written before the analysis).** Tray tags (IDs 0 to 299) get their own detector
settings in `tags.py`, with calibration and corner tags still read with setting A, only if all three
hold: (1) the time is judged acceptable by Aaron from the numbers of part 1; (2) on all 53 stills,
setting C misses no more tray tag sightings than setting A, meets neither rule A nor rule B, and
finds no invented tag; (3) part 3 finds the same IDs and 0.0 px corner difference on all 7 stills.
If any fails, `tags.py` stays as it is and the result is written up here.

**Covers and does not cover.** Paper 20 mm tags on the 15 October layouts, one lighting setting,
one lens position per photo set. Not covered: 3D-printed 20 mm tags (issue #70), other lighting,
and calibration stills taken after 2026-10-14. Seven calibration stills are all that exist.

**As run.** 2026-10-16, 09:26:33 to 09:43:41 UTC, OpenCV 4.10.0 with 4 threads. The method was
committed in `55d27a2` before the run; the script as run was committed with the results in
`971c49d` (`tag-detector-run.json` records `55d27a2`, the commit checked out while the script was
still uncommitted). A later commit changed only how the corners file is laid out (one line per
still); its data were checked equal to the file as first written. Load average (1 minute) 2.36 at the start, from other work on the Pi,
then 2.5 to 4.4 while the script itself ran. Every timed run of a still found the same IDs as its
other runs. Raw data: `experiments/round1/tag-detector-stills.csv` (IDs found and each timed run,
per still), `tag-detector-corners.json` (corners of tags 300 to 499 for both settings, per
calibration still), `tag-detector-run.json`; summary printed by `tag_detector_summary.py`.

**Part 1 result: timing.** Seconds for one detector pass on a 64 MP still (mean of 3 runs per still,
then mean (SD), minimum to maximum over stills):

| Stills | Setting A | Setting C | A then C (two passes) | C minus A, per still |
|---|---|---|---|---|
| Round 2 (19) | 4.02 (0.38), 3.79 to 5.55 | 4.01 (0.33), 3.82 to 5.33 | 8.03 (0.71), 7.61 to 10.87 | -0.00 (0.08), -0.22 to 0.13 |
| Calibration (7) | 4.65 (0.12), 4.38 to 4.72 | 4.67 (0.11), 4.44 to 4.74 | 9.32 (0.23), 8.81 to 9.45 | +0.02 (0.03), -0.03 to 0.06 |
| All 26 | 4.19 (0.44), 3.79 to 5.55 | 4.19 (0.41), 3.82 to 5.33 | 8.38 (0.85), 7.61 to 10.87 | 0.00 (0.07), -0.22 to 0.13 |

Run-to-run spread on one still (median standard deviation of its 3 runs): A 0.05 s, C 0.04 s. So
setting C takes the same time as setting A, as 15.3d found on 123 stills. Running both on one photo
costs a second pass, about 4.2 s more per photo.

**Part 2 result: all 53 stills.**

| | Setting A | Setting C |
|---|---|---|
| Session 1, 20 mm missed (3 tags x 34 stills) | 8 of 102: tag 1 (old print) 5, tag 2 3 | 0 of 102 |
| Session 1, 30 mm missed (9 x 34) | 1 of 306 (tag 5, step 1) | 1 of 306 (the same) |
| Round 2, 20 mm missed (9 x 19) | 47 of 171: tag 14 15, tag 0 11, tag 15 7, tag 17 7, tag 2 5, tag 3 1, tag 13 1 | 0 of 171 |
| Round 2, 30 mm missed (9 x 19) | 1 of 171 (tag 5, R2-1) | 1 of 171 (the same) |
| Rule A, persistent misses | Round 2: tag 14 in R2-1 and R2-3, tag 0 in R2-2, tag 15 in R2-3. Session 1: tag 1 (old print) in step 3; tags 1 and 2 in step 5 (2 stills, flagged) | none |
| Rule B, 20 mm missed with partner read (round 2) | 40 of 114 pairs; reverse 0 | 0 of 114; reverse 1 (tag 5 missed, tag 14 read) |
| IDs not on the table | none | none |

The old, badly prepared print of tag 1 (15.3a) is read in all 34 session 1 stills with setting C.
Round 2 setting A gives 47 misses here, against 48 in 15.3b and 50 in 15.3c: those used OpenCV's JPEG
decoder, this check uses Pillow's as the rig does (`images.py`), and 15.3c also OpenCV's grey
conversion. The one 30 mm miss is the same tag in the same still with both settings.

**Part 3 result: calibration unchanged (measurement).** All 7 calibration stills: 145 calibration
tags and corner tags 450, 451, 452 and 455 found by both settings, the same IDs in every still, and
the largest corner coordinate difference between A and C is 0.000000 px in every still (1043 tags
compared). Setting C changes which tags are read, not where their corners are, on these stills.

**Against the decision rule.** (2) holds: setting C misses 0 tray tag sightings against 55 for
setting A, meets neither rule, and finds no invented tag. (3) holds: same IDs, 0.0 px. (1) is a
decision for Aaron from the time above.

**Outcome (Aaron, 2026-10-16).** On this evidence the final tray tags will be 3D-printed 20 mm tags.
The detector is not changed in this issue: `tags.py` keeps its frozen settings for every tag. If tray
tags later get setting C, the preferred design is two passes (calibration and corner tags with the
frozen settings, tray tags with C, about 8.4 s instead of 4.2 s per 64 MP still); one pass with C for
every tag remains possible after a check on more calibration stills.

**Done in issue #192 (2026-10-16).** Tray tags (0 to 299) are now read with setting C in a second
pass (`tags._tray_detector_parameters`); calibration and corner tags keep the frozen settings.
`images.TAG_DETECTOR_VERSION` is 2. Tags stored by version 1 are still used when their photo is no
longer in the photos folder (776 of 804 stored searches on 2026-10-16, photos in the old
`captures/` folder): they cannot be searched again, and calibration and corner tags are identical
between the versions (part 3).

**Why this is not yet proof for 3D-printed tags.** (1) Every 20 mm tag here was paper; the
3D-printed tag needs its own test (issue #70). (2) Setting C was chosen on the round 2 stills
(15.3c); the stills not used to choose it are session 1 (20 mm tags 1 to 3 only) and the one-hour
run (15.3d, the layout of round 2 step 4). (3) Stills taken with nothing moved repeat one test, so
the number of independent cases is the number of layouts times tags, about 70, not 1380 sightings.
(4) One day, one lighting setting, no plants near the tags, no weeks of dust or condensation. A
defensible check of the printed tags needs new layouts, setting C fixed in advance and a pass rule
written before the photos.

![Four 20 mm tray tags marked missed by the frozen settings](figures/15.3e/frozen-settings-missed-20mm-tags.jpg)

*Figure 15.3e-a. Still `090640_702608` (step R2-1): 20 mm tags 0, 17, 14 and 15 on the tray edge, each outlined where it lies and marked MISSED by the frozen detector settings, although each is in view; slightly soft at this size. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/156-tray-tags/step-R2-1_090640_702608_missed-tags-closeup.jpg`.*

![The same four tags found with finer bit sampling](figures/15.3e/finer-sampling-found-20mm-tags.jpg)

*Figure 15.3e-b. The same still and tags, all four found with the finer bit sampling adopted for tray tags (`tags._tray_detector_parameters`). Copied into `docs/figures/` on 2026-10-23 from `~/scratch/192-tray-tags/step-R2-1_090640_702608_new-tags.jpg`.*

### 15.4 What is measured

Each tray is one region; tags give identity only (decision, Aaron 2026-10-14). Trays are found by
their blue, the benchmark's leaves by a green threshold (excess green), its solids by a red
threshold; tag areas are masked out from the detected tag corners. Pixel areas become mm² through
the calibration homography. Recorded:

- per tag design: detected or not, per slot and rotation, with the detector's confidence margin
- trays separated and matched to a tag: how many of 12, per still
- green area per tray, in mm²
- red solids: area per still against the computed area above
- rosettes: area per slot and rotation, the spread, and that it stays below each upper limit

*Added 2026-10-16.* Trays separated and matched to a tag are counted in 15.5c: 2085 of 2112 trays
right on 176 stills (98.7%), 163 of 176 stills passing all 3 rules. The trays were split with
FastSAM on the Hailo-8, not the blue threshold planned above, because the blue threshold does not
split touching trays (15.5c). Whether that rate is good enough is decided by Aaron after tray
tracking (15.5d).

### 15.5 Results: red and green area on the benchmark (issue #154)

**Labels:** red solids: reference comparison (their known areas come from calliper readings of
the solids themselves, not from the printed tags). Rosettes: development check (their true area
is not known, so this is repeatability only).

From the #154 session; full record in `experiments/round1-benchy/NOTES.md` and `results.csv` (main, commit 68ea0ad, PR #155), script `experiments/round1-benchy/benchy.py`.

**Data.** 92 stills of the benchmark, 15 October: experiment `2026-10-12_631bb6b5` (12),
`2026-10-15_83acd97d` (27), `2026-10-15_44a9e96e` tag-testing (53, session 1 and the second tag
round). All under calibration `20261014T111147292361`, validation `20261014T111253582634`, lens
6.05, no capture flags. The benchmark is in all 92. Leaving out the 19 second tag round stills
changes the rosette means by at most 3.5 mm² and the mean solid errors by at most 1.7 points.

**Method.** Fixed thresholds, nothing trained, picked on one probe still and not tuned against
the results (decisions): red in HSV (hue 0 to 8 or 170 to 180, saturation at least 120, value at
least 80), green by normalised excess green above 0.1 with green above red. Only colour inside
the benchmark's yellow base (its hull grown by 20 px) counts; tray tags masked from
`detect_tags` corners. Orientation from the largest rosette (NE); pieces go to their nearest
corner. Area = pixel count over the square of the calibration scale field's local px/mm at the
piece's centre (as `certainty_map.py`); the app has no pixel to mm homography. No height
correction.

**Raw data.** Stills, read only: `/var/lib/npec-rig/experiments/<experiment>/stills/2026-10-15/`
for the three experiments named above. Capture rows (calibration, validation, lens, flags) from
`rig.db` table `capture`. The overlays (one half size crop per still with the masks drawn) are not
kept in the repo; `benchy.py` makes them again from the stills. Analysis run 2026-10-15.

**Decisions in the method.** The thresholds were picked by looking at one probe still,
`2026-10-15_83acd97d` `065407_243036`. A still counts as a repeat of the one before it (same
experiment, "nothing moved") when the base centre moved less than 20 px (about 4 mm at
4.85 px/mm) and its turn changed less than 1 degree. Red and green pieces under 300 px are
dropped (at most 345 px of green in any still). All of these are decisions, not measurements.

**Coverage.** Stills per slot: North 1 4, North 2 9, North 3 10, North 4 4, North 5 7, North 6 7,
South 1 4, South 2 21, South 3 4, South 4 4, South 5 4, South 6 14. South 1 was seen at one
quarter turn only; every other slot at 2 or 3 of the 4. 57 distinct positions: 47 single stills
and 10 groups with nothing moved.

**Rosettes.** Spread across all 92 stills (all slots and turns), SD as a share of the mean:
NE 1.5% (mean 1823.8 mm²), SE 1.9% (1123.6), NW 3.2% (619.4), SW 3.6% (298.2). Within 9 groups of
3 to 11 stills with nothing moved: 0.02% to 0.79%. Between slot means: NE 3.8%, SE 5.7%, NW 9.8%,
SW 13.1% (lowest to highest slot, as a share of the mean). All 4 below their upper limits in all
92 stills (they cover 25% to 51% of them). The true leaf area is not known, so this is
repeatability, not accuracy.

The widest outline measured in the stills (smallest circle around all the green of a rosette)
against the calliper ⌀-max: NE 68.0 to 72.0 mm (calliper 67.20), SE 58.9 to 63.4 (59.64), NW
49.5 to 54.2 (50.87), SW 41.2 to 43.6 (38.68). Height alone predicts the outline 1.7% to 2.3%
larger in diameter (half the 3.4% to 4.7% area effect at the rosette tops, 15.1); SW reads 6.5%
to 12.7% larger, which height does not explain. The calliper values are estimates (15.1).

**Red solids** (known area, mean error, range over 92 stills): prism 51.6 mm², +39.4%, -14.7% to
+83.2%; circle 78.5 mm², -20.7%, -32.1% to -11.5%; sphere 61.5 mm², -16.4%, -23.0% to -9.4%;
cylinder 55.3 mm², +18.6%, -22.3% to +44.4%. Prism and cylinder are close in the middle slots
(North 3, North 4, South 3, South 4: -6.8% to +20.2%) and up to +75.5% at the row ends, where
their sides are seen as well as their tops; height alone predicts 1.7% to 2.2%. The flat circle
and the sphere read small in every slot. Likely cause, not measured: the red threshold leaves out
the blurred edge (cut-off hue 8, solids at hue 4, base at 27). Per slot table in NOTES.md.
Within the 9 groups with nothing moved, the SD of each solid's area is 0.07 to 0.83 mm², so the
spread across stills comes from moving the benchmark, not from repeating the photo.

**Problems found in the method and how they were handled.**
- Orientation. The first run named the corners from the least round red piece, meant to be the
  prism. In 6 of 92 stills the cylinder, seen from the side, was less round, and every name in
  those stills was a quarter turn off. Orienting from the largest rosette (NE) fixed all 6. As a
  recorded cross-check, the least round red piece is in NW in 86 stills and in SW (the cylinder)
  in 6.
- Turned base. In 3 stills (tag-testing step 4) the base was turned about 18 degrees from square
  and was not found until the squareness test used the turned rectangle instead of the upright
  box.
- The SW rosette comes apart. Its thin leaves break into 2 or 3 green pieces in 82 of 92 stills.
  The pieces in each corner are merged into one rosette; before merging, SW read 34.3 mm across
  instead of about 42 mm.
- Tags. A tray tag was in the crop in 5 stills (IDs 8, 10, 12), always outside the base region:
  0 tag pixels were inside it, so no tag was counted as plant.
- The white centre beads of the rosettes are not green and are not counted.

**Visual check.** Aaron looked at all 92 overlays on 2026-10-15: masks, outlines and corner names
correct in every one. One person, one pass; confirms what was found and named, not the areas.

**Covers / does not cover.** The plastic benchmark on blue trays at tray-top height, one
calibration, one lens position, one day. Not real leaves, not other lighting, not the accuracy of
the rosette areas. The red solid errors mix edge pixels, sides seen at an angle and height, which
this round does not separate.

### 15.5b Real leaves of known area on the trays (issue #162, method written 2026-10-15 11:53 UTC, before the photos)

**Label: reference comparison.** The scan's scale comes from printed tags, so a wrongly printed
sheet would affect both the scan and the rig.

From the #162 session; full record in `experiments/round1-leaves/NOTES.md`, `results.csv` and
`scan_areas.csv`, scripts `scan_area.py` and `leaves.py`.

**Method (written before the photos).** 3 garden leaves, labelled on the underside by Aaron
(L001 to L003), scanned on an Epson flatbed (300 dpi) with a 180 mm scale and 5 x 30 mm
AprilTags, before and after the photos. Known area = leaf pixels in the scan (the round 1 green
test) over the scan's px/mm measured from the tags along each scanner axis. The leaves laid
loose on the trays, door closed, lights on, focus as set; Aaron recorded the positions. Rig area
= the round 1 green test unchanged, tags masked, through the calibration scale field at the
leaf's centre, no height correction. Rig area against scan area, per leaf and position. Round 1
bar: record everything, judge nothing.

**Data.** Scans 11:49 to 11:51 UTC (before) and 12:05 to 12:07 UTC (after), `L00n.jpg` and
`L00n_after.jpg` in `experiments/round1-leaves/scans/` and, read only, in
`/var/lib/npec-rig/scans/2026-10-15_leaves/` (both with `SHA256SUMS`; times in `scan_times.csv`). 32 stills by Aaron, 11:54 to 12:03 UTC, experiment `2026-10-15_44a9e96e`,
calibration `20261014T111147292361`: 10 with the 3 leaves in a line on the blue trays moving one
slot per still; 11 with the 3 leaves together on a black sheet, one slot per still (North 3, the
benchmark, skipped); 11 the same with the leaves turned over. Positions as recorded by Aaron:
blue, still k, L001 on the k-th slot of South 1 to South 6 then North 6 to North 1, L002 on the
next, L003 on the one after (Aaron recalled 12 stills; there are 10, ending on North 3, North 2,
North 1); black sheet, 003 north west, 001 north east, 002 south. The black sheet was used to
lay the leaves flat; all experimental trays are blue (Aaron). **The black sheet lifted the
leaves about 3 to 10 mm above the blue tray top** (Aaron's estimate, not measured). At 0.145% of
area per mm (section 4) that adds about 0.4% to 1.5% to the black sheet readings.

**Decisions in the method.** Only the two tray rows count, across the full image width (the
aisle with the moss pots and the floor are left out; a first run that used the end slots' boxes
cut the black sheet at South 1 and South 6 and was replaced). The benchmark's base and a small
margin are left out. On a 1/8 decode, pieces of one leaf are joined across gaps up to 4 px for
grouping only (pale midribs split leaves), and a piece joins a leaf only within about 65 mm of
it. Pieces under 40 px on the 1/8 decode (about 100 mm²) are dropped. The 3 leaves on the black
sheet lie almost touching and are measured together, against the sum of their known areas.

**Scan scale and known areas.** Tag scale 11.643 to 11.663 px/mm across the scanner and 11.777 to
11.790 px/mm along it (the axes differ by 1.1%; nominal 300 dpi is 11.811), per-tag spread 0.46%
to 0.61%. Areas before / after: L001 7331.3 / 6779.9 mm² (-7.5%), L002 7448.4 / 7081.0 (-4.9%),
L003 7898.5 / 7532.8 (-4.6%). The leaves shrank 4.6% to 7.5% in 16 minutes. The known area at
each photo is read off a straight line between the two scans (an assumption; results are also
given against each scan).

**Results.** Error = rig area against the known area at the photo.
- Blue trays, each leaf on its own, 27 readings (3 more lay against the benchmark and are listed
  apart): mean -2.49%, SD 3.15, range -9.10% to +3.43%; against the before scan -4.44%, against
  the after scan +1.33%. Per leaf: L001 -3.07% (SD 2.29), L002 -4.58% (2.67), L003 +0.17% (2.57).
- Against the benchmark (North 3): -5.42%, -10.4% and -15.89%; the benchmark's base is left out
  and part of each leaf lay on or next to it.
- Black sheet, the 3 leaves together (they lie almost touching and are not split), 11 slots:
  top side mean +2.99% (SD 2.26, -0.02% to +6.90%), underside +2.45% (SD 2.47, -1.19% to +7.05%).
  The east end (South 5, South 6, North 6) reads +3.2% to +7.1%, the other slots -1.2% to +4.5%.
  Per slot, top / underside: South 1 +1.6 / +0.4, South 2 +1.2 / -1.2, South 3 0.0 / -0.3,
  South 4 +1.8 / +1.5, South 5 +4.6 / +3.2, South 6 +6.8 / +5.2, North 6 +6.9 / +7.1, North 5
  +3.3 / +2.6, North 4 +1.7 / +1.3, North 2 +1.9 / +2.8, North 1 +3.1 / +4.5.
- Leaf identity from Aaron's record; a shape match against the scans (`cv2.matchShapes`) agrees
  in 26 of 30. The 4 that differ are stills 7 and 8, where it swaps two leaves; the record gives
  the smaller errors there, so the record is used.
- Against the validation bands (session `20261014T111253582634`, p95 of |tag area error| per
  slot, 1.26% to 2.55%, nothing corrected): blue trays 8 of 27 within the band, 22 of 27 when the
  range between the before and after scans is allowed for; black sheet 5 of 11 (top) and 5 of 11
  (underside), 9 and 10 of 11 with that range. A band holds 95% of tag readings, but the known
  area's uncertainty (4.6% to 7.5% shrink between scans) is larger than the bands, so this does
  not settle whether the bands cover leaves. The 5 blue readings outside even the scan range:
  L001 in still 2, L002 in stills 4, 8 and 10, L003 in still 5.

**Observations, not measured causes.** The same leaves read about 2.5% small on blue and about
2.5% to 3% large on black, a gap of about 5 to 5.5 points. The 3 to 10 mm lift of the black sheet
explains about 0.4 to 1.5 of them; the rest is not explained (one possibility: how edge pixels,
part leaf and part background, pass the green test on each background). L002 reads -1.0% to -5.8% in stills 1 to 6 and -4.3% to -9.1% later,
which fits a leaf curling as it dries (the scanner glass flattens it, the tray does not). Pale
midribs fail the green test in scans and stills alike. A first run cut the black sheet at the
end slots; fixed before the results above.

**Proof of concept: what it tells us (Aaron, 2026-10-15: a proof of concept test, not to be run
to ground).**
1. The whole chain works on real leaves: photo, green threshold, pixels to mm², comparison with a
   known area, end to end on 32 stills with no failures.
2. The answer is in the right range: flat leaves read within a few percent of their scanned area
   (2.5% small on average), across all 12 slots.
3. The round 1 thresholds carry over from the plastic benchmark to real leaves unchanged. What
   breaks them is the setup, not the threshold: leaves that touch merge, a leaf next to another
   green object loses area, pale midribs are missed.
4. What lies under the leaf matters: the same leaves read about 5 points higher on the black
   sheet (used only to lay them flat, 3 to 10 mm above the tray) than on the blue trays.
   Experiments use blue trays only, so the blue result (about 2.5% small) is the one that applies.

In one sentence: leaf area from this rig is workable, and the open questions are about the setup
(touching leaves, what lies under them), not the camera.

**Covers / does not cover.** 3 leaves of one plant, flat or nearly flat at tray-top height, one
calibration and lens position, about 10 minutes of photos. Not leaves standing above the tray,
not other plants, not overlapping leaves. The true error lies between the "against before" and
"against after" figures, since the shrinking between scans is not measured.

![Three leaves on grey board, measured area shaded and outlined](figures/15.5b/leaves-115925.jpg)

*Figure 15.5b-a. Still `115925_456242`: 3 real leaves on grey board on a tray, the area the rig measured shaded magenta and outlined in cyan; the label gives the value printed by the analysis (22338) and +1.8% against the leaves' scanned area. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/leaves/overlays/14_115925_456242.jpg`, scaled down.*

### 15.5c Tray splitting and tray ID (issue #164, method written 2026-10-15, before the analysis)

**Label: development check.** Trays found and matched to tags, with no true area. The tray
measurements in the first table are reference measurements and carry no label (section 12).

The tray facts used here (size, configurations, tag positions, layout rules) are collected in
`reference/trays.md`.

Answers the open item in 15.4, "trays separated and matched to a tag: how many of 12, per still",
which nothing had measured. Reads the 15 October stills only; nothing is photographed and nothing
is written into the experiment folder or `rig.db`. Record in `experiments/round1-trays/`
(`NOTES.md`, `results.csv`); overlay pictures in `~/scratch/round1-trays/`, not in the repo.

**Tray measurements (Aaron, 2026-10-15, one tray).** Number of readings per value not recorded.

| What | Value | Instrument |
|---|---|---|
| Outside size, lip included, east-west (short side, tray in portrait) | 305.0 mm | tape measure |
| Outside size, lip included, north-south (long side) | 366.0 mm | tape measure |
| Height of the grid surface (cell openings) above the gray table | 99.89 mm | tape measure |
| Height of the top of the lip above the gray table | 104.78 mm | tape measure |
| Cell opening, both directions | 59.5 mm | callipers |
| Wall between cells | 10.1 to 10.3 mm | callipers |
| Outer grid wall at the lip, on the edges running north-south (west, east) | 13 mm | callipers |
| Outer grid wall at the lip, on the edges running east-west (north, south) | 11 mm | callipers |

Cells are not all the same size and the wall width varies a little (Aaron). Derived, not
measured: cell centres about 69.7 mm apart (59.5 + 10.2); the grid sums to 294.6 mm east-west and
360.3 mm north-south, so the lip reaches about 5.2 mm beyond the grid on each side east-west and
2.9 mm north-south. The tape measure is the weakest of the two instruments, so the outside size is
checked against the photos (method B) and the difference is reported, not used to correct it.
The lip is 4.89 mm above the grid surface; at 0.145% of area per mm (section 4) the lip outline
reads about 0.35% larger in length, about 1 mm on 305 mm. The calibration's scale field
(`20261014T111147292361`) gives 4.83 to 4.89 px/mm across the frame, so a tray is about
1,480 x 1,780 px at full resolution and 185 x 220 px on the 1/8 decode used for finding shapes,
where one pixel is about 1.65 mm. The lip's 1 mm is below that.

**Tray layout (Aaron, 2026-10-15).** A tray has columns A to D and rows 1 to 5; seen from above in
portrait, A1 is the south-west corner. The 30 mm tray tag sits in cell A1. Six trays also carry a
20 mm tag on the tray edge (pairs in 15.3a). With 12 trays, trays are always portrait in two rows,
North 1 to 6 and South 1 to 6, at 0 or 180 degrees, so A1 is at the south-west or the north-east
corner. Researchers will not reliably leave gaps between trays.

**Data.** Experiment `2026-10-15_44a9e96e`, steps from `experiments/round1/session-2026-10-15.csv`.
The calibration and lens position of each still are read from `rig.db` (read only) and recorded
with the results.

- **Gaps, 33 stills:** steps 1 (10), 2 (4), 3 (3), R2-1 (10), R2-2 (3), R2-3 (3). R2-3 has the trays
  "fairly well split, not perfect", which Aaron calls typical of what the scientists do.
- **Touching, 143 stills:** steps 5 (2), 4 (3), 6 (12), R2-4 (3), R3 (123). Steps 4 and 6 were taken
  after step 5 with the trays left pushed together; the record file titles do not say so.

The sort was made by eye from reduced copies, one still per step, and confirmed by Aaron for R2-3.

**Tag detection.** The 36h11 detector with the 20 mm setting C from #156 (finer bit sampling,
171 of 171 20 mm sightings against 121 of 171), inside the experiment script only. Tray IDs are
0 to 299; other IDs are ignored. A tag's rotation comes from its corner order.

**Methods, simplest first.** Each runs on the gap set first, then on the touching set.

- **A. Tag only.** Each tray tag's centre is put on a slot with the slot boxes of the still's
  calibration (`certainty_map.sheets_by_slot`, which refuses a tag more than half a slot spacing
  from a slot centre). No outline. This is the reference for slots.
- **B. Blue threshold.** Blue pixels on a 1/8 decode, shapes found as connected regions, each fitted
  with a rotated rectangle and linked to the tray tags whose centres fall inside it. On the gap
  set, the fitted size through the scale field at the shape's centre is the photo measurement of
  the tray's outside size.
- **C. Tag placement.** From the 30 mm tag's centre and rotation, place cell A1 and from it the
  whole outside outline (305.0 x 366.0 mm, grid position from the measurements above), converted to pixels
  with the scale field at the tag. Assumes every 30 mm tag is stuck on the same way relative to its
  tray; step 2 (every tray turned 180 degrees in its slot) tests that assumption.
- **D. Splitting.** Shapes from B that hold more than one tray, split along the borders that C
  predicts between them, with the tags inside each shape.
- **E. Edge refinement.** Only if D fails: the tray edges searched at full resolution in a narrow
  band around the edges C predicts. At the 1/8 decode the seam between two touching trays is about
  one pixel wide.

**What is recorded, per method and per still.**

- Trays found as separate shapes, of the trays in the still.
- Shapes holding exactly one tray: one 30 mm tag, or one 30 mm and 20 mm pair from the same tray
  (pairs from 15.3a). A shape with tags of two trays, or a tray split over two shapes, is a failure.
- Slot of each tray, against method A, and against the known moves of steps 2, 3, 4, R2-2 and R2-3.
- Outline corners: spread across the repeated stills of one layout (step 1: 10, R2-1: 10, R3: 123),
  in mm through the scale field.
- B only: fitted outside size against the tape measure.

**Decision rule (proposed, a decision not a measurement; for Aaron to accept before the analysis).**
A method *works* on a set when, in every still of that set, every tray is one shape holding
exactly one tray, and every slot agrees with method A. Anything less is recorded with the count of
stills and trays that failed, and the method is not dropped for it. No threshold is set for the
corner spread in round 1: it is recorded, not judged.

**Decision rule accepted** (Aaron, 2026-10-15, before the analysis). The rule above is used to
count. Whether a method that is right most of the time (for example 80% to 95% of trays) is
good enough is decided after the results of the methods are seen, not now.

**Changes to the method, made before the first count (2026-10-15).**

- Method A uses the nearest slot centre, not `certainty_map.sheets_by_slot`. The slot centres are
  the calibration sheets' centres, and a tray tag in cell A1 lies about 170 mm or more from the
  middle of its tray, more than the half slot spacing (about 152 mm) that `sheets_by_slot` allows,
  so it would refuse every tray tag. The distance to the nearest and to the second-nearest slot
  centre is recorded.
- A tag belongs to a shape when its centre is inside the shape or within 15 mm of it (decision):
  the 30 mm and 20 mm paper tags extend past the tray corner (15.2), so their centres can lie
  outside the blue.
- Blue threshold (decision, from one probe still `075756_789328`): OpenCV hue 100 to 118,
  saturation at least 100, value at least 50, on the 1/8 decode; a 3 px opening; holes filled;
  shapes smaller than a quarter of one tray dropped. Method B's slot is the slot centre nearest
  the shape's centre, so it can be checked against method A.
- A shape is one tray only when its area is 0.85 to 1.15 trays (decision) and it holds the tags of
  one tray. A shape larger than that is several trays even when only one tray's tag is linked to
  it. (A first count judged by tags alone and counted two- and three-tray shapes with one tag as
  found, 84 of 396; replaced before the result was reported.)

**Result, methods A and B on the gap set (2026-10-15, 33 stills).** Script
`experiments/round1-trays/trays.py`, per still `results-gaps.csv`, per shape `shapes-gaps.csv`,
overlays in `~/scratch/round1-trays/gaps/`. Every still: calibration `20261014T111147292361`,
validation `20261014T111253582634`, lens 6.05. All 12 A1 tags were found in all 33 stills.

| | Result |
|---|---|
| A: each tray on its own slot | 6 of 33 stills |
| A: distance from tag to nearest slot centre, largest per still | 238.6 to 278.6 mm |
| A: nearest against second-nearest slot, smallest margin per still | 1.3 to 17.8 mm |
| B: stills passing the rule | 0 of 33 |
| B: trays that are one shape of one tray's size, holding only their own tags | 40 of 396 (10%), 1 or 2 per still |
| B: one-tray shapes with no tray tag linked | 26 |
| B: trays split over two shapes | 0 |
| B: shapes by size in trays (from area) | 66 of one tray, 76 of two, 46 of three, 10 of four |
| B: single-tray shapes, east-west | mean 306.0 mm, SD 1.4, 304.0 to 308.3 (tape 305.0) |
| B: single-tray shapes, north-south | mean 373.6 mm, SD 1.3, 371.4 to 376.6 (tape 366.0) |

The single-tray shapes are 66 sightings of 14 tray positions, so the SD is mostly repeat
sightings, not 66 independent trays.

**What this shows.**

- **Method A cannot be the reference for slots.** The tag sits at a tray corner, and the slot
  centres come from wherever the calibration sheets lay, so the nearest slot centre is often a
  neighbour: two trays named the same slot in 27 of 33 stills. Rule 3 (slot agrees with method A)
  needs a different reference.
- **In the gap set the trays still touch in places.** Lips touch or nearly touch between
  neighbours (for example North 1 and North 2, South 1 to 3 in step 1), and one touch merges two
  shapes. Thresholding alone does not separate trays as the scientists place them.
- **Where a tray stands clear, the blue outline is repeatable to about 1.4 mm** and matches the
  tape measure east-west (306.0 against 305.0 mm). North-south it reads 7.6 mm (2%) larger than
  the tape measure; not explained, recorded.
- **Some trays carry no tag inside their shape.** Paper tags that lie more than 15 mm from the
  blue (for example tag 3 in step 1) leave their tray as "no tray".

What it does not cover: the touching set, and methods C to E.

**Method F, added 2026-10-15 after A and B: FastSAM on the Hailo-8 (Aaron asked for a Hailo model).**
No precompiled Hailo-8 model has a tray class (research 2026-10-15); FastSAM outlines any object
without class names. `fast_sam_s.hef`, Hailo Model Zoo v2.17.0 for Hailo-8 (the release for
HailoRT 4.23), downloaded to `~/scratch/round1-trays/hailo/`, SHA-256
`361cb280a2be5d2b9b12a65848b2d288e0b0a37db03a77d0490c5f307fbfcd9a`. `hailortcli parse-hef`: one
input 640 x 640 x 3, and the YOLOv8 instance segmentation outputs: on 80, 40 and 20 cell grids a box
(4 x 16 distance bins), a score and 32 mask coefficients; 32 base masks of 160 x 160. Decoded in
`experiments/round1-trays/fastsam.py`; no Hailo decoding code is used.

- Crops: from the A1 tags, each row is cut into 3 tiles of 2 neighbouring trays, reaching 0.75 of a
  tray past the outer tags on every side (a tag is at the south-west or north-east corner), padded
  to a square and resized to 640 x 640: about 1 px per mm.
- Decisions: score at least 0.25 and duplicates removed above 0.7 overlap (FastSAM's usual
  defaults); a mask is a tray when it is 0.8 to 1.2 trays in area, fills at least 0.85 of its
  rotated rectangle, and its north-south over east-west extent is 366/305 within 15%; tags link
  to it as in method B (inside or within 15 mm).

**First result, 2 stills (2026-10-15).** Record `fastsam-masks.csv`, overlays in
`~/scratch/round1-trays/fastsam/`. Each tile gives 108 to 352 masks, mostly cells and parts of the
background; the tray-shaped ones are kept.

| Still | Tray-shaped masks | Linked to one tray | No tag linked |
|---|---|---|---|
| R2-4 `092731_168752` (touching) | 11 of 12 (none for tray 4) | 6 (trays 3, 5, 6, 7, 8, 11) | 5 |
| Step 1 `075756_789328` (gaps) | 12 of 12 | 11 | 1 (tray 10) |

- **FastSAM separates touching trays** where thresholding cannot: in R2-4, South 3 and South 4
  touch and come out as two masks of 307 x 372 and 307 x 375 mm.
- **The failures are tag linking, not outlines.** Every tray whose tag is the green 30 mm tag
  inside cell A1 links. The paper tags (1, 2, 9, 10, 12) stick out past the tray corner, more than
  15 mm from the mask when the trays are pushed together.
- Tray-shaped masks measure 272 to 324 mm east-west and 328 to 386 mm north-south across both
  stills; some are cut by the tile edge. Not yet compared with B or the tape measure per tray.

Two stills only; not a count against the decision rule.

**Method F with tag linking, 20 stills (2026-10-15).** Changes before the run (decisions): tray
masks from all 6 tiles of a still are pooled, and masks whose centres lie within 100 mm are one
tray (the best filled stays). Each tray tag links to the nearest tray mask (distance to its
outline, 0 inside) within 60 mm, unless the second-nearest is less than 20 mm further (then it is
left ambiguous). Record `fastsam-small20.csv` (per still, with stage times) and
`fastsam-small20-masks.csv`; whole-still overlays in `~/scratch/round1-trays/fastsam-stills/`.
Stills: touching, steps 5 (2), 4 (3), R2-4 (3), 6 (2); gaps, steps 1 (2), 2 (2), 3 (2), R2-1 (1),
R2-2 (2), R2-3 (1).

| Set | Stills | Trays one mask, own tags only | Trays with no tray mask | Masks with tags of 2 or more trays | Stills 12 of 12 |
|---|---|---|---|---|---|
| Touching | 10 | 59 of 120 (49%) | 29 | 14 | 0 |
| Gaps | 10 | 89 of 120 (74%) | 25 | 3 | 2 |

Per still the count ranges from 2 of 12 (step 6) to 12 of 12 (step 1); no tag was left ambiguous,
and no tray mask was left without a tag. Against method B on the gap set (40 of 396, 10%), F finds
far more trays, including touching ones.

- **The limit now is that FastSAM does not give a whole-tray mask for every tray**: 29 and 25 trays
  had none. In step 6 (`082328_270773`), 5 of 12 trays have no mask.
- **The "several trays" masks are mostly undersized masks** (for example 310 x 328 and
  283 x 322 mm against 305 x 366) that pass the 0.8 tray area limit and then take a neighbour's
  tag, because the neighbour has no mask of its own.
- Not yet looked at: why the missing masks are missing (score below 0.25, removed as duplicates of
  a larger mask, or failing the fill and shape tests), and whether overlapping or single-tray tiles
  fill them in.

**Time per still** (Raspberry Pi 5, Hailo-8, mean of the 20; 9 with tag detection, 11 with tags
read from the cache):

| Stage | Mean |
|---|---|
| Read the 64 MP JPEG | 0.37 s |
| Tag detection, full resolution, setting C | 4.54 s |
| FastSAM on the Hailo-8, 6 tiles | 0.16 s (about 27 ms per tile) |
| Decoding the masks and choosing the trays (Python, CPU) | 4.1 s |
| **Total per still, with tag detection** | **9.2 s** |
| Total per still, tags cached | 4.6 s |

The Hailo-8 is 2% of the time. Mask decoding builds a full 640 x 640 mask for each of the 108 to
352 candidates per tile; most are cells and are thrown away.

**Why trays had no mask (2026-10-15, `diagnose.py`, record `diagnose-fastsam-small20.csv`).** For
each of the 54 trays without a tray mask in the 20-still run, every raw FastSAM candidate box of
about tray size (250 to 360 mm east-west, 300 to 430 mm north-south; decision for the diagnosis)
within 60 mm of the tray's tag was followed through the stages, and the furthest stage reached is counted.

| Furthest stage | Trays | Touching | Gaps |
|---|---|---|---|
| Cut by the tile edge (FastSAM saw only part of the tray) | 27 | 17 | 10 |
| Score below 0.25 | 14 | 8 | 6 |
| Removed as a duplicate of an overlapping box | 6 | 1 | 5 |
| No tray-sized box proposed | 5 | 2 | 3 |
| Mask failed the shape test | 2 | 1 | 1 |

The tiles were the main cause, a fault in the crop design: a tag sits at a tray corner, so the tray
reaches a whole tray past its tag, and the crops reached only 0.75 of a tray past the outer tags.

**Two crop designs on the same 20 stills (2026-10-15).** Both with masks built only for candidate
boxes of about tray size (230 to 400 mm east-west, 280 to 460 mm north-south; decision), which left
the counts unchanged and cut the decoding time.

- **Tag tiles, margin 1.15:** as before, 2 trays per tile, reaching 1.15 trays past the outer tags
  (decision). Record `fastsam-small20-m1.15.csv`, overlays `~/scratch/round1-trays/fastsam-stills-m1.15/`.
- **Overlapping grid:** 3000 px square tiles every 1000 px over the full width and the rows between
  the calibration's corner tags, 32 tiles per still; any tray smaller than 2000 px (a tray is about
  1780 px north-south) lies wholly in one tile (unit tested). Uses no tray tag position. Record
  `fastsam-small20-grid.csv`, overlays `~/scratch/round1-trays/fastsam-stills-grid/`.

| Crops | Touching: trays right | Gaps: trays right | Stills 12 of 12 (touching, gaps) | Time per still, with tag detection |
|---|---|---|---|---|
| Tag tiles, margin 0.75 (first run) | 59 of 120 (49%) | 89 of 120 (74%) | 0, 2 | 9.2 s |
| Tag tiles, margin 1.15 | 108 of 120 (90%) | 120 of 120 (100%) | 5, 10 | 5.8 s |
| Overlapping grid | 104 of 120 (87%) | 114 of 120 (95%) | 2, 5 | 8.1 s |

Times: mean of the 20 stills without tag detection (tag tiles 1.27 s, of which Hailo 0.16 s;
grid 3.56 s, of which Hailo 0.87 s), plus the mean full-resolution tag detection of 4.54 s
measured on 9 stills in the first run. The tags must be detected in any case, to name the trays.

Twenty stills, not the full sets; not yet a count against the decision rule.

**Fallback around failed trays (2026-10-15, built at Aaron's request).** After the first pass (tag
tiles, margin 1.15), every A1 tag whose tray is not one mask holding only its own tags gets a
second search; masks holding several trays are dropped first. Decisions:

- The trays already found are painted grey (with a 5 mm border) so their masks cannot be found
  again or take a neighbour's tag.
- Around the failed tag, the tray must lie within 1.15 trays in every direction. Windows of 2600 px
  (about 1.2 px per mm at 640) are spaced so a tray with its lip (1650 x 1950 px) lies wholly in at
  least one window (unit tested): 8 windows when nothing is cut by the frame edge.
- Score cut-off 0.05 in the windows instead of 0.25; the same tray tests as the first pass.
- The tray-shaped mask nearest the tag (within 60 mm) is taken. Then all tags are linked again over
  the final set: right first-pass trays, fallback trays, and first-pass masks with no tag that are
  not one of those.

Record `fastsam-small20-m1.15-fb.csv` and `-masks.csv` (column `source`: first or fallback),
overlays `~/scratch/round1-trays/fastsam-stills-m1.15-fb/` (fallback trays drawn thicker and
labelled "(fallback)").

| Same 20 stills | Touching: trays right | Gaps: trays right | Stills 12 of 12 | Time per still, tags cached |
|---|---|---|---|---|
| First pass only | 108 of 120 (90%) | 120 of 120 | 15 of 20 | 1.27 s |
| With the fallback | **120 of 120** | **120 of 120** | **20 of 20** | 1.60 s (fallback 1.38 s mean, 2.22 s at most, on the 5 stills that needed it) |

12 trays went to the fallback (on 5 stills) and all 12 were found, in 74 windows. Every pick scored
at least 0.365, so the windows and the grey-out found them, not the lower cut-off. Add about 4.5 s
per still for tag detection.

**"Right" means the tray tag links to exactly one tray-shaped mask; the outline itself is rougher.**
Checked by eye on `081433_159359` (4 fallback trays): each fallback mask is on the right tray, but
some run into the aisle or the rail below.

| Masks | Number | East-west, mean (SD), range | North-south, mean (SD), range |
|---|---|---|---|
| First pass | 228 | 306.5 mm (10.8), 273 to 328 | 376.3 mm (5.4), 366 to 409 |
| Fallback | 12 | 311.1 mm (15.2), 287 to 342 | 391.4 mm (13.7), 372 to 411 |
| Method B, stand-alone trays (gap set) | 66 | 306.0 mm (1.4) | 373.6 mm (1.3) |
| Tape measure | | 305.0 mm | 366.0 mm |

So FastSAM names the trays, but its outlines vary about 8 times more than the blue threshold's
where a tray stands clear. Whether the outline is good enough depends on what it is used for
(tray identity and slot only, or the region in which canopy area is counted); not decided.

Twenty stills, not the full sets; not yet a count against the decision rule.

**Full run: all 176 stills against the decision rule (2026-10-15).** Tag tiles at margin 1.15 with
the fallback, the method above unchanged. Record `fastsam-full176.csv`, `fastsam-full176-masks.csv`,
per still against the rule `summary-full176.csv` (script `summarise.py`), overlays
`~/scratch/round1-trays/fastsam-stills-m1.15-fb/`. Every still: calibration
`20261014T111147292361`, validation `20261014T111253582634`, lens 6.05; all 12 A1 tags found in
every still. **Rule 3 uses a provisional slot reference**, row and order (a tray's mask centre and
its A1 tag centre must give the same row, North or South, and the same place 1 to 6 from the west),
not yet chosen by Aaron.

| Set | Stills | Stills passing all 3 rules | Trays right | First pass alone | Fallback: found / needed |
|---|---|---|---|---|---|
| Gaps (steps 1, 2, 3, R2-1, R2-2, R2-3) | 33 | **33 (100%)** | 396 of 396 | 396 | 0 / 0 |
| Touching, steps 5, 4, 6, R2-4 | 20 | **20 (100%)** | 240 of 240 | 228 | 12 / 12 |
| Touching, R3 (one hour, nothing moved) | 123 | **110 (89%)** | 1449 of 1476 (98.2%) | 1363 | 99 / 113 |
| All | 176 | 163 (93%) | 2085 of 2112 (98.7%) | 1987 | 111 / 125 |

In every failing still, rule 2 failed (one mask holds the tags of two trays) and rule 3 failed with
it, since a merged mask leaves fewer than 12 trays to number; rule 1 failed in 1 still. The 13
failing stills are all in R3, so the same layout passes in 110 stills and fails in 13: the result
for one layout is not fully repeatable from one still to the next.

**What fails.** 12 of the 13 failures are the same: the tray on North 3 carries the benchmark,
FastSAM gives it no tray mask in the first pass or the fallback, and its tag 4 sits at its
south-west corner on the seam with North 2, within 60 mm of North 2's mask, so it links there
(seen on `101419_730536`). The 13th is tags 5 and 9 on one first-pass mask (`101019_729462`).
*Added 2026-10-16:* tracking (15.5d) finds 7 more trays counted right here whose fallback mask
lies 52 to 225 mm from the tray; counted as wrong, 2078 of 2112 trays and 159 of 176 stills.
The fallback found 111 of the 125 trays sent to it.

- So the trays that remain hard are trays with something large on them (the benchmark covers part
  of the tray's top; not measured how much), next to a neighbour, with the tag on the shared edge.
- The 60 mm link distance lets a tag on a seam link to the neighbour when its own tray has no mask.
  Not changed here; options for the next round: green tags inside cell A1 must lie inside their
  mask, or a tag left over after linking marks its neighbour's mask as doubtful instead of merged.
- A tag was left ambiguous (two masks within 20 mm of each other) 24 times over the 176 stills:
  tag 15 16 times, 17 4 times, 16 3 times (20 mm edge tags of round 2) and tag 3 (the A1 tag of
  its tray) once. Not checked which of these cost a tray.

**Time per still** (Raspberry Pi 5, Hailo-8): 5.76 s with full-resolution tag detection (mean of
133 stills detected in this run), 1.37 s with the tags read from the cache (43 stills).

Round 1 bar: recorded, not judged. Whether 89% to 100% of stills, or 98.7% of trays, is good
enough is decided by Aaron now that the results are in (decision rule, above).

**Success rate: not decided (Aaron, 2026-10-16).** No pass rate is fixed after the full run. Aaron
first wants to see how tray tracking across the photos of an experiment performs (15.5d), then
judge how good or bad the result is.

**20 mm edge tags against their 30 mm partner (2026-10-16, issue #192).** **Label: development
check.** Tags linked to trays, with no true area. **Written after the analysis was run, not
before:** a check asked for by Aaron on the records of the full run above, so no decision rule was
set in advance and none is applied.

*Question.* The final tray tags are 20 mm and sit on the tray's outside edge (15.3a). In the full
run above a tray's ID came from its 30 mm tag in cell A1. Does the 20 mm edge tag on the same tray
land on that same tray?

*Method.* No photo decoded and nothing run again. For every round 2 still (R2-1 to R2-4, 19) and
every one-hour-run still (R3, 123), each of the 6 edge tags (pairs of 15.3a: 0:4, 14:5, 16:6, 17:7,
13:8, 15:11, edge : A1) is classed from the full run's mask record (`fastsam-full176-masks.csv`,
tag IDs inside each mask) and its cached tag detections (setting C): right tray (the edge tag is in
one mask, a one-tray mask holding its A1 partner and no other tag); right tray but merged (in the
partner's mask, which also holds another tray's tag); linked to no tray (on no mask, which is what
the linking does when the tag is within 20 mm of two masks: ambiguous); wrong tray (in a mask
without its partner); not read. Script `experiments/round1-trays/edge_tag_check.py`, one row per
sighting in `edge-tags.csv`.

*Result.*

| Outcome | Round 2 (19 stills) | One hour (123 stills) | All |
|---|---|---|---|
| Right tray | 113 of 114 | 691 of 738 | **804 of 852 (94.4%)** |
| Right tray, outline merged with a neighbour | 0 | 25 | 25 (2.9%) |
| Linked to no tray (ambiguous) | 1 | 22 | 23 (2.7%): tag 15 16 times, 17 4, 16 3 |
| Wrong tray | 0 | 0 | **0** |
| Not read | 0 | 0 | 0 |

The merged cases are tags 14 and 0, on the trays of the known one-hour failures above (the tray
carrying the benchmark, and tags 5 and 9 on one mask).

*What it shows.* On these stills a 20 mm edge tag never named the wrong tray. About 1 sighting in 37
named no tray: an edge tag sits on the gap between two trays, so the 20 mm ambiguity test of the
linking leaves it undecided. *What it does not show.* Trays named by the 20 mm tag alone (identity
still came from the A1 tags; this checks where the edge tags land); 3D-printed tags (issue #70); trays
with plants; more than one day and one layout family. The edge tags here are paper. Cached tag
detections: `~/scratch/round1-trays/tags/` (not in the repository); they differ from the rig's own
grey conversion in 3 of 53 stills compared (tag 5 twice and the offcut tag 29 once found only in the
cache).

![FastSAM outlines, trays touching, 12 of 12 placed](figures/15.5c/fastsam-touching-12-of-12.jpg)

*Figure 15.5c-a. Still `092731_168752` (R2-4, trays touching): FastSAM tray outlines (green) with each tray ID and outline size in mm, 12 of 12 trays OK (11 on the first pass, tray 3 by the fallback). Copied into `docs/figures/` on 2026-10-23 from `~/scratch/194-tray-view-evidence/overlays/2-touching_R2-4_092731_168752.jpg`.*

![FastSAM outlines with trays 4 and 5 merged](figures/15.5c/fastsam-trays-4-5-merged.jpg)

*Figure 15.5c-b. Still `101419_730536`: the typical failure, trays 4 and 5 in one outline (red, MERGED), 10 of 12 OK. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/194-tray-view-evidence/overlays/3-failure-merged_R3_101419_730536.jpg`.*

### 15.5d Tray tracking over time (issue #171, planned under #164, method written 2026-10-16, before the analysis)

**Question.** Followed through the 15 October stills in time order, does the tray splitting of
15.5c (FastSAM, tag tiles at margin 1.15, fallback) report each tray's position and the moves that
were made, and no others? And how much do two patches for missed trays add?

**Data.** The 176 stills of the full run in 15.5c, ordered by `taken_at` (UTC) from `rig.db`;
results already in `experiments/round1-trays/fastsam-full176.csv` and `-masks.csv`, tags in the
scratch cache. No new Hailo run, no new photos. Script `experiments/round1-trays/track.py` (to be
written), record `track-full176.csv`, plots and overlays in `~/scratch/round1-trays/track/`.

**Known moves** (from `experiments/round1/session-2026-10-15.csv` and 15.3 to 15.3d), the
reference the tracker is checked against:

| Between | What moved |
|---|---|
| step 1 to 2 | every tray turned 180 degrees in its slot (position about the same, tag heading flips) |
| step 2 to 3 | North and South rows swapped |
| step 3 to 5 | trays pushed together (step 5 was taken before step 4) |
| step 5 to 4 | trays swapped within rows, still pushed together |
| step 4 to 6, within 6 | only the benchmark moves, one slot per still; no tray moves |
| step 6 to R2-1 | trays re-tagged (20 mm tags added), layout reset with gaps |
| R2-1 to R2-2 | rows swapped |
| R2-2 to R2-3 | trays swapped within rows |
| R2-3 to R2-4 | trays pushed together |
| R2-4 to R3, within R3 | nothing moved |

**Measures.**

- Position of each tray in each still: its mask centre, in mm on the table through the scale
  field. A *move* is a change of more than 50 mm in centre or a flip of the tag heading between
  two consecutive stills (decision).
- Moves found against the known moves: per step boundary, trays reported as moved and not moved;
  moves reported inside a step where nothing moved (false moves), and known moves missed.
- Position spread of each tray inside a step where nothing moved (step 1, R2-1, R3), in mm.
- Trays right per still (the rule of 15.5c) before and after each patch, counted separately.

**Patches (each labelled in the record and counted apart from measured trays; never shown as
measured).**

1. **Elimination:** in a still with exactly one A1 tag not linked to a tray and exactly one
   tray-shaped mask with no tag, that mask is given that tray, labelled "inferred by elimination".
2. **Two tags on one mask:** when a mask holds the tags of two trays and one of them lies inside
   it while the other lies outside, the outside tag is unlinked and its tray sent to patch 1 or 3,
   labelled "tag moved to unresolved". (This is the failure in 12 of the 13 failing R3 stills.)
3. **Filled from neighbouring stills:** a tray missing or wrong in a still is given its position
   from the stills before and after, labelled "filled from neighbours", only when all hold:
   - the gap is at most 3 consecutive stills (decision);
   - the positions just before and just after agree within 20 mm and the same tag heading
     (decision);
   - no other tray's mask covers that position in the gap stills;
   - the gap is not at the start or end of the sequence and does not cross a step boundary
     (so a move or a removal is never filled over).

**Results reported.** Raw, after patch 1 and 2, after patch 3: trays right of 2112 and stills
passing of 176, for gaps and touching; the number of trays patched by each kind; false and missed
moves. A timeline per tray (position against time, steps marked) as a picture in scratch.

**What it does not cover.** Trays removed from the chamber or added during a sequence (none on
15 October), any angle other than 0 and 180 degrees, fewer than 12 trays, pots or plants in the
wells. Round 1 bar: recorded, then judged by Aaron.

**Amendments (2026-10-16, issue #171, written before the first run of `track.py`).** Found while
reading the saved results. Each changes how a measure above is taken, not what is decided.

- *Mask outline.* The full run kept each mask's centre and its east-west and north-south extent,
  not its outline, and a new Hailo run is out of scope. Patch 2's "inside" therefore means inside
  the mask's axis-aligned box widened by 15 mm (the tag tolerance of 15.5b, as paper tags extend
  past the tray lip). Trays sit at 0 or 180 degrees, so the box is close to the outline.
- *Millimetres.* The calibration gives a local scale (pixels per mm at a point), not a table
  frame in mm. A distance between two positions is the pixel distance divided by the scale at
  their midpoint. Timeline positions and the spread figures are pixels divided by the scale at
  the image centre, good to a few percent; every 50 mm test uses the local scale.
- *Reference per tray.* The step table above says what moved at each boundary, not which tray.
  Each tray's own reference is its A1 tag: moved when the tag centre shifts more than 50 mm, or
  when its heading changes by more than 90 degrees. The tag result is checked against the step
  table; where the two disagree it is reported, not adjusted.
- *Heading apart from position.* The heading comes only from the tag, so a turn found by heading
  says nothing about the masks. Mask-centre moves (more than 50 mm) and heading flips are counted
  and reported separately. In a 180 degree turn the tag crosses the tray (corner to corner) while
  the tray centre stays, so a turn is a tag move but not a mask move.
- *Positions counted.* A tray in a mask holding two trays has no measured position. Patched and
  filled positions are never used in the position spread.
- *Twelfth tray.* All 176 stills hold 12 A1 tags, so patch 1 never meets a tray whose tag was not
  found.

**Results, first slice (2026-10-16): raw tracking, patches 1 and 2.**
`experiments/round1-trays/track.py` on the 176 stills in time order, record
`track-full176.csv` (one row per tray per still) and `track-full176-moves.csv` (one row per tray
per pair of consecutive stills), timeline `~/scratch/round1-trays/track/timeline-full176.png`.
The raw count reproduces 15.5c: 2085 of 2112 trays right, 163 of 176 stills passing.

| | Trays right, of 2112 | Stills passing, of 176 |
|---|---|---|
| Raw (15.5c) | 2085 | 163 |
| After patches 1 and 2 | 2098 (13 kept by patch 2) | 163 |

(Both rows count by the 15.5c rule; the final table below counts the off positions as wrong.)

- *Patch 2* fired in all 13 failing stills, not the 12 expected: in the 12 benchmark stills it
  kept tray 5 (North 2) and sent tray 4 (North 3, under the benchmark) to unresolved; in
  `101019_729462` it kept tray 9 and sent tray 5 to unresolved. No still passes after it, since
  the unresolved tray has no position.
- *Patch 1* never fired: no failing still held a tray-shaped mask without a tag.

Moves between consecutive stills, mask centre against the A1 tag reference (trays):

| Pair | Pairs of stills | Tag turned | Move found | Missed | False | Still, agreed | Not judged |
|---|---|---|---|---|---|---|---|
| 1 to 2 (turned 180) | 1 | 12 | 0 | 0 | 0 | 0 | 12 |
| 2 to 3 (rows swapped) | 1 | 0 | 12 | 0 | 0 | 0 | 0 |
| 3 to 5 (pushed together) | 1 | 0 | 0 | 1 | 0 | 11 | 0 |
| 5 to 4 (swapped in rows) | 1 | 0 | 12 | 0 | 0 | 0 | 0 |
| 4 to 6 | 1 | 0 | 0 | 0 | 0 | 12 | 0 |
| 6 to R2-1 (re-tagged, reset) | 1 | 2 | 0 | 0 | 0 | 10 | 2 |
| R2-1 to R2-2 (rows swapped) | 1 | 0 | 12 | 0 | 0 | 0 | 0 |
| R2-2 to R2-3 (swapped in rows) | 1 | 0 | 12 | 0 | 0 | 0 | 0 |
| R2-3 to R2-4 (pushed together) | 1 | 0 | 1 | 1 | 0 | 10 | 0 |
| R2-4 to R3 | 1 | 0 | 0 | 0 | 0 | 12 | 0 |
| Within steps 1 to R2-4 | 43 | 0 | 0 | 0 | 0 | 516 | 0 |
| Within R3 (one hour) | 122 | 0 | 0 | 0 | 11 | 1401 | 52 |

- Every swap of rows or of trays within rows is found, 48 of 48, with no false move outside R3.
  This is not independent evidence of tracking: a mask gets its tray from the tag linked to it
  within 60 mm, so a mask follows its tag through a swap almost by construction. The independent
  signals are the false moves and the position spread below.
- The 2 missed moves are pushes near the 50 mm line: tag 59.9 mm and mask 49.5 mm (tray 9, 3 to
  5); tag 58.4 mm and mask 42.3 mm (tray 10, R2-3 to R2-4). Pushing the trays together moved most
  of them less than 50 mm, so the step table's "pushed together" is not a move by the 50 mm rule.
- At the 180 degree turns the mask centre moved at most 30.5 mm (14 trays), as expected for a
  turn in place. Two trays' tags turned between step 6 and R2-1, when the trays were re-tagged.
- The 11 false moves in R3 come from 7 measured positions far from the tray's median position in
  R3, all of them fallback masks (15.5c, score floor 0.05): tray 5 in `100634_758061`,
  `101034_733642`, `101904_723909` and `102904_742544`, 218 to 225 mm off; tray 4 in
  `100634_758061`, `101904_723909` and `102904_742544`, 52 to 62 mm off (local scale). Tray 5's
  lie across the seam south of its tray (`100634_758061`: centre about 1000 px south of the other
  North masks), still linked to tag 5 within 60 mm. Tray 4's are masks of 1.12 to 1.17 trays on
  the benchmark tray. **15.5c counted all 7 as right**: the row-and-order slot rule does not see a
  mask 220 mm off while it stays in its row. Counted as wrong, the raw result is 2078 of 2112
  trays and 159 of 176 stills.
- Patch 2 cross-check: each position it kept lies 11.0 to 20.3 mm from tray 5's R3 median (12
  stills) and 1.4 mm from tray 9's, so it kept the right tray each time. In `101019_729462` tag 9
  lies about 2 mm inside the widened box (985 px from the mask centre against a half height of
  about 996 px); without the 15 mm widening patch 2 would not have fired there.
- *Added after the first run, not in the plan:* the distance of each position from its tray's
  median (the 50 mm count above) and the mask shift at the turns. Both explain results of the
  planned measures; neither changes them.
- Position spread of measured masks where nothing moved (distance from the tray's mean, by the
  scale at the image centre): step 1 rms 1.8 mm, max 6.3 (120 positions); R2-1 rms 3.6, max 13.0
  (120); R3 rms 12.3, max 215.7 (1449, including the 7 above).

**Decision (Aaron, 2026-10-16).** A measured position more than 50 mm from its tray's median in a
step where nothing moved counts as wrong: for trays right, and as a gap that patch 3 may fill.
This changes the decision rule of 15.5c for these stills. It can only be applied where nothing
moved; during an experiment a position would be judged wrong by its mask jumping while its tag
stays still, not yet written.

**Results, second slice (2026-10-16): patch 3.** Same script and record. Gaps eligible for
patch 3: trays with no position and the wrong positions above. The positions before and after a
gap are measured positions not counted wrong; a position kept by patch 1 or 2 is neither filled
nor used as a neighbour (decision). "Another tray's mask" means a mask linked to at least one
other tray's tag; a mask with no tag belongs to no tray. This reading was settled after the first
run of patch 3, which had counted tagless masks and so refused tray 3 in `101549_732631`, where
the tagless mask is tray 3's own, unlinked outline. Per-still counts (measured, kept by patch 2,
inferred, filled, wrong, no position, passing) are in `track-full176-stills.csv`. Every still with a patched, filled or wrong tray is drawn in
`~/scratch/round1-trays/track/evidence/` (17 stills): the 15.5c overlay with each final position
as a tray-sized box labelled FILLED, KEPT BY PATCH 2, or WRONG with its distance.

| Trays right, stills passing | All 176 stills | Gaps, 33 | Touching, 143 |
|---|---|---|---|
| Raw, 15.5c rule | 2085 of 2112, 163 | 396, 33 | 1689 of 1716, 130 |
| Raw, wrong positions counted wrong | 2078, 159 | 396, 33 | 1682, 126 |
| After patches 1 and 2 | 2091, 159 | 396, 33 | 1695, 126 |
| After patch 3 | **2078 measured + 31 patched = 2109 of 2112; 173 of 176** | 396, 33 | 1713, 140 |

Measured and patched are counted apart: 2078 trays (98.4%) were measured right, and 31 (1.5%)
have a position from a patch (13 kept by patch 2, 18 filled from neighbours).

- Patch 3 filled 18 tray positions: 12 of the 13 sent to unresolved by patch 2 (tray 4 in 11
  stills, tray 5 in `101019_729462`), 5 of the 7 wrong positions (tray 5: 3, tray 4: 2), and
  tray 3 in `101549_732631`.
- Consistency check: every filled position lies 0.7 to 11.6 mm from its tray's R3 median (tray
  4: 13 filled, mean 2.2 mm; tray 5: 4, at most 1.5 mm; tray 3: 1, 0.7 mm; scale 4.85 px/mm).
  The median comes from the same tray's masks, so this shows the fills agree with the other
  stills, not that those are right; that the trays did not move is known from their tags (no tag
  moved more than 0.3 mm within R3).
- Moves after all patches, within R3: 0 false moves, 1458 still and agreed, 6 not judged (the
  3 positions left without a right position).
- 3 trays are left without a right position, all in R3. Tray 4 in `100634_758061` and
  `102104_724310`: refused because the positions before and after differ by more than 20 mm (tray
  4 carries the benchmark and its masks vary). Tray 5 in `102904_742544`: the next still's
  position was kept by patch 2, so there is no measured neighbour after it.
- 31 of the 2112 tray positions (1.5%) are patched (13 by patch 2, 18 by patch 3), all in R3 and
  none in the gaps set. They belong to 4 trays: 3, 4 and 5 on North 4, 3 and 2 around the
  benchmark, and 9 on North 1.
- Position spread of measured masks not counted wrong (distance from the tray's mean, scale at the
  image centre): step 1 rms 1.8 mm, max 6.3 (120); R2-1 rms 3.6, max 13.0 (120); R3 rms 4.0, max
  48.8 (1442). The R3 maximum is below 50 mm because positions over 50 mm from the median were
  removed as wrong; the raw figures are in the first slice above.

**What it does not cover.** As above, plus: all patching happened in one hour-long step, on 4
trays in the North row around one benchmark, so how often the patches are needed or work
elsewhere is not known. The success rate that is good enough is Aaron's to set; the slot
reference is still provisional.

![Position of each of 12 trays over 176 stills](figures/15.5d/tracking-timeline-full176.png)

*Figure 15.5d-a. The timeline named above: for each tray, east-west (blue) and north-south (orange) position in every still in time order, steps marked by grey lines; a square is a patched position, a red triangle a wrong one, a red cross no position. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/round1-trays/track/timeline-full176.png`.*

### 15.5e The benchmark from the supervisor's photogrammetry mesh (issue #206, method written 2026-10-16, after the analysis)

**Label: development check.** A second instrument measuring the benchmark of 15.1: one mesh made by
the academic supervisor's iPhone software (time-of-flight depth plus camera, RealityKit Object
Capture 3.9.4, detail level `.mobile`, 25,000 triangles, mean triangle 3.39 mm²). Neither the
USDZ nor the STL stores an area; both hold the same mesh, in metres. Areas are computed from it as
seen from directly above (rays every 0.2 mm, board top fitted as a plane, objects more than 1 to
5 mm above it). Full record, file checksums and tables: `experiments/round1-benchy-mesh/NOTES.md`,
script `mesh_area.py`, output `results.txt`. The mesh files stay outside the repo, in
`~/scratch/`.

**Scale.** Mesh lengths against the callipers: NE and NW widest span and the cylinder diameter
within 0.6%, SE span -2.2%, the 4 rosette heights -4.9% to +2.0%. The base reads 188.3 x 188.3 mm;
no calliper or tape reading of it exists yet. The SW span reads 41.00 mm against the calliper
38.68 mm (+6.0%); the rig's photos also read it large (41.2 to 43.6 mm, 15.5), so two instruments
disagree with that calliper figure, which 15.1 already calls an estimate. Open.

**Rosette areas** (the same at every cut-off): NE 2009.9, SE 1343.7, NW 753.4, SW 413.7 mm². These
are 10.2%, 19.6%, 21.6% and 38.7% above the rig's 15.5 means, and below the 15.1 upper limits.
Neither instrument is known to be right. The mesh counts the white centre beads, which the rig
leaves out; the rig sees the tops 3.4% to 4.7% large from height, which widens the gap; the rig's
thresholds miss blurred edges (15.5). Likely, not measured: the mesh's coarse triangles widen thin
leaves, which fits the largest gap being on the thin-leaved SW.

**Red solids.** Prism 55.1 against 51.6 mm² (+6.8%), cylinder 49.8 against 55.3 (-9.9%), sphere 38.6 to
59.6 depending on the cut-off (61.5 known), the flat circle not found (it has no relief). At this
mesh size they are not a useful area reference.

**Covers / does not cover.** One capture of one benchmark. Usable as a second check of the calliper
lengths and heights. Not yet a reference area for the rosettes; not the repeatability of the
photogrammetry; not plants.

![Height map of the benchmark from the photogrammetry mesh](figures/15.5e/mesh-heightmap.png)

*Figure 15.5e-a. Height map of the benchmark made from the supervisor's photogrammetry mesh, seen from above, base turned 45 deg: the 4 rosettes light (higher), the base grey, with a red grid. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/rosette-mesh/heightmap.png`.*

### 15.5f Trays with pots in the wells (issue #213, method written 2026-10-17, before the session)

**Label: development check.** Whether trays are split and followed, with no true area.

**Question.** With black pots in the wells and the benchmark left out, do the tray splitting of
15.5c and the tracking of 15.5d find each tray, name it by its tag and report the known moves, as
well as they did for the 8 trays that had no problems on 15 October? (Every problem in 15.5d was on
trays 3, 4, 5 and 9: the benchmark tray, its two neighbours and North 1.)

**Why.** Real experiments have pots in the wells. The benchmark does not stand for what will be
measured (Aaron, 2026-10-16), so it is left out.

**Setup** (Aaron, Monday 19 October 2026, in the chamber):

- 12 trays, portrait, two rows (North 1 to 6, South 1 to 6), with gaps, as on 15 October.
- 8 black pots per tray, no soil, in the same 8 cells on every tray: A2, A4, B1, B5, C4, D1, D3
  and D5 (drawing below). 96 pots of about 100. A1 is empty on every tray. The cell grid stays
  visible.
- One 20 mm tag per tray, IDs 13 to 24, from a new print, outside the tray on the narrow edge at
  the A1 corner (Aaron, 2026-10-17). No tag inside a cell. All 30 mm tray tags and the 15 October
  20 mm tags are taken off. IDs 13 to 17 were also used on 15 October as 20 mm paper edge tags, so
  an old tag left on a tray or in the chamber would read as one of this session's trays and cannot
  be told apart: every 15 October tag must leave the chamber.
- Every tag print not on a tray leaves the chamber (15.3d: an offcut in a waste bin read as tag 29).
- Door closed, lights on, focus as set. The lens is not moved during the session.

Pot cells (confirmed by Aaron, 2026-10-17), one tray in portrait, north up, A1 at the lower left
(SW). P is a pot, `.` an empty cell:

```
          A   B   C   D
  row 5   .   P   .   P      north (narrow edge)
  row 4   P   .   P   .
  row 3   .   .   .   P
  row 2   P   .   .   .
  row 1   .   P   .   P      south (narrow edge); the tag sits outside this edge at the A1 corner
```

Why these cells (decision, not a measurement): a pot on every one of the four edges and in two
corners, so the tray outline is crossed by pots on all sides; A1's two neighbours (A2, B1) hold
pots, so the tag corner has black pots near it as it will in a full tray; and empty cells stay
between the pots, so the grid can still be seen.

**Tag print, measured before the session.** Each new 20 mm tag is measured with the NEIKO
callipers, X and Y, 3 readings each, as in section 3, and the readings are written here before the
photos. The sheet is printed at 100% scale and checked against its scale bar if it has one.

*Result* (Aaron, 19 October 2026, before the photos). NEIKO callipers, readings taken across the
20 mm A1 corner tags of the trays, 3 readings in X and 3 in Y:

| Axis | Readings (mm) | Mean (mm) | Range (mm) |
|---|---|---|---|
| X | 19.96, 20.10, 20.02 | 20.03 | 0.14 |
| Y | 20.11, 20.04, 20.14 | 20.10 | 0.10 |

Mean of all 6 readings 20.06 mm, 0.3% above the nominal 20 mm. Every reading is within 0.14 mm of
20 mm, about the callipers' 0.1 mm limit (section 3), so the print is taken as 20.0 mm with no
correction. This differs from the method above: 3 readings per axis in all, not 3 for each of the
12 tags, and which tags were read is not recorded. A single tag printed off-size would not
necessarily show here. Tray tags name and place trays in this session; no area is computed from
their size.

**Tag table, before the photos.** For each tray: tag ID, tray number and starting slot. Read by the agent from the first still and confirmed by
Aaron in a comment on #213. The tray is named by its tag from then on.

**Steps.** Stills taken by the agent through `POST /capture` under the `hardware` label. Stills
go into the experiment that is running, so a new experiment ("pots-2026-10-19") is started first
and "tag-testing" stopped, keeping the 15 October record apart. Every still ID is recorded per step
in `experiments/round1-trays/session-2026-10-19.csv`, in the format of
`experiments/round1/session-2026-10-15.csv`, by `experiments/round1-trays/capture_session.py`,
which writes each row as its still is taken and stops if a still lands outside the new experiment.

| Step | Layout | Stills | Known move from the step before |
|---|---|---|---|
| 1 | Gaps, nothing moved | 10 | (start) |
| 2 | Every tray turned 180 degrees in its slot | 3 | every tray turned, position about the same, tag heading flips |
| 3 | North and South rows swapped | 3 | rows swapped |
| 4 | Trays swapped within rows | 3 | trays swapped within rows |
| 5 | Trays pushed together | 3 | trays pushed together |
| 6 | Pushed together, nobody in the chamber, nothing moved, 30 minutes at one still per 15 s | about 120 | none; within step 6, none |

About 140 stills, about an hour with Aaron present for steps 1 to 5. Steps 1 and 6 are the steps
where nothing moved, used for the position spread and the "wrong position" rule of 15.5d.

**Analysis.** Unchanged from 15.5c and 15.5d: FastSAM on the Hailo-8, tag tiles at margin 1.15
with the fallback; the 15.5c rule per still (every tray one shape, every shape one tray, every slot
right, slot reference row and order, still provisional); tracking with patches 1 to 3 and their
limits as amended in 15.5d; measured and patched counted apart. Also recorded: tag detection per
tag, with the tray tag detector settings (15.3e); time per still;
calibration, validation and lens position of each still from `rig.db`. Nothing is written into
the experiment folder. The counts are reported as they are; Aaron judges them.

**Declared before the session: pots and the mask tests.** FastSAM's tray mask is accepted only
with an area of 0.8 to 1.2 trays and a fill of at least 0.85 of its rotated rectangle, both counted
from the mask's pixels (`fastsam.py`). The 8 pot cells are about 25% of the tray's top (8 cells of
59.5 mm, about 28 300 mm², against 305 x 366 mm). If FastSAM leaves the pots out of the tray
mask, a whole tray could fail these tests for that reason alone. So the first run uses the
rules unchanged, and every tray without a mask is followed through `diagnose.py`. If any tray is
rejected only by the area or fill test, a second run measures area and fill on the mask with its
inner holes filled, everything else unchanged. Both runs are reported, the first as the result.

**Known risk, edge tags.** On 15 October, 23 of 852 edge tag readings (2.7%) were linked to no
tray because two masks were about as close (`edge-tags.csv`, 15.5c). Every tray is now named only
by an edge tag, and on 15 October each of those trays also had a 30 mm tag inside A1, so a missed
link cost nothing. Now a missed link leaves the tray unnamed in that still. The same may happen
when the trays are pushed together (steps 5 and 6). Counted as it is.

**Limits of the evidence.** Black pots without soil or plants; paper tags, not 3D prints (issue
#70); one 12-tray layout in portrait; one lens position; one hour. Not covered: 4 x 4 and 1 x 1
trays, rotations other than 0 and 180 degrees, fewer than 12 trays, soil and plants, the chamber
light cycle.

*Correction, 2026-11-02 (#327): the trays called "4x4" here are 2 x 2 trays, 4 cells and 4 plants
(Aaron, 2026-10-29). The name was a mislabel, not a measurement; the text above is left as it was
recorded.*

**Session record, 19 October 2026** (written during the session; times UTC, chamber UTC+2).

- *Rig.* Experiment `pots-2026-10-19` (folder `2026-10-19_17cb7bfb`, tray height 100 mm set on
  it) started 08:06:44; "tag-testing" stopped 08:04:31. Calibration `20261014T111147292361`
  (residual 0.48%), validation `20261014T111253582634`, lens position 6.05 on every still.
- *Check stills, not part of any step* (in the experiment folder, left out of
  `session-2026-10-19.csv`): `080712_753898`, `082042_003216`, `082417_689445`. Each shows tags 13
  to 24 once and no other tray ID. The first showed two round moss pots in the aisle and a pot in C2
  instead of C4 on the five trays turned 0; Aaron removed the moss pots and moved those pots
  (North 2 and 3, then South 3 and 6; South 2 was turned 180 instead). The third shows every tray
  with the cells of the drawing.
- *Tag table* (confirmed by Aaron on #213), North 1 to 6: 19, 20, 22, 23, 21, 13; South 1 to 6:
  18, 17, 16, 24, 15, 14. Trays 19, 23, 21, 13, 18, 17, 24 and 15 start turned 180 (tag at the NE
  corner), 20, 22, 16 and 14 turned 0. The table posted on #213 shows 17 at 0; it was turned before
  step 1.
- *Step 4, the swap within rows.* Not defined in the method. Agreed with Aaron at the step:
  neighbours swapped in pairs in both rows, slot 1 with 2, 3 with 4, 5 with 6, no tray turned.
  Expected after step 4, North 1 to 6: 17, 18, 24, 16, 14, 15; South: 20, 19, 23, 22, 13, 21.
  Written here after the move and before any analysis. (The table shown to Aaron at the step had
  North 3 and 4 the wrong way round; he swapped the real neighbours.)
- *Step 5.* Trays touch within each row; the aisle between the rows stays open. North 5 and 6 sit
  about 15 mm south of the rest of the North row.
- *Quick check at each step* (nearest slot centre to the tag, last still of the step; not the
  analysis): all 12 tags found in every check. A corner tag can sit nearer the next slot's centre
  than its own tray's, so this check misnamed 2 slots in step 2, 1 in step 3 and 1 in step 4.
  Aaron noted (at step 3) that the tag could go at the centre of the short edge, between B5 and
  C5, if that helps tray naming on 4 x 5 trays; not tested (issue #224).

**Results (analysis 19 October 2026).** Scripts and settings as in the method: `fastsam.py
--session 2026-10-19 --margin 1.15` (first run `fastsam-pots19.csv`, second run `--fill-holes`,
`fastsam-pots19-holes.csv`), `diagnose.py`, `track.py` (`track-pots19*.csv`, timeline and evidence
pictures in `~/scratch/round1-trays/track/`), commits cca21dd and after. All 142 stills: calibration
`20261014T111147292361`, validation `20261014T111253582634`, lens 6.05. Tags 13 to 24 were found in
all 142 stills (1704 of 1704), with the tray tag detector settings of 15.3e.

Trays right by the 15.5c rule, first run, raw (no patches), and stills with all 12 right:

| Step | Stills | Trays right | Stills all right | Two-tray masks | Trays with no mask |
|---|---|---|---|---|---|
| 1 gaps, nothing moved | 10 | 120 of 120 | 10 | 0 | 0 |
| 2 turned 180 | 3 | 36 of 36 | 3 | 0 | 0 |
| 3 rows swapped | 3 | 34 of 36 | 1 | 0 | 2 |
| 4 swapped within rows | 3 | 36 of 36 | 3 | 0 | 0 |
| 5 pushed together | 3 | 22 of 36 | 0 | 4 | 6 |
| 6 touching, nothing moved | 120 | 803 of 1440 | 0 | 186 | 265 |

With tracking (15.5d rules and patches):

| | Gaps (steps 1 to 4) | Touching (steps 5, 6) |
|---|---|---|
| Raw, 15.5c rule | 226 of 228 trays, 17 of 19 stills | 825 of 1476 trays (56%), 0 of 123 stills |
| Positions over 50 mm off counted wrong | 226 of 228 | 815 of 1476 |
| After patches 1 and 2 | 227 of 228, 18 of 19 | 1001 of 1476 |
| After patch 3 | 227 of 228, 18 of 19 | 1101 of 1476 (75%), 0 of 123 |

For comparison, 15 October (15.5c, same pipeline, no pots, a 30 mm tag inside A1 of each tray as
well as the edge tags, the benchmark in one tray): 2085 of 2112 trays right raw, 163 of 176 stills,
143 of them touching.

- *Gaps.* Pots in the wells did not stop splitting: 226 of 228 trays right. Moves: the turn is
  seen in every tray's tag (12 of 12); the row swap and the swap within rows are found for 11 of
  11 trays judged each, with no false move. Position spread with nothing moved, step 1: rms 2.1
  mm, max 9.9 mm (120 positions).
- *Touching.* No still has all 12 trays right. Step 6 (nothing moved, 119 pairs of stills): 16
  false moves, 566 trays agreed still, 846 not judged; position spread of measured positions not
  counted wrong rms 8.3 mm, max 35.5 mm (793); 10 positions 50 to 342 mm from the tray's median.
  On 15 October the hour with nothing moved (R3) had 11 false moves and 1401 agreed of 122 pairs.
- *Second run, holes filled.* 1053 of 1704 trays right raw against 1051; touching 1106 of 1476
  after patch 3 against 1101. Reported as declared; the first run is the result. Filling the
  holes left by the pots changes almost nothing, because the masks are not being rejected by the
  area or fill test (next point).
- *Why trays have no mask* (`diagnose-fastsam-pots19.csv`, 273 trays with no mask, 265 in step 6):
  furthest stage "passed" 174, low score 90, never proposed 6, duplicate 1, cut by the tile 1,
  mask test 1 (tray 24, fill 0.84 against 0.85). Trays 16 and 24 (North 4 and North 3 from step 4
  on) are 221 of the 273. **"Passed" is not reliable for touching trays**: `diagnose.py` takes any
  tray-sized box within 60 mm of the tag as a candidate for that tray, and with trays touching the
  neighbour's box falls within that distance (tag 16 lies about 50 mm from North 5's box). So most
  of the 174 are the neighbour's good mask, not the tray's own.
- *Trace of trays 16 and 24* (development check, 2 stills of step 5 and 6, `083840_426657` and
  `085249_313204`, the North 3-4 tile; every box scoring 0.10 or more listed, and every link of
  `link_tags` logged on 5 stills). FastSAM's best boxes of tray height in that tile are 905 to
  913 mm wide, centred on North 3, scores 0.45 to 0.49: North 2, 3 and 4 as one object. No box of
  one tray's width is centred on North 3 at any score down to 0.10; North 4 alone appears only at
  0.10 to 0.20, below SCORE_MIN 0.25. The three-tray box fails the size test, so North 3 and 4
  get no mask, and their corner tags then link to a neighbour's mask (that neighbour reads as two
  trays) or to none. The same pattern (a tag linked to its neighbour's mask, e.g. tags 19 and 23
  on one mask) is seen in the South row on the 5 traced stills; not traced further.
- *Time per still* (first run, tags not cached): median 5.8 s (step 1) to 9.1 s (step 6), max 11.6
  s, of which tag detection about 4.4 s. Slower when touching because of the fallback.

**What this shows.** With gaps, tray splitting and tracking work with pots in the wells as they did
on 15 October. With trays touching they do not: 56% of trays right before patches, 75% after, no
still fully right. The one cause traced is FastSAM taking three touching trays as one object. Why
this happened on 19 October and not on 15 October is not known; the days differ in the pots, in
the tags (edge tags only now, a 30 mm tag inside A1 then), and in which trays touched where. Not
shown: that the South row fails for the same reason; whether a different tile (one tray per tile,
or tiles centred on the seams) would separate them.

**Limits of the evidence.** As declared above, plus: the trace covers 2 stills and one tile; the
diagnosis stage "passed" over-counts for touching trays; one session of one hour.

![Position timeline with pots in the wells](figures/15.5f/tracking-timeline-pots19-holes.png)

*Figure 15.5f-a. The same kind of timeline as Figure 15.5d-a, trays 13 to 24 with pots in the wells: many red crosses (no position) and wrong positions; trays 16 and 24 almost never placed from step 5 on. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/round1-trays/track/timeline-pots19-holes.png`.*

![One step 6 still with pots: merged and patched trays](figures/15.5f/step6-overlay-084234.jpg)

*Figure 15.5f-b. Still `084234_338674` (step 6, pots in the wells): FastSAM finds 4 of 12 trays (green); red outlines are merged trays, yellow are trays kept by the patch, cyan filled; tray 16 has no mask. The kind of still behind the red in Figure 15.5f-a. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/round1-trays/track/evidence-pots19/6_084234_338674.jpg`.*

### 15.5g Tray footprint from the tag (issue #213, method written 2026-10-19, before the analysis)

**Label: development check.** No new photos; the 142 stills of 15.5f.

**Question.** Does a tray's tag fix where the tray is? If the tag is fixed to the tray, its centre
and heading give the tray's centre: one offset per tray, in the tag's own frame, learned once at
the start (Aaron, 2026-10-19). Then touching trays would not need to be split by FastSAM at all.

**Why.** 15.5f: with trays touching, FastSAM takes three trays as one object, and 25% of trays are
not placed right even after patches.

**Method.** From `track-pots19.csv` (first run, 15.5f), positions labelled "measured" and not more
than 50 mm from the tray's median where nothing moved. For each such position: the vector from the
tag centre to the FastSAM mask centre, in mm by the calibration's scale at the tag, turned into the
tag's frame by the tag heading (so it is the same vector whichever way the tray is turned).

1. *Learn.* Each tray's offset is the median vector over the 10 stills of step 1 (gaps, nothing
   moved).
2. *Hold-out with gaps.* Steps 2 to 4 (turned, rows swapped, swapped within rows): for each
   measured position, the distance between the mask centre and the centre predicted from the
   tag and the step 1 offset.
3. *Touching.* Steps 5 and 6: the same distance, for every measured position there (the masks
   FastSAM did get right).
4. *Single offset.* The spread of the 12 trays' step 1 offsets: whether one offset fits every
   tray (tags placed the same way on every tray) or each tray needs its own.
5. *Picture.* Predicted tray outlines (305 x 366 mm, turned by the tag heading) drawn on 2
   touching stills from step 6, for Aaron to look at, including trays 16 and 24.

Reported as they are, as distances in mm (median, 95th percentile, max, count). No pass mark is
set: Aaron judges. For scale: neighbouring trays' centres are about 305 mm apart, and step 1's
position spread with nothing moved is rms 2.1 mm.

**What it does not cover.** The predicted centre is checked only against FastSAM masks, so only
for trays FastSAM placed right; trays 16 and 24 in steps 5 and 6 are seen only in the picture.
The heading's accuracy limits the tilt: 1 degree moves a tray's far end about 6 mm. Paper tags,
which can shift on a tray; one session. The mask centre is the centre of FastSAM's mask, not a
measured tray position.

**Results (19 October 2026).** `footprint.py --session 2026-10-19 track-pots19.csv`, output
`footprint-pots19.csv`, pictures in `~/scratch/round1-trays/footprint/`.

1. *Learn.* Within step 1 each tray's offset varies by at most 1.6 to 10.4 mm (10 stills).
2. *Hold-out with gaps* (steps 2 to 4, 106 positions): predicted centre to mask centre median 20.8
   mm, 95th percentile 62.0, max 170.2.
3. *Touching* (steps 5 and 6, 815 positions): median 23.1 mm, 95th percentile 61.7, max 65.0.
4. *Single offset.* The 12 trays' offsets lie a median 6.7 mm from their common median, max 49.7
   mm (tray 14). Tags were not placed the same way on every tray.
5. *Pictures* (`085249_313204`, `090504_356551`, step 6). The predicted outlines lie on the trays
   for 11 of 12, judged by eye, including trays 24 and 16, which FastSAM did not place (15.5f).
   Tray 14's outline is turned about 10 degrees off its tray.

- The error is per tray, not random: each tray's median is about the same with gaps and touching
  (for example tray 14: 61 and 61 mm; tray 23: 7 and 8 mm). By tray, medians with gaps: 7 to 11 mm
  for trays 16, 22, 23 and 24, 16 to 39 mm for the other 7 learned trays, 61 mm for tray 14.
- *Tray 14.* Its tag heading was 100.8 degrees in step 1 and 282.9 in step 2 (the same tilt after
  the turn), then 271.5 in step 3 and 270.0 to 271.1 after: the paper tag turned by about 11
  degrees on its tray between steps 2 and 3, when the rows were swapped. With the step 1 offset
  that gives about 61 mm of error from step 3 on. A tag that shifts on its tray breaks the
  footprint; this is the case for fixed tags (issue #70).
- *Tray 18, step 3.* The 2 positions 168.6 and 170.2 mm off are masks labelled measured; not
  looked at further.
- Why the other trays are 16 to 39 mm off is not known. The four trays with errors of 7 to 11 mm
  (16, 22, 23, 24) were in slot 3 or 4, the middle of a row, in every step. That would fit an error that
  grows away from the image centre, either in the mask centre or in the tag, but this was not
  tested. The pictures show outlines that lie on the trays; a difference of 20 mm is about a third
  of one cell (59.5 mm).

**What this shows.** Placed from its tag and one offset learned at the start, the tray outline
lands on the tray in the two pictures, for 11 of 12 trays, including the two trays FastSAM could
not split. Against FastSAM's masks the predicted centre is a median 21 to 23 mm off, the same with
gaps and touching. It fails where the tag moved on its tray (tray 14, about 11 degrees). Not
shown: how far off the predicted outline is from the real tray edge (no measured outline); that the
tilt from the tag heading is right; any tray type other than 4 x 5 in portrait.

### 15.5h Tag in cell A1 against tag on the edge, same stills (issue #213, method written 2026-10-19, before the photos)

**Label: development check.** Whether trays are split and followed, with no true area.

**Question.** With pots in the wells, does naming each tray by a tag inside cell A1 split and
follow touching trays better than naming it by the 20 mm edge tag of 15.5f?

**Why.** Tags cannot be placed on the tray edge repeatably; a tag inside a cell is held by the
cell walls (Aaron, 2026-10-19). On 15 October, with 30 mm tags in A1, touching trays were split
(15.5c); on 19 October, with edge tags only, they were not (15.5f). The days differ in more than
the tag, so this session puts both tags on the same trays in the same stills.

**Setup** (Aaron, 19 October 2026, after 15.5f): as 15.5f, plus tags 1 to 12 (30 mm, 36h11) lying
in cell A1 of the 12 trays (A1 is empty on every tray). The edge tags 13 to 24 stay on. Whether
these are the 15 October sheets (30.0 mm, section 3) is not recorded; tag size is not used here.

**Steps.** Stills by the agent under the `hardware` label, into the running experiment
"pots-2026-10-19", recorded in `experiments/round1-trays/session-2026-10-19-cell.csv` by
`capture_session.py --record`:

| Step | Layout | Stills |
|---|---|---|
| 1 | Gaps, nothing moved | 10 |
| 2 | Every tray turned 180 degrees in its slot | 3 |
| 3 | North and South rows swapped | 3 |
| 4 | Neighbours swapped in pairs within rows (1-2, 3-4, 5-6) | 3 |
| 5 | Pushed together within rows | 3 |
| 6 | Pushed together, nobody in the chamber, nothing moved, 10 minutes, one still per 15 s | 40 |

**Analysis.** As 15.5f (first run only, no holes-filled run), done twice on the same stills, with
two session files that differ only in which tag names and places each tray: `2026-10-19-cell`
(the A1 tag first) and `2026-10-19-edge` (the edge tag first). Both files list both tags for each
tray. Reported for each, side by side: trays right raw and after patches, gaps and touching;
stills all right; false moves in step 6; tag detection per tag. The tag table is read from the
first still and confirmed by Aaron, as in 15.5f. Counts reported as they are; Aaron judges.

**Changed before the step 5 stills (Aaron, 2026-10-19, for time):** step 6 is dropped, and the
analysis is run only with the cell tags naming the trays (`2026-10-19-cell`). The edge-tag
comparison is 15.5f's result on its own stills, not a run on these stills. The false moves of a
step with nothing moved while touching are not measured here.

**What it does not cover.** Tag size differs as well as position (30 mm in the cell, 20 mm on
the edge), so a difference cannot be put on position alone. The pipeline builds its tiles from
the naming tags, so the comparison is of the whole pipeline, not of the tag link alone. One
session, 62 stills, paper tags, the pot cells of 15.5f with A1 empty; in an experiment A1 may
hold a plant.

**Results (19 October 2026).** 22 stills, `105128_023792` to `110420_651055`, record
`session-2026-10-19-cell.csv`; check stills `104544_103703` (tag 1 found twice, tag 9 missing: two
prints of tag 1; Aaron replaced the one on South 4 with tag 9) and `104959_856024` (tags 1 to 24
once each). Tag table confirmed by Aaron. Tags 1 to 24 found once in every still. Calibration,
validation and lens as 15.5f. `fastsam.py --session 2026-10-19-cell --name cell19 --margin 1.15`,
`track.py`; outputs `fastsam-cell19*.csv`, `track-cell19*.csv`.

| | Gaps (steps 1 to 4) | Touching (step 5) |
|---|---|---|
| Raw, 15.5c rule | 222 of 228 trays, 16 of 19 stills | 19 of 36 (53%), 0 of 3 stills |
| After patches | 225 of 228 | 27 of 36 (75%) |
| Edge tags, 15.5f (other stills) | 226 of 228 raw | 825 of 1476 raw (56%), 1101 (75%) after |

- Step 3 (rows swapped): 10 of 12 right in each still, one two-tray mask per still. Steps 1, 2
  and 4: every tray right in every still.
- Touching: 2 to 3 two-tray masks per still, as with the edge tags. **Naming trays by a tag in
  A1 does not make FastSAM split touching trays with pots in the wells.** The 15 October success
  with touching trays is therefore not explained by the tag; the remaining known difference is the
  empty trays (no pots) on 15 October. Not tested.

*Added after the results, not in the method: the footprint of 15.5g on these stills*
(`footprint.py --session 2026-10-19-cell track-cell19.csv --pictures 110420_651055`, output
`footprint-cell19.csv`). Offsets learned from step 1 vary within step 1 by at most 1.7 to 11.0 mm.
The 12 trays' offsets lie a median 10.0 mm, max 18.1 mm, from their common median (edge tags: max
49.7 mm). Predicted centre to mask centre with gaps (steps 2 to 4, 102 positions): median 18.5
mm, 95th percentile 31.5, max 41.7 (edge tags: 20.8, 62.0, 170.2). Touching (19 positions):
median 20.4 mm, max 291.1 (one mask labelled measured, not looked at). In the touching picture
`110420_651055` all 12 predicted outlines lie on their trays by eye, including the 5 trays FastSAM
did not place; trays 1, 2 and 11 are drawn turned a few degrees from their trays (a tag can turn
inside its cell).

*Added after the results, at Aaron's request: placement from the cell tag alone* (`footprint.py
--common`, output `footprint-cell19-common.csv`, pictures `~/scratch/round1-trays/footprint/`,
sheet `cell-tag-only-steps.jpg`). Every tray is placed by the same offset (the median of the 12
trays' step 1 offsets, (-107.8, -149.1) mm in the tag's frame), turned by the tag heading, its
tilt taken as the heading's difference from the nearest right angle; nothing is learned per
tray. All 264 tray positions of the 22 stills are placed (every cell tag is found in every still).
Against FastSAM's measured masks: gaps (steps 2 to 4, 102 positions) median 8.4 mm, 95th
percentile 17.3, max 32.3; touching (step 5, 19 positions) median 11.4 mm, with one at 294.3 mm
(tray 5 in `110417_886593`, where FastSAM's mask is one tray to the east) and one at 41.4 mm.
In one picture per step (5 stills), every outline lies on its tray by eye, touching included.
The common offset is closer to FastSAM's masks than each tray's own step 1 offset (median 8.4
against 18.5 mm with gaps); why is not known.

**What this shows.** With pots, FastSAM splits trays with gaps and fails on touching trays,
whichever tag names them. A tag in cell A1 sits more repeatably on its tray than a hand-placed edge
tag (offsets within 18 mm of one common offset, against 50 mm), so one offset for every tray,
with no learning per tray, places the tray outline from the tag alone. Not shown: the outline
against a measured tray edge; the tilt; replacement of a tag mid-experiment (expected to need no
relearning while the tag stays in A1, not tested).

**Conclusion of 15.5f to 15.5h (19 October 2026).** With black pots in the wells, the method
that placed every tray in every still is placing each tray from a 30 mm tag lying flat in the
empty cell A1, by one offset common to every tray: 264 of 264 tray positions in 22 stills, gaps
and touching. FastSAM tray splitting works with gaps (222 to 226 of 228 trays) and fails with trays
touching (53 to 56% raw), with either tag. The edge tag cannot be placed repeatably on the tray
(Aaron) and its offset varies by up to 50 mm between trays; the cell tag's by up to 18 mm. This
is the method taken forward to the shuffling test (15.5i). It rests on one session of 22 stills,
no ruler check of the outline, the tag lying the same way round in A1, and A1 kept free of plants.

![Tray outlines placed from the cell tag in 5 steps](figures/15.5h/outlines-from-cell-tag-5-steps.jpg)

*Figure 15.5h-a. The sheet named above (`cell-tag-only-steps.jpg`): one still per step (gaps, turned 180, rows swapped, pairs swapped, touching), each tray outline placed from its cell A1 tag; outlines and labels in red where the tray was not measured. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/round1-trays/footprint/cell-tag-only-steps.jpg`, scaled down.*

![Position timeline for the cell tag stills](figures/15.5h/tracking-timeline-cell19.png)

*Figure 15.5h-b. The same kind of timeline as Figure 15.5d-a for the cell-tag stills of 19 October (`track-cell19.csv` in `experiments/round1-trays/`), steps 1 to 5; red crosses (no position) and patched squares appear from step 3. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/round1-trays/track/timeline-cell19.png`.*

### 15.5i Shuffling rounds, trays placed from the cell tag only (issue #213, method written 2026-10-19, before the photos)

**Label: development check.** Proof of concept for tracking trays through repeated moves.

**Question.** Placing each tray only from its tag in cell A1 (15.5h, one common offset), is every
tray found in the slot and turn it was moved to, in every still, over several rounds of
shuffling, with gaps and touching?

**Setup** (Aaron): the 12 trays and pots of 15.5h, tags 1 to 12 flat in cell A1, the same way round
as in 15.5h. Every paper edge tag (13 to 24) taken off and out of the chamber. No FastSAM.

**The shuffles are the known answer.** Before each round the agent draws the next layout at
random (`shuffle.py plan`, seed written in the plan file): which tray goes to which of the 12
slots, and whether it is turned 0 or 180 degrees. The plan is posted on #213 as a table before
Aaron moves the trays, so the expected result is fixed before the stills.

| Round | Layout | Stills |
|---|---|---|
| 0 | Starting layout as found, gaps | 3 |
| 1 | Shuffled, gaps | 3 |
| 2 | Shuffled, touching within rows | 3 |
| 3 | Shuffled, gaps | 3 |
| 4 | Shuffled, touching within rows | 3 |
| 5 | Nothing moved; the tags of 3 trays named in the plan lifted out and dropped back into A1 | 3 |

Round 0's layout is read from its stills and confirmed by Aaron; it is the start, not a test.

**Analysis** (`shuffle.py check`, reads the record, the stills, rig.db and the calibration's slot
layout; writes nothing to the experiment folder): for every tray in every still, the tray centre
placed from its tag (15.5h `--common` offset, learned in 15.5h, not refitted), its slot (the
slot centre nearest the placed tray centre, not the tag) and its turn (from the tag heading).
Reported: trays in the planned slot and turn, of 12, per still and per round; trays not found;
how far the placed centre moved between rounds 4 and 5 for the 3 replaced tags (mm) against the
other 9. Pictures of the placed outlines, one still per round. Declared before the photos: the
proof of concept holds if every tray is in its planned slot and turn in every still; anything less
is reported as it is and Aaron judges.

**What it does not cover.** As 15.5h: no ruler check of the outline; tags placed the same way
round; A1 empty; 4 x 5 trays in portrait; one lens position. The slot rule needs trays near their
slots: a layout far from the slot grid is not tested. Tag placement error inside A1 adds to the
outline position.

**Changed before the photos (Aaron, 2026-10-19):** Aaron took the stills himself, in a new
experiment "simple segmentation test" (folder `2026-10-19_ad4876e5`); five shuffles from the
posted maps (#213, seed 20261019), no round 0 and no tag lift. Round 2 was run twice: first with
gaps, then pushed together (Aaron). Stills are split into rounds by time gaps over 60 s and each
group assigned to its round by `--rounds 1 2 3 4 5 2`; the assignment was found by matching each
group against all five maps (each group matched one map for 10 or 11 of 12 trays, every other map
for 0 or 1).

**Results (19 October 2026).** `shuffle.py --experiment "simple segmentation test" --rounds 1 2 3
4 5 2`, commit after 18ca714, output `shuffle-2026-10-19_ad4876e5.csv`, pictures in
`~/scratch/round1-trays/shuffle/`. 18 stills, 6 groups of 3, lens and calibration as 15.5f.

| Group | Round | Layout | Trays in the planned slot and corner | Wrong | Tag not found |
|---|---|---|---|---|---|
| 0 | 1 | gaps | 33 of 36 | 3 | 0 |
| 1 | 2 | gaps (first run) | 33 of 36 | 3 | 0 |
| 2 | 3 | gaps | 33 of 36 | 3 | 0 |
| 3 | 4 | touching | 33 of 36 | 3 | 0 |
| 4 | 5 | gaps | 33 of 36 | 3 | 0 |
| 5 | 2 | touching (second run) | 32 of 36 | 3 | 1 |

- All 18 wrong positions are tray 6, in every still: found one slot over, with the corner the
  wrong way (for example round 1: found South 6 SW, planned South 5 NE). In the picture of round
  1 tray 6 stands in South 5 with A1 at NE as planned, and tag 6 lies in A1 turned 180 degrees
  from the other tags (heading 184 against about 0 for the other NE trays). The rule assumes every
  tag lies the same way round in its cell; tag 6 did not, so its offset pointed the wrong way.
- Tag 1 was not found in 1 of 18 stills (`121700_460965`); found in the other 17.
- Without tray 6: 197 of 198 tray positions right, the one miss being the tag not found.
  **The proof of concept as declared (every tray right in every still) does not hold**: one tag
  lying the other way round moves its tray to the next slot in every still.

**What this shows.** Placing trays from a cell tag tracks 11 of 12 trays through five random
shuffles, with gaps and touching, with no tray splitting. It depends on each tag lying the same
way round in its cell: one tag turned 180 put its tray in the wrong slot every time, silently.
Not shown: a tag found in the wrong orientation being detected as such.

### 15.5j Trays placed from the cell tag in any rotation, same 18 stills (issue #217, method written 2026-10-19, before the analysis)

**Label: development check.** Re-analysis of the 18 stills of 15.5i; no new photos.

**Question.** If the tag's heading is not used to tell which way a tray faces, is every tray in
its planned slot and turn in the 18 stills, tray 6 included?

**Why.** In 15.5i the tray's turn came from the tag heading, so a tag lying 180 degrees round
put tray 6 one slot over in every still, with no warning. AprilTags read in any rotation, and
operators will not follow a rule on which way round a tag lies (Aaron, 2026-10-19). With 12 trays
every tray is turned 0 or 180 degrees, so A1 is at the south-west or the north-east corner.

**Method** (`shuffle.py --any-rotation`, otherwise as 15.5i, same `--rounds 1 2 3 4 5 2`):

1. The tray's small tilt is the tag heading's difference from the nearest right angle, as in
   15.5i. This is the same whichever way round the tag lies.
2. Two candidate tray centres are placed from the tag centre: A1 at the south-west (the 15.5h
   common offset, turned by the tilt only) and A1 at the north-east (the same offset reversed).
3. The candidate whose nearest slot centre is closer is taken; its slot and corner are the result.
   Reported for every tray: the distance of each candidate to its nearest slot centre, and the
   margin between them (mm, scale at the tag), so a close call shows.
4. Also reported: each tag's heading off the 15.5h heading for its corner (0, 90, 180 or 270
   degrees), to show how many tags lay a different way round.

The offset is not refitted. Declared before the analysis: the method works on these stills if
every found tray is in its planned slot and turn; anything less is reported as it is.

**What it does not cover.** The same 18 stills; only tray 6 lay a different way round, so one
tag tests the rotation. Fewer than 12 trays, where any turn is allowed and step 3 cannot choose
between more than two candidates. A tray far from the slot grid. New stills with tags lying in
several rotations, offered by Aaron, test it further.

**Results (19 October 2026).** `shuffle.py --experiment "simple segmentation test" --rounds 1 2 3
4 5 2 --any-rotation`, commit 81c86ff, run before the 15.5k stills existed; to rebuild it now, add
`--before 2026-10-19T12:18` (checked identical, byte for byte, on 2026-10-19). Output `shuffle-2026-10-19_ad4876e5-any.csv`, pictures
`~/scratch/round1-trays/shuffle/*-any.jpg`. Same 18 stills and cached tags as 15.5i.

| | 15.5i (turn from the tag heading) | 15.5j (turn from the slot grid) |
|---|---|---|
| Trays in the planned slot and corner | 197 of 216 | **215 of 216** |
| Wrong | 18 (tray 6 in every still) | **0** |
| Tag not found | 1 (tag 1, `121700_460965`) | 1 (the same) |

- Distance from the chosen candidate to its nearest slot centre: median 59.4 mm, max 97.4 mm
  (215 trays). The other candidate was further by at least 152.4 mm (median 274.1 mm), so no
  tray was a close call.
- Tags lying a different way round from the 15.5h heading for their corner: tray 6, 180 degrees,
  in 18 of 18 stills; every other tag 0 degrees. Tray 6 is now placed in its planned slot and
  corner in every still.
- In the picture of round 4 (`121231_081714`) every outline lies on its tray by eye.
- *Observation, by eye, not a measurement:* the one miss, tag 1 in `121700_460965`, was compared
  with the still taken 4 s before it, where it was found (crops 1000 px square around the tag,
  `~/scratch/tag1-found-vs-missed.jpg`). The tag looks the same in both: sharp, whole, in the same
  place. In both the card does not lie flat in its cell (its lower edge sits higher than its upper
  edge). Why it was missed in one still is not known; the detector was not run on the crop.

**What this shows.** On these 18 stills the tray's slot and turn come out right without using
which way round the tag lies: 215 of 216, the one miss being a tag not found, which the rig can
report. Not shown: tags lying 90 or 270 degrees round (none here; the method expects them to work,
since only the tilt is taken from the heading); more than one tag lying a different way; fewer
than 12 trays; the outline against a measured tray edge.

![Tag 1 found in one still and missed in the next](figures/15.5j/tag1-found-vs-missed.jpg)

*Figure 15.5j-a. Tag 1 in cell A1, found in `121656_304541` (left) and not found in `121700_460965` 4 s later (right), looking the same: the observation above. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/tag1-found-vs-missed.jpg`.*

![One shuffled layout, each tray labelled with slot and corner](figures/15.5j/shuffled-layout-121656.jpg)

*Figure 15.5j-b. Still `121656_304541`, one shuffled layout placed by the any-rotation rule: each tray outlined (green) and labelled with its tray, slot and A1 corner. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/round1-trays/shuffle/group5-round2-121656_304541-any.jpg`, scaled down.*

### 15.5k Tags in four rotations, trays turned, pushed together and shuffled (issue #217, method written 2026-10-19, before the analysis)

**Label: development check.** Whether trays are placed in the right slot and turn, with no true
area.

**Question.** With tags lying 0, 90, 180 and 270 degrees round in cell A1, trays turned, pushed
together and shuffled, does the 15.5j rule put every tray in the slot and corner it is in?

**Setup** (Aaron, 19 October 2026, after 15.5j): the 12 trays and tags 1 to 12 of 15.5i, moved,
turned and pushed together by Aaron, tags turned in their cells. 24 stills, `125916_775000` to
`130451_467380`, experiment "simple segmentation test" (`2026-10-19_ad4876e5`). No plan was drawn
before the moves, so there is no known answer fixed in advance.

**Analysis.** `shuffle.py --any-rotation` as 15.5j, every still on its own (`--gap 0`, no plan).
Reported per still: trays found, each tray's slot, corner, and the tag's turn off the 15.5h
heading for its corner (0, 90, 180, 270); the margin between the two candidates. A picture of every
still with the placed outlines and labels. The known answer is Aaron's check of the pictures
against what he did; any tray he finds in the wrong slot or corner is counted wrong.

**What it does not cover.** As 15.5j. The answer is checked after the analysis, by eye, not fixed
before it.

**Results (19 October 2026), before Aaron's check.** `shuffle.py --experiment "simple segmentation
test" --after 2026-10-19T12:18 --gap 0 --rounds` followed by 24 zeros `--any-rotation --name
rotations` (the options were added after the first run, which filtered the stills the same way in
an uncommitted call; the rebuilt file is identical, byte for byte). Output
`shuffle-2026-10-19_ad4876e5-rotations.csv`, pictures
`~/scratch/round1-trays/shuffle/group*-round0-*-rotations.jpg`, one sheet of the first still of
each layout `~/scratch/rotations-8-layouts.jpg`. The 24 stills are 8 layouts of 3 stills.

- All 12 tags found in all 24 stills (288 of 288); no two trays placed in the same slot.
- Tag turns off the 15.5h heading: 0 degrees 39, 90 degrees 90, 180 degrees 69, 270 degrees 90
  (tray positions).
- Within each layout of 3 stills every tray has the same slot, corner and tag turn.
- Margin between the two candidates: at least 157 mm in every still; the chosen candidate at most
  106 mm from its slot centre.
- By eye on the sheet, every outline lies on a tray.

**Aaron's check (2026-10-19).** Aaron compared the sheet with what he did and found it accurate:
288 of 288 tray positions in the slot and corner he set, 0 wrong.

**What this shows.** With tags lying in all four rotations, trays turned, pushed together and
shuffled, the 15.5j rule placed every tray in every still. Taken forward into the app (#220).
Not shown: the outline against a measured tray edge; fewer than 12 trays; the 40 mm tag (offset
learned with 30 mm tags); trays with plants, and A1 holding anything but the tag. The answer was
checked by eye after the analysis, not fixed before it.

![Eight layouts with tags in all rotations, every tray placed](figures/15.5k/rotations-8-layouts.jpg)

*Figure 15.5k-a. The sheet named above: the first still of each of the 8 layouts, each tray outlined and labelled with its tray, slot and A1 corner. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/rotations-8-layouts.jpg`, scaled down.*

### 15.5l Shuffles through a day with scheduled capture (method written 2026-10-19, before the photos; results in round 2)

**Label: development check.** Whether trays are placed in their planned slot and corner over many
shuffles, and how steady placement is between them, with no true area.

**Question.** With trays placed from the cell A1 tag by the rule of 15.5j, unchanged, is every
tray in its planned slot and corner in every settled still through up to 21 shuffles on one day,
with photos taken by the scheduler (#60)? And how far does each placed tray centre move between
stills when nothing is moved?

**Setup** (Aaron, Tuesday 20 October 2026): the 12 trays and pots of 15.5i, tags 1 to 12 in cell
A1, lying any way round; the benchmark taped to tray 1. If the 30 mm tags are used, the 15.5h
common offset is used unchanged. If the 40 mm tags are used, the offset is learned first from one
still with gaps, as in 15.5h, and written up here before the first shuffle. The scheduler interval
is Aaron's choice and is recorded from the stills.

**The known answer, fixed before the moves.** 21 layouts drawn by `shuffle_maps.py` (seed
20261020), committed as `sessions/shuffle-maps-2026-10-20.json` in 64ba49e before any tray was
moved, and printed for Aaron (`~/Documents/shuffle-maps-2026-10-20.pdf`, 3 per page). Shuffles are
done in the order printed, 1 to 3 per hour, between 09:30 and 16:10 chamber time (07:30 to 14:10
UTC). Aaron gives the start time of each shuffle he did; the sheets, with his marks, are
photographed and kept with the raw data. A shuffle skipped or done out of order is recorded as such.

**Analysis** (`shuffle.py --any-rotation`, the 15.5j rule, offset not refitted):

1. Stills from the start of shuffle N to the start of shuffle N + 1 belong to layout N (the last
   layout runs to the end of the experiment's stills that day).
2. A still is *settled* when every tag found in it lies within 5 mm of its position in the next
   still (a decision, not a measurement: tags moved less than 0.3 mm with nothing moved in 15.5d).
   Stills that are not settled are counted as moving and left out of the placement count.
3. Reported per layout and in total: settled stills; trays in the planned slot and corner; wrong;
   tag not found; the smallest margin between the two candidates.
4. Steadiness: for each tray and layout, the spread of the placed centre over the settled stills
   (rms and max, mm). Stills in the quiet window (17:00 to 23:00 chamber time) and in the dark
   (23:00 to 09:30) are reported apart.

**Declared before the photos.** Against round 2 target 1 (15.6b): no tray in a wrong slot or
corner, and at least 95% of tray positions in settled stills placed. Anything less is reported as
it is.

**What it does not cover.** As 15.5k. One day; trays with pots and no plants; the outline against
a measured tray edge; fewer than 12 trays. Where a still is judged moving depends on the 5 mm
rule above.

**Decided on the day, before any still after layout 1 was looked at** (Aaron, 2026-10-20, issue
#236):

- **Experiment and stills.** "tray tracking 26.10.20" (folder `2026-10-20_57f74959`), restarted by
  Aaron at 07:52 UTC. Stills every 5 minutes from 07:53:07 UTC, every minute from 07:56:57 UTC.
- **Tags.** 40 mm tags 1 to 12 (36h11) in cell A1. Check still `075307_250557`: tags 1 to 12 found
  once each, no other tray ID, sides 39.4 to 40.5 mm at the calibration scale. Callipers (Aaron,
  2026-10-20): 39.95 mm across the black square, quiet zone excluded; how many tags and readings
  is not recorded. Tag size is not used by the placement rule. Calibration
  `20261014T111147292361`, lens 6.05.
- **Record of the shuffles.** Aaron writes down the time he leaves the chamber after each shuffle
  (the layout is then in place) and whether it has gaps, in a table, kept in his own log and copied
  to `shuffle-times-2026-10-20.csv`. The marked sheets are not photographed (Aaron, 2026-10-20);
  the table replaces them.
- **Offset.** Layout 1 (gaps) was already in place at the first still, so the 40 mm offset is
  learned from the layout 1 stills, as in 15.5h (FastSAM mask centres, `footprint.py --common`),
  and fixed before any later still is looked at. **Layout 1 is the learning layout and is left out
  of the placement count; shuffles 2 to 21 are the test.**
- **Gaps and touching.** Odd shuffles with gaps between the trays, even shuffles pushed together
  within rows. Every count in step 3 of the analysis is reported for each condition apart.
- **Timing.** Shuffles about every 10 minutes, as Aaron's other work allows; not all 21 may be
  done. Layout boundaries are found from the stills (where the tags move); Aaron's start times are
  a cross-check, and a disagreement is reported.
- **Missing tags.** Every still with a tag missing that is found in the stills around it is looked
  at and labelled *person in frame* (something visibly covers the tag) or *not found, nothing in the
  way*. Only the second counts against the 95% target; the first is counted apart. The 5 mm rule
  is unchanged; a tag missing from a still or from the next still is left out of that comparison
  (decided before the first run of `shuffle_day.py`). Layout N runs from Aaron's leave time after
  shuffle N to his leave time after shuffle N + 1; the stills of a move fall at the end of the
  layout before it and drop out as not settled. How often and for how long a person hides tags, and whether a missing tag ever
  led to a wrong placement, is reported for the app port (#220).

**The 40 mm offset, learned before the first shuffle was looked at.** Layout 1 is the 6 stills
`075307_250557` to `080057_595732` (07:53 to 08:01 UTC; every tag within 0.2 mm of the first still;
the next still, `080157_571787`, has 8 tags and moved). Session file `sessions/2026-10-20.json`,
record `session-2026-10-20.csv`. `fastsam.py --session 2026-10-20 --name oct20-learn --margin
1.15` placed 12 of 12 trays in all 6 stills (one still needed the fallback for 2 trays);
`track.py`; then `learn_offset.py track-oct20-learn.csv`. For each tray, the tag-to-mask-centre
vector is put in the frame `place_any_rotation` uses (A1 at SW, turned by the tilt only, reversed
where layout 1 has A1 at NE). The corner is taken from the shuffle map, the known answer for
layout 1. Three tags do not lie the 30 mm way round (trays 2 and 9 turned 180, tag 8 turned 90).

| | Offset (right, up), mm | Trays from it, mm |
|---|---|---|
| 40 mm, 20 October (12 trays, 6 stills) | (-104.0, -141.6) | median 4.4, max 9.6 (tray 9) |
| 30 mm, 15.5h, for comparison | (-107.8, -149.1) | max 18 |

Within layout 1, each tray's offset spreads at most 1.0 to 7.9 mm across the 6 stills, except tray 1
(19.5 mm; it carries the benchmark, not looked at). The offset is fixed as tray type
`4x5 40 mm tag in A1` in `shuffle.py` and is not refitted.

**Anomaly: a capture record with no image.** `rig.db` holds capture 725, taken_at
2026-10-20T11:00:48.405213 UTC, in this experiment, path `.../110048_405213`, with lens position 1.0,
exposure 20000 us, no calibration, no validation, flags "focus not locked" and "no calibration". No
image or sidecar file exists, and the gallery does not show it. The scheduled stills either side
(`105957_604718`, `110057_592292`) are normal (lens 6.05, focus locked). Its source is not known
(Aaron, 2026-10-20: possibly the scheduler). Left out of the analysis; nothing in the experiment
folder or `rig.db` was changed.

*Cause, found 2026-10-22 (#241).* The record was written by a unit test, not by the rig. A
scheduler thread started by a test outlived it and wrote into the live `rig.db` (#253, fixed by PR
#254, merged 2026-10-21 13:17 UTC). The evidence, read from `rig.db` without changing it:
lens 1.0 and exposure 20000 us are the synthetic camera's defaults (`camera.py`); `camera_events`
logs "synthetic camera could not be opened (test switch)" 1.5 s before the record; no
`scheduled_photo` slot points to it. The leaked thread saved its image in the test's temporary
folder, which is why no file exists. The rig saves the image before it writes the record, so a
failed save in real use leaves no record. Six records carry these values (captures 517, 536, 725,
912, 1933, 1935), all from before the fix; they are the only 6 of 2080 with no image on disk. They
are bogus and are left in `rig.db`, to be ignored by any analysis (Aaron, 2026-10-22). No guard is
built.

**Changed after the first two runs of `shuffle_day.py`, before the results below.** Run 1 split
layouts at Aaron's leave minute and put 3 stills, taken 2 to 3 s before the minute he wrote,
into the layout before; run 2 matched each move to the nearest leave time within 180 s and missed
shuffle 14 (its move ended 238 s after the time written). As run, each shuffle in order takes the
unused move (a run of stills not settled) whose end is nearest its leave time, within 600 s; a
move no shuffle takes starts no layout. The placement rule, offset and settled rule did not change.

**Results (20 October 2026), before Aaron's check of layouts 3, 11 and 12.** `shuffle_day.py
--experiment "tray tracking 26.10.20" --until 2026-10-20T13:31:00`: 336 stills, `075307_250557` to
`133057_624157` (one record with no image left out, above). Output
`shuffle-day-2026-10-20_57f74959.csv`, printout `~/scratch/round2-shuffles/run3.txt`, a picture of
the first settled still of each layout `~/scratch/round2-shuffles/layout*.jpg`, a crop of every
missing tag `missing-*.jpg`. 20 shuffles were done (21 not); every one was found in the stills, the
layout in place 2 s before to 4 minutes after the time Aaron wrote, except 20b (9 minutes before:
Aaron's note says it was started 15:20 and completed 15:30). One move matched no shuffle
(`123257_585386`, 1 still, during layout 19; not looked at).

| Counted layouts (2 to 19, 20b) | Gaps (9 layouts) | Touching (10 layouts) | All |
|---|---|---|---|
| Tray positions in settled stills | 1884 | 1344 | 3228 |
| In the planned slot and corner | 1767 | 1275 | 3042 |
| Wrong against the map | 76 (layouts 3, 11) | 63 (layout 12) | 139 |
| Tag not found: person in frame | 41 | 3 | 44 |
| Tag not found: nothing in the way | 0 | 3 | 3 |
| Smallest margin between the two candidates | 184.0 mm | 103.4 mm | 103.4 mm |

Layout 20a (not as planned, counted apart): 15 positions in 3 settled stills, 15 as the map, 21 not.

- **Wrong against the map.** Each holds in every settled still of its layout with a margin of at
  least 186 mm. Layout 3: trays 1 and 10 exchanged (North 4 and 5); tray 1 carries the benchmark,
  which the picture shows in North 4, where the rig placed it. Layout 11: trays 4 and 10 exchanged
  (South 5 and 6), the tray in South 6 with A1 at NE, not SW. Layout 12: 7 trays in their planned
  slots turned 180 from the map. In all three pictures each tag lies where the rig places it.
  Whether the trays were laid out as the map is not recorded (Aaron records times and gaps only);
  Aaron's check of the pictures is below.
- **Missing tags.** 47 of 3228 positions. 44 are covered: an arm or head, the clipboard, a tablet,
  a phone and a blue folder laid on trays 1 and 3 for 17 to 18 stills in layout 19 (Aaron's
  supervisor in the chamber). 3 (trays 3, 5 and 7 in `115457_578163`, layout 18) are uncovered but
  blurred by movement: Aaron is in the frame and the trays moved during the exposure, less than
  5 mm between the stills either side. Counted as *not found, nothing in the way*, as declared;
  in that still Aaron is in the chamber, fully blocking several trays (Aaron, 2026-10-20), so it is
  a poor example of a tag missed with nothing in the way.
- **Placed.** Of the 3184 positions not covered, 3181 placed (99.9%), 3 not found.
- **Steadiness** (228 tray layouts, settled stills, all daytime with people in and out): rms of the
  placed centre median 0.27 mm, max 2.0 mm; largest single distance from a tray's mean 5.0 mm
  (layout 18, tray 6). No quiet or dark window was photographed.

**Against round 2 target 1, as declared.** At least 95% placed: met (99.9%). No tray in a wrong
slot or corner: not met against the map (139 positions in 3 layouts), pending Aaron's check.

**Aaron's check (2026-10-20).** Aaron looked at the pictures of layouts 3, 11 and 12 and recorded
what was laid out (`shuffle-times-2026-10-20.csv`, notes): layout 3, tray 1 was in North 4, not
North 5; layout 11, trays 4 and 10 were exchanged (tray 4 in South 6, tray 10 in South 5); layout
12, trays in the planned slots, trays 1, 4, 6, 8 and 10 with A1 at NE instead of SW and trays 9 and
11 at SW instead of NE. Each is what the rig found, tray by tray. Against what was laid out: 3042
+ 139 = 3181 of 3184 uncovered positions in the planned (as laid out) slot and corner, **0 wrong**,
3 not found (blurred by movement).

**What this shows.** Over 19 counted layouts through one day, 9 with gaps and 10 touching, the 15.5j
rule with the 40 mm offset learned once from layout 1 put every found tray in the slot and corner it
was in, in every settled still, including the 3 layouts that differed from the map, which it
caught. Each placed centre held within 2.0 mm rms while nothing moved. Hidden tags were all people
or objects in the frame, except 3 blurred by movement. Not shown: night or quiet hours, plants, A1
holding anything but the tag, fewer than 12 trays, the outline against a measured tray edge. The
mismatches were checked by Aaron from the pictures after the analysis, not recorded at the time.

**Quiet and dark windows, planned before the stills (Aaron, 2026-10-20).** The experiment keeps
running overnight unchanged (one still per minute, layout 20b, chamber closed) until 09:30 chamber
time on 21 October, for the steadiness of step 4 in the quiet window (17:00 to 23:00) and the dark
(23:00 to 09:30). Disk before: 843 GB free; the experiment held 1.8 GB in 380 stills (about 4.8 MB
each), so about 1150 more stills need about 5.5 GB. Analysed with `shuffle_day.py`, the stills
after the layout 20b move all belonging to layout 20b unless a move is found; results added here.

*Overnight analysis, decided 2026-10-21 at 06:50 UTC, before any overnight still was looked at*
(only the tag cache was being filled). Stills from the 20b move to 07:30 UTC (09:30 chamber time),
1372 stills in the experiment at 06:47 UTC with no minute missed. Aaron (2026-10-21): the lights
come up from about 09:00 and reach full light about 09:30 chamber time.

- **Windows** (chamber time, UTC+2): *day* to 17:00 on 20 October; *quiet* 17:00 to 23:00;
  *dark* 23:00 to 09:00; *light coming up* 09:00 to 09:30, reported apart from the dark. Each
  still's mean brightness (grey level, 0 to 255) is recorded, so when the lights changed is
  read from the stills, not assumed.
- **Tag detection per window, over every still**, settled or not: stills with all 12 tags, the
  tags found per still (min, median), each tray's misses. A still with no tag found cannot be
  judged settled, so detection is counted over all stills, not only the settled ones.
- **Placement and steadiness per window**, settled stills only, as for the day: right, wrong, not
  found; the rms and max of each tray's placed centre about its mean *within that window*, and
  the largest distance between a tray's mean in one window and in the next.
- Nobody entered the chamber overnight as far as is known; any move found is reported, not
  explained.
- **Ended early** (Aaron, 2026-10-21, before the results): Aaron stopped the experiment at
  07:04:17 UTC (09:04 chamber time) and called the test done; the last still is `070359_857510`.
  The *light coming up* window therefore holds only the few stills from 07:00 UTC to the stop.

**Overnight results (21 October 2026).** `shuffle_day.py --experiment "tray tracking 26.10.20"
--until 2026-10-21T07:05:00` then `overnight.py shuffle-day-2026-10-20_57f74959.csv`; outputs
`shuffle-day-2026-10-20_57f74959.csv` (replacing the day's file; layouts 1 to 20a unchanged,
20b now runs to the stop), `overnight-2026-10-20_57f74959.csv` (one row per still),
printouts `~/scratch/round2-shuffles/run4.txt` and `overnight.txt`, timeline
`overnight-timeline-2026-10-20_57f74959.png`. Layout 20b: 1066 stills, `132057_582161` to
`070359_857510`, one per minute with no gap; two extra stills at 07:03:49 and 07:03:55 UTC, just
before the stop, source not recorded. No move was found in layout 20b.

- **When the lights changed, from the stills.** Mean brightness 105.3 to 105.9 until 23:27:57 UTC,
  falling slightly over the last minutes; 0.2 to 0.3 from 23:28:57 UTC (01:29 chamber time) to
  07:00:59 UTC; 89.4 at 07:01:59 and 104.1 to 104.7 from 07:03:49 UTC (09:02 to 09:04 chamber time).
  The change each way took under a minute, with no stills in between. The chamber's dark period
  is therefore about 01:29 to 09:02 chamber time, not 23:00 to 09:30 as assumed in the method; the
  windows were kept as declared and the times are reported as found.

| Window (chamber time) | Stills | All 12 tags found | No tag found | Settled | Right, wrong, not found |
|---|---|---|---|---|---|
| Day (to 17:00) | 100 | 100 | 0 | 100 | 1200, 0, 0 |
| Quiet (17:00 to 23:00) | 360 | 360 | 0 | 360 | 4320, 0, 0 |
| Dark window (23:00 to 09:00), lights on to 01:29 | 148 | 148 | 0 | 147 | 1764, 0, 0 |
| Dark window, lights off | 452 | 0 | 452 | 0 | (none judged) |
| Light coming up (09:00 to 09:04) | 6 | 5 | 1 (lights still off) | 4 | 48, 0, 0 |

- **Detection.** Every lit still found all 12 tags (613 of 613 in layout 20b after its move);
  every still with the lights off found none (452 of 452). There was no still at an in-between
  light level, so how detection fails as light falls is not measured.
- **Steadiness within each window** (rms of each tray's placed centre about its mean): median 0.27
  mm (day), 0.26 (quiet), 0.25 (lit part of the dark window), 0.28 (light coming up); largest
  single distance 2.38 mm (tray 10, quiet, 360 stills).
- **Between windows** (each tray's mean centre): day to quiet max 0.10 mm, quiet to the lit part of
  the dark window max 0.11 mm; **evening, before the lights went off, to the morning after 7.5
  hours of darkness: median 0.32 mm, max 0.65 mm (tray 9)**, from 4 morning stills.

**What this shows.** Through about 18 hours with nothing moved, including 7.5 hours of darkness,
each tray's placed centre stayed within 0.65 mm of its evening position, and all 12 tags were found
in every lit still. With the lights off the camera sees no tags at all, so night stills carry no
tray data; the app must report them as too dark, not as trays missing. Not shown: an in-between
light level; more than one night; the morning sample is 4 stills.

![Brightness and tags found per still overnight](figures/15.5l/overnight-timeline.png)

*Figure 15.5l-a. The overnight timeline named above, one point per still from the 20b move to the stop: mean brightness (black, top) and tags found (blue: all 12, red: fewer; here 0 with the lights off), window lines quiet, dark, light. Copied into `docs/figures/` on 2026-10-23 from `~/scratch/round2-shuffles/overnight-timeline-2026-10-20_57f74959.png`.*

### 15.5m Time to read one photo for trays (issue #222, development check, 2026-10-21)

*Development check.* How long the app takes to read one photo for its trays, to decide whether
every photo can be read within the one-minute photo interval.

- **Method.** `tags.detect_tags` timed twice on one still of 20 October with 12 tray tags
  (`experiments/2026-10-20_57f74959/stills/2026-10-21/070359_857510.jpg`), on the rig's Pi 5 with
  nothing else running; then `tray_readings.read_photo` (decode, tag search, placement, database
  write) timed once on each of 24 stills of the same experiment, 07:58 to 08:21 UTC on 20 October,
  against a copy of `rig.db`.
- **Result.** Tag search 8.9 s and 9.0 s, JPEG decode 0.4 s. The whole reading took 9.6 s to
  12.5 s per still over the 24 stills.
- **What it covers.** Tags and tray placement only, with the camera idle. Not covered:
  segmentation (#74), which adds to the time; reading while a photo is being taken. Not measured:
  whether reading delays a scheduled photo taken at the same time (both use the Pi's processor).
  Slowing the schedule when reading falls behind is #251.

### 15.6 Round 1 review

Covers what was found, what surprised us, which phase it sends work back to, and the targets for
round 2. The segmentation part is 15.6a. The trays, tags and tracking part (15.3 to 15.3e, 15.5c,
15.5d, 15.5f to 15.5k) is 15.6b (issue #217). 15.5l is the method of a test run after the review; its results belong to round 2.

### 15.6a Segmentation (issue #161, written 2026-10-16)

From the existing results only (15.5, 15.5b, 15.5e, and the colour gain readings of 15.3d); no
camera, no new analysis. Phase names are the CRISP-DM phases of the round 1 plan (Business
understanding, Data understanding, Data preparation, Modelling, Evaluation, Deployment). The
round 2 targets at the end are Aaron's decisions.

**Accuracy table.**

| What | Label | Result | Raw data | Code |
|---|---|---|---|---|
| Red solids, 4 shapes of 51.6 to 78.5 mm², 92 stills | reference comparison | mean error -20.7% (flat circle) to +39.4% (prism); range -32.1% to +83.2% | stills of experiments `2026-10-12_631bb6b5`, `2026-10-15_83acd97d`, `2026-10-15_44a9e96e`; `experiments/round1-benchy/results.csv` | `benchy.py`, 68ea0ad (#155), record 40c0792 (#160) |
| Rosettes, repeat photos with nothing moved, 9 groups | development check | SD 0.02% to 0.79% of the mean | as above | as above |
| Rosettes, all slots and turns, 92 stills | development check | SD 1.5% (NE) to 3.6% (SW); slot means differ 3.8% (NE) to 13.1% (SW) | as above | as above |
| Rosettes against the photogrammetry mesh | development check | mesh 10.2% (NE) to 38.7% (SW) above the rig; neither known to be right | `experiments/round1-benchy-mesh/` | `mesh_area.py`, 0d6c181 (#208) |
| Real leaves, flat, on blue trays, 27 readings | reference comparison | mean -2.49%, SD 3.15, range -9.10% to +3.43% | `/var/lib/npec-rig/experiments/2026-10-15_44a9e96e/`, scans in `experiments/round1-leaves/scans/` | `leaves.py`, `scan_area.py`, 2b4f8e3 (#163) |
| Real leaves on a black sheet 3 to 10 mm above the tray, 11 slots x 2 sides | reference comparison | top +2.99% (SD 2.26), underside +2.45% (SD 2.47) | as above | as above |

**What was found.**
1. The chain runs end to end on the benchmark and on real leaves: photo, colour threshold,
   pixels to mm², a number per object, with no failed stills (92 benchmark, 32 leaf stills).
2. Flat real leaves on blue trays read 2.49% small on average (SD 3.15). This is the closest
   result to what experiments will measure.
3. Repeating a photo with nothing moved changes the rosette areas by under 0.8%. Moving the
   object to another slot changes them by 3.8% to 13.1%. Position, not the photo, sets the spread.
4. Small flat red shapes read small in every slot (circle -20.7%, sphere -16.4% on average).
   Likely cause, not measured: the threshold leaves out the blurred edge, and at 50 to 80 mm²
   most pixels are edge pixels (expected in 15.1).
5. Rosette height alone makes their tops read 3.4% to 4.7% large (0.145% per mm, section 4). That
   is close to the 5% final target before any segmentation error is added.

**What surprised us, and which phase it sends work back to.**

| Surprise | Numbers | Back to |
|---|---|---|
| Tall objects show their sides toward the row ends | prism up to +75.5%, cylinder up to +44.4%; height alone predicts 1.7% to 2.2% | Business understanding: what the area of a tall plant means when its sides are seen (plant height is a stretch goal, Phase 1). Parallax correction stays deferred: no measured depth source (CLAUDE.md evidence gates) |
| The SW rosette is wider than its calliper diameter on two instruments | calliper 38.68 mm; rig 41.2 to 43.6 mm; mesh 41.00 mm | Data understanding: the reference figure, not segmentation, is the suspect. Re-measure with several readings |
| The rosettes' true area is unknown and the two instruments differ widely | mesh 10.2% to 38.7% above the rig | Data understanding: the benchmark has no reference area for its leaves |
| The background under a leaf changes its area | same leaves about 2.5% small on blue, 2.5% to 3% large on black; lift explains 0.4 to 1.5 of the 5 to 5.5 points | Modelling (how edge pixels pass the green test). Experiments use blue trays only, so this does not apply to them |
| Leaves shrink while being measured | 4.6% to 7.5% in 16 minutes between scans | Data understanding: the known area of a cut leaf is not stable; the reference must be taken closer in time to the photo |
| The white balance gains drift with nothing moved | red 1.994 to 2.012 (0.9%), blue 1.620 to 1.633 (0.8%) in 30 minutes; exposure, gain and lens unchanged | Data preparation: the colour going into the threshold is not fixed. Effect on area not measured |
| Setup, not threshold, breaks the leaf count | touching leaves merge; a leaf next to the benchmark lost 5.4% to 15.9%; pale midribs missed | Data preparation: how leaves are split between trays and objects |

**Methods dropped, with their numbers.**
- Naming the benchmark corners from the least round red piece: wrong by a quarter turn in 6 of
  92 stills. Replaced by orienting from the largest rosette (0 wrong).
- The threshold check (recomputing the benchmark areas at other colour cut-offs): dropped
  (Aaron, 2026-10-15), since real leaves read about 2.5% small with the round 1 threshold.
- Leaf identity by shape match against the scans: agrees with Aaron's record in 26 of 30; the
  record is used.
- The first leaf run, which used the end slots' boxes: cut the black sheet at South 1 and
  South 6; replaced before the results.

**Targets for round 2 (Aaron decides).**

1. **Real leaf area: every flat leaf reading on a blue tray within 10% of its known area**
   (Aaron, 2026-10-16). Round 1 met this in 27 of 27 readings of leaves lying on their own
   (range -9.10% to +3.43%), against the known area read off the line between the two scans
   (15.5b, an assumption; against the before scan the readings are about 2 points lower). The 3
   readings beside the benchmark on North 3 (-5.42%, -10.4%, -15.89%) are left out; 2 of them
   miss 10%. How round 2 checks this target is not yet decided. The final 5% target is taken up
   in round 3 with the per-slot bands on plant area.
2. **White balance: measure first** (Aaron, 2026-10-16). Benchmark green and red area against
   the red and blue colour gains on the 123 saved stills of the unattended run (15.3d), no camera
   needed. Fixing the colour balance for an experiment, the way focus is fixed, is decided from
   that result. *Replaced 2026-10-19 (Aaron):* no separate white balance study. The round 2 run
   measures area jumps between photos with nothing moved (#223), which include any effect of the
   gain drift; every photo records its gains, so they are checked against the jumps only if the
   run shows jumps.
3. **Benchmark plants of known area** (Aaron, 2026-10-16). Aaron gets benchmark plants with known
   surface areas from the supervisor, from the week of 19 October; round 2 measures them on the
   rig against those areas. To check when they arrive: whether the known figure is the area seen
   from above (what the rig measures) or the full leaf surface, which is larger for any leaf not
   lying flat. The current benchmark's rosettes stay a repeatability check; the SW calliper
   diameter stays open.
4. **Tall objects at the row ends: left for later** (Aaron, 2026-10-16). No round 2 work and no
   target. Recorded as open; parallax correction stays deferred until a measured depth source
   exists.

Not made round 2 targets, recorded as open: the edge loss on small flat shapes, the blue against
black background gap (experiments use blue trays only), the shrinking of cut leaves between
scans, and leaves that touch or lie next to another green object (part of tray splitting, 15.5c).

### 15.6b Trays, tags and tracking (issue #217, written 2026-10-19)

From the existing results only (15.3 to 15.3e, 15.5c, 15.5d, 15.5f to 15.5k); no camera, no new
analysis. Phase names as in 15.6a. The round 2 targets at the end are Aaron's decisions. Every
result here is a *development check*: trays and tags found, placed or followed, with no true
area. The known answers are the recorded moves (15.3, 15.5f, 15.5h) and the shuffle maps posted
on #213 before the stills (15.5i), not an independent measurement. All stills: calibration
`20261014T111147292361`, validation `20261014T111253582634`, lens 6.05.

**Accuracy table.** Raw data files are in `experiments/round1/` and `experiments/round1-trays/`;
the stills are in the rig's photo folders under `/var/lib/npec-rig/`.

| What | Result | Raw data | Code |
|---|---|---|---|
| 20 mm paper tray tags, the rig's frozen detector settings (15.3b, 15.3d, 15.3e) | missed 8 of 102 sightings (session 1), 47 of 171 (round 2), 165 of 1107 (one hour, nothing moved); 30 mm tags missed 1 of 171 and 1 of 1107 | experiment "tag-testing"; `tag-detector-stills.csv`, `run-2026-10-15-tags.csv` | `tag_detector_check.py`, `run_analysis.py`, 830e4da (#156) |
| The same tags, finer bit sampling (setting C, 15.3c to 15.3e) | missed 0 of 102, 0 of 171 and 0 of 1107; same time per still (4.19 s); calibration and corner tag corners 0.000000 px from the frozen settings (1043 tags, 7 stills) | as above, `tag-detector-corners.json` | as above; adopted for tray tags in a6588c8 (#192) |
| FastSAM tray splitting on the Hailo-8, empty trays, 15 October (15.5c, 15.5d) | 2078 of 2112 trays measured right (98.4%), 31 more patched; 159 of 176 stills all right; gaps 396 of 396 | `fastsam-full176*.csv`, `track-full176*.csv` | `fastsam.py`, `track.py`, 2e532a9 (#164), e523a45 (#171) |
| Tray position spread with nothing moved, 15 October (15.5d) | step 1 rms 1.8 mm, max 6.3 (120); one hour rms 4.0 mm, max 48.8 (1442, after removing 7 positions over 50 mm off) | `track-full176.csv` | `track.py`, e523a45 |
| 20 mm edge tag lands on its own tray (15.5c) | 804 of 852 (94.4%) right, 25 right but merged, 23 on no tray, 0 on the wrong tray | `edge-tags.csv` | `edge_tag_check.py`, a6588c8 |
| FastSAM with pots in the wells, edge tags naming trays, 19 October (15.5f) | gaps 226 of 228 trays; touching 825 of 1476 (56%) raw, 1101 (75%) after patches, 0 of 123 stills all right | experiment "pots-2026-10-19"; `fastsam-pots19*.csv`, `track-pots19*.csv` | `fastsam.py`, `track.py`, a9f9d7b (#213) |
| FastSAM with pots, cell A1 tags naming trays (15.5h) | gaps 222 of 228; touching 19 of 36 (53%) raw, 27 of 36 after patches | `fastsam-cell19*.csv`, `track-cell19*.csv` | as above |
| Tray placed from its tag, one offset per tray, against FastSAM's mask centre (15.5g, 15.5h) | edge tags: median 20.8 mm with gaps, 23.1 touching, max 170.2; cell tags: median 18.5 with gaps | `footprint-pots19.csv`, `footprint-cell19.csv` | `footprint.py`, a9f9d7b |
| Tray placed from its cell A1 tag, one common offset for every tray (15.5h) | all 264 tray positions placed in 22 stills; against FastSAM's mask centre median 8.4 mm with gaps (95th percentile 17.3, max 32.3, 102 positions), 11.4 mm touching (19) | `footprint-cell19-common.csv` | `footprint.py --common`, a9f9d7b |
| The same, through 5 random shuffles plus one repeat, turn from the tag heading (15.5i) | 197 of 216 tray positions in the planned slot and turn: tray 6 wrong in 18 of 18 stills (its tag lay 180 degrees round), tag 1 not found once | experiment "simple segmentation test" (`2026-10-19_ad4876e5`); `shuffle-2026-10-19_ad4876e5.csv` | `shuffle.py`, a9f9d7b |
| The same stills, turn from the slot grid, tag in any rotation (15.5j) | 215 of 216 right, 0 wrong, tag 1 not found once; the other candidate at least 152.4 mm further from a slot | `shuffle-2026-10-19_ad4876e5-any.csv` | `shuffle.py --any-rotation`, 81c86ff (#217) |
| The same rule, tags in 0, 90, 180 and 270 degree rotations, trays turned, pushed together and shuffled, 8 layouts (15.5k) | 288 of 288 tray positions in the slot and corner Aaron set (checked by Aaron after the analysis); candidates at least 157 mm apart | `shuffle-2026-10-19_ad4876e5-rotations.csv` | as above |

**What was found.**
1. The chain from photo to a named tray in a slot runs end to end on 176 stills of empty trays
   and on 182 stills of trays with pots, on the Pi 5 and Hailo-8, with no failed stills.
2. 20 mm paper tags are read reliably once the detector samples each pattern square more finely
   (setting C): 0 misses in 1380 sightings against 220 with the frozen settings, at the same time
   per still, with the calibration corners unchanged. Tray tags now use it (#192).
3. With gaps between trays, FastSAM splits them with or without pots (396 of 396 trays right
   empty, 222 to 226 of 228 with pots). With trays touching it splits empty trays (15 October) but not trays
   with pots (19 October, 53% to 56% raw).
4. A 30 mm tag lying flat in the empty cell A1 places its tray with no splitting at all: one
   offset common to every tray puts the outline on the tray in every still checked by eye,
   touching or not. Taking the tray's turn from the slot grid rather than the tag heading, it
   placed 215 of 216 tray positions through five random shuffles (15.5j), and 288 of 288 with
   tags in all four rotations, trays turned, pushed together and shuffled (15.5k).
5. Where nothing moves, a tray's position repeats to about 2 mm rms (empty trays and pots, gaps).

**What surprised us, and which phase it sends work back to.**

| Surprise | Numbers | Back to |
|---|---|---|
| The tag design taken forward is not the one decided | decided: 20 mm, 3D printed, on the tray's outside edge (Aaron, 2026-10-15); taken forward: a 30 mm tag lying in cell A1, which keeps A1 free of plants | Business understanding: where the tray tag sits, its size, and whether one cell per tray can stay empty |
| Pots in the wells stopped FastSAM splitting touching trays, and the tag was ruled out as the cause | touching, raw: 98% of trays right empty (15 October), 56% with pots and edge tags, 53% with pots and cell tags | Modelling: why FastSAM sees three touching trays with pots as one object (traced on 2 stills only) |
| One tag lying the other way round in its cell moved its tray one slot, with no warning | tray 6 wrong in 18 of 18 stills; nothing in the result marked it | Modelling: operators will not follow a rule on which way round a tag lies (Aaron). Fixed in 15.5j by taking the turn from the slot grid: 215 of 216, 0 wrong |
| A paper edge tag turned on its tray between steps | tray 14's tag turned about 11 degrees; its placement then about 61 mm off | Data preparation: tags must be fixed to the tray (3D-printed tags, #70) |
| A tag print lying anywhere in view is read as a tray | ID 29, an offcut in a waste bin at the frame edge, read in 3 to 4 of 123 stills | Deployment: discarded prints leave the chamber, or tags outside the table are ignored |
| Swaps were found by construction, not as evidence | 48 of 48 swaps found; a mask takes its tray from the tag within 60 mm, so it follows its tag | Evaluation: tracking is judged by false moves and position spread, not by swaps found |
| One common offset sits closer to FastSAM's masks than each tray's own learned offset | median 8.4 against 18.5 mm with gaps | Evaluation: not explained. Neither is checked against a measured tray edge |
| The tray outline from the blue threshold reads 2% long north to south | 373.6 mm against 366.0 by tape; east to west 306.0 against 305.0 | Data understanding: not explained, recorded (15.5c) |

**Methods dropped, with their numbers.**
- Slot from the tag alone, nearest slot centre (15.5c method A): each tray on its own slot in 6
  of 33 stills; the slot centres come from where the calibration sheets lay, not from the trays.
- Blue threshold (15.5c method B): 0 of 33 stills passed; 40 of 396 trays were one shape of one
  tray. Methods C to E (built on B) were not run; FastSAM (F) was added instead.
- FastSAM tray splitting (15.5c to 15.5h): 53% to 56% of touching trays right with pots, raw.
  Dropped for placement from the cell tag (15.5h). With it go the three patches of 15.5d and the
  open question of 15.5d's slot reference, both of which existed only for FastSAM.
- Edge tags for placing a tray (15.5g): offsets up to 49.7 mm apart between trays, and a paper tag
  that turned about 11 degrees. The cell tag's offsets lie within 18.1 mm.
- One learned offset per tray (15.5g, 15.5h): replaced by one common offset (median 8.4 against
  18.5 mm from FastSAM's masks with gaps).
- The tray's turn from the tag heading (15.5i): 18 of 216 wrong, all from one tag lying 180
  degrees round. Replaced by the turn from the slot grid (15.5j, 0 wrong).
- The 20 mm paper tag with the frozen detector settings: 220 misses in 1380 sightings; replaced by
  setting C for tray tags (#192).

**Targets for round 2 (Aaron decides).**

1. **Tray placement: no tray in a wrong slot without a warning, and at least 95% of tray
   positions placed** (Aaron, 2026-10-19). A tray that is not placed is shown as not placed.
   Checked on the round 2 multi-day run. Round 1, cell tag: 197 of 216 with the turn from the
   tag heading (15.5i, 18 wrong with no warning); 215 of 216 with the turn from the slot grid
   (15.5j, 0 wrong, 1 tag not found), which meets both parts on those 18 stills. This is the
   success rate left open in 15.5c and 15.5d (moved here from #171).

2. **Tray tag: about 40 mm, lying roughly centred in cell A1** (Aaron, 2026-10-19, being prepared).
   Replaces the 20 mm edge tag for round 2; A1 holds no plant. Not yet tested: each print is
   measured with callipers, and the common offset of 15.5h (learned with 30 mm tags) is learned
   again for the new tag before it is used.

3. **Tags in any rotation** (Aaron, 2026-10-19): placement must work with the tag lying any way
   round, A1 at the south-west or north-east, since operators will not follow a positioning rule.
   Done for 12 trays: 15.5j, and 15.5k with tags in all four rotations (288 of 288).

Still to be decided at the review: the outline against a measured tray edge.

## 16. Round 2 run: the potato experiment (issue #221, method written 2026-10-22, after the run started, before any analysis)

**Label: development check.** How steady each tray's readings are from one photo to the next over
several days, how often each tray's tag is found, and whether the rig follows the trays through
shuffles, with no true area. The results are written up under issue #223.

**When this was written.** The run is the experiment "Potato Plants v001", which started at
08:40:51 UTC on 22 October 2026 (Aaron decided that morning that it is the Round 2 run). This
method was written later the same day, from the first photos' records only: no result of the run
had been looked at. An earlier draft (2026-10-19, two parts, no plants, 20 mm edge tags) is replaced
by this one.

**Questions.**
1. **Steadiness.** With nothing moved, how much does each tray's reading change from one photo to
   the next? Today the reading is the tray's placed centre; area is added when the green-area
   segmenter (issue #74) exists.
2. **Tag detection.** In what share of photos is each tray's tag found, per tray, per day and per
   window of the day?
3. **Tray tracking.** After each shuffle, is every tray read in the slot and A1 corner its shuffle
   map gives?

### 16.1 Setup

- **Experiment** "Potato Plants v001" (id 18, folder `experiments/2026-10-22_df206967`), one photo
  every 60 s from 08:40:51 UTC on 22 October. Calibration `20261022T072523939958`, validation
  `20261022T072759980696` (Validated 2026-10-22), lens position 6.05, all as recorded in each
  photo's `capture` row.
- **Trays.** 12 trays of 4 x 5 cells in portrait, one 40 mm tag in cell A1 each (IDs 1 to 12),
  in any rotation. Trays 1 to 7 hold potato plants, for the collaborator's own experiment. Trays 8
  to 12 hold black pots and no plants (Aaron, 2026-10-22). The plastic benchmark "Benchy Yellow-4"
  is taped to tray 8 for the run, from a time to be noted in the events log.
- **The still scene** is trays 8 to 12: nothing in them grows, so a change in their reading
  between two undisturbed photos is the rig's own error. Trays 1 to 7 are reported apart: their
  change includes growth and leaf movement, which nothing in this run measures apart.
- **The rule of the run:** the lens is not moved, and calibration and validation are not redone
  while it runs (operator guide; a run that needs either is stopped and the change noted).
- **Disk.** The stills average 5.6 MB (22 stills, 22 October). At one a minute that is about 8.1
  GB a day; 838 GB were free, so the disk lasts about 100 days.

### 16.2 Shuffles and the events log

- **Shuffle maps.** `experiments/round2-run/shuffle_maps.py` draws 12 maps from seed 20261022
  (`sessions/shuffle-maps-2026-10-22.json`, committed before any tray was moved). Each puts trays 1
  to 7 in 7 of the 8 middle slots (North and South 2 to 5), as the collaborator's experiment
  prefers, and trays 8 to 12 in the others, with cell A1 at the south-west or north-east corner;
  no tray stays in its slot from one map to the next. **Map 0** is the layout at the start, not
  drawn but read by the rig (tray readings) from the still of 09:11:53 UTC: every one of the run's
  32 photos from 08:41:20 had the trays in those slots, one (08:55:53) missing tray 2. Printed in
  black and white, one per page;
  the PDF that was printed is committed beside the JSON (`sessions/shuffle-maps-2026-10-22.pdf`).
  Running the script again refuses to change the committed answer: it only writes the PDF again,
  and stops if its layouts differ from the JSON.
- **Who and when.** The collaborator shuffles about 3 times a week, within the shuffling window
  (PLAN.md, Round 2): 09:30 to 16:10 chamber time. Each tray is ticked on the map when it is in
  place; the date and the times the shuffle started and finished are written at the top (Aaron,
  2026-10-22: no time per tray). The maps come back to Aaron, who posts the times on #221; the agent
  converts chamber time to UTC (UTC+2 to 24 October, UTC+1 from 25 October).
  Each post is copied as written into `sessions/chamber-times-2026-10-22.csv` (chamber time);
  `chamber_times.py` makes the UTC shuffles and events files from it, and stops, naming the row,
  on a finish before its start, a shuffle time outside 09:30 to 17:00, an unknown map, a map used
  twice, or shuffles out of order or overlapping (added 2026-10-22, before the first shuffle).
- **Events log.** Anything else that happens in the chamber (door opened, a tray moved or watered
  outside a map, the benchmark taped on) is posted on #221 with the local time.
- The collaborator is named in no record of this run (Aaron, 2026-10-22).

### 16.3 Light, movement and undisturbed pairs

- **Light is read from the photos, not the clock.** A photo is *dark* when no tag of any kind is
  found in it (status `no tags found`), *lit* otherwise. 15.5l measured the lights off from about
  01:29 to 09:02 chamber time, not 23:00 to 09:30 as PLAN.md assumed, so a clock window would
  count lit photos as dark. Dark photos are kept and counted apart.
- **Movement is by the clock.** Trays may be moved from 09:30 to 17:00 chamber time (the shuffling
  window, 09:30 to 16:10, and the 50 minutes after it). From 17:00 to 09:30 nothing is moved. Every
  photo is in exactly one of the two. Results for questions 1 and 2 are reported per movement
  window and per lit or dark.

A pair of consecutive photos is **undisturbed** when all of these hold:

1. No shuffle and no events log entry falls between the two photos.
2. Both have the same calibration and lens position, and neither has a flag (the `flags` list of
   its `capture` row, for example a lens check or a cold start).
3. Both were read with the status `read` (tags found and trays placed).
4. They are at most 2 intervals (120 s) apart: no missed photos between them.
5. No app start and no camera event falls between them: the later photo's app uptime is longer
   than the time between the two, and `camera_events` has no row between them. Cold starts and
   camera faults were measured to shift readings (6 October, lens landing).

Only undisturbed pairs are used for question 1. Other pairs are counted, with the reason.

*Changed 2026-10-22, from the code review of #265, after the first tables of the run (to about
11:00 UTC, check-in 1) had been shown to Aaron; the changes come from the review, not from those
tables, and none changes them (no pair there was 120 to 150 s apart or lacked an uptime, and no
placement was marked).* Rule 4 is
applied as at most 150 s (2.5 intervals): photos come 59.4 to 60.9 s apart, so a pair with one
photo missed between them is 119 to 122 s apart, and an exact 120 s limit kept or dropped it by
chance. Rule 5: a photo whose app uptime is not recorded leaves its pair out with the reason "app
uptime unknown", not as a restart. Question 3: a tray whose placement the app marked other than
"placed" ("close call", "two trays in one slot") is counted as *doubtful*, apart from right and
wrong, and listed.

### 16.4 Analysis

- **Data.** The rig's own tray readings (`tray_read`, `tray_reading`, issue #222), read from a copy
  of `rig.db`; scripts and results in `experiments/round2-run/`. Nothing is written into the
  experiment folder or the live `rig.db` by analysis.
- **Question 1.** For each tray and each undisturbed pair, the change in the placed centre, in mm
  (pixels over the calibration's scale at that point). Reported per tray and per window: number of
  pairs, the root mean square change and the largest. Area changes the same way, as a percentage,
  once area exists. Still scene (trays 8 to 12) and plant trays (1 to 7) in separate tables.
- **Question 2.** For each tray, per day and window: photos read, photos with its tag found, and the
  share. Photos with no tag at all (dark) are counted apart. Each photo where one tray was missed
  while others were found is listed by its time, to be looked at. For check-ins (added 2026-10-23, Aaron):
  `misses_chart.py` gives a table per tray and bar charts of the misses outside shuffles by tray ID
  and by the slot the rig last read that tray in (the tray's own slot cannot be read when its tag
  is missed; a tray moved without being seen would be counted under its old slot).
- **Question 3.** For each shuffle, every photo from its finish time to the next shuffle's start: for each tray, right (slot and corner as the map), wrong, or not found. Reported per
  shuffle; every wrong reading is listed.
- No threshold is set for what size of change matters. Results are reported as measured; any
  target is Aaron's decision, labelled as one.

### 16.5 Length, and what is still open

- **Length** (Aaron, 2026-10-22): until 5 November, the end of Round 2, with the option to extend:
  the plants will likely stay in the chamber. The Round 2 results use the photos up to the end of
  5 November (chamber time); photos after it are reported apart if the run is extended. 12 maps at
  about 3 a week last to about 19 November; the disk lasts about 100 days (16.1).
- **Benchmark time** (found 2026-10-23, Aaron confirmed): the benchmark was put on tray 8 between
  the photos of 09:32:53 UTC (black pots, no benchmark) and 09:33:53 UTC on 22 October (benchmark
  on its card, the pots taken out, a person at the frame's edge and a pot on the table), 11:33
  chamber time. Found from the green-pixel count of every photo from 09:30 to 09:59 UTC (190 to
  265 before, 972 to 1145 after, at 800 px wide) and checked by eye
  (`~/scratch/benchmark_time_check.jpg`). Aaron's own record said 11:53; the photos show no change
  then. Posted to the events log on #221.

### 16.6 Limits of the evidence (as planned)

One chamber, one camera, one lens position, one calibration. 12 trays of one kind (4 x 5, portrait),
40 mm paper tags. The still scene is 5 trays of black pots; plant growth and leaf movement are not
separated from the rig's error in trays 1 to 7. Shuffles only in the middle and end slots the maps
give, with plant trays always in the middle. Not covered: 4 x 4 and 1 x 1 trays, fewer than 12
trays, a lens moved, other chambers.

*Correction, 2026-11-02 (#327): the trays called "4x4" here are 2 x 2 trays, 4 cells and 4 plants
(Aaron, 2026-10-29). The name was a mislabel, not a measurement; the text above is left as it was
recorded.*

The method was written after the run started (see above), which is against this log's rule that
a method comes before its test. What that means: no result had been looked at, so the questions,
pairs and tables were not chosen from the data; but the run itself (trays, interval, positions)
was set before the method existed, so nothing in it was designed for these questions. The results
are development checks and are to be read that way.

### 16.7 The analysis checked on the 20 October capture (issue #223, method written 2026-10-22, before the full check)

**Label: development check.** Whether the analysis of 16.4, fed the app's own tray readings,
gives what 15.5l found on the same photos. It checks the analysis and the app's readings, not the
rig: 15.5l is the known answer.

**Data.** Experiment 16, "tray tracking 26.10.20" (folder `2026-10-20_57f74959`), 1391 photo
records. `experiments/round2-run/read_photos.py` copies `rig.db` (sqlite backup from a read-only
connection) and the calibration folder to `~/scratch/223-analysis/exp16/`, and reads every photo
with `tray_readings.read_photo` (#222) into the copy. The live `rig.db` and the experiment folder
are only read. About 13 s per photo, at low priority while the potato run's reader runs.

**Compared** (`check_oct20.py`, against 15.5l's output files in `experiments/round1-trays/`):

1. **Still by still, tray by tray** (`shuffle-day-2026-10-20_57f74959.csv`): tag found or not,
   slot, A1 corner, and the placed centre within 1 mm (a decision; the CSV rounds centres to the
   pixel, about 0.1 mm).
2. **Lit and dark** (`overnight-2026-10-20_57f74959.csv`): each still with all 12 tags should be
   status `read` with 12 trays; each still with no tag, status `no tags found`. 15.5l: 613 and 452.
3. **Tracking against the layouts as laid out** (`sessions/as-laid-out-2026-10-20.json`): the 20
   October maps with layouts 3, 11 and 12 changed to what Aaron recorded from the pictures. His
   notes for layouts 3 and 11 give slots only; the A1 corner of those 4 trays is the one the rig
   found, which 15.5l says Aaron confirmed tray by tray. 15.5l: 0 wrong.

**Not the same numbers as 15.5l, and why.** 15.5l split layouts where the tags moved, counted only
*settled* stills (its 5 mm rule), and gave steadiness as the spread about each layout's mean. 16.4
counts every read photo between a shuffle's finish and the next start, and gives steadiness as the
change between undisturbed pairs. 20 October has Aaron's leave times only, no start times, so each
layout's finish is its first settled still in 15.5l and the next shuffle starts 1 s after the last
still before the trays moved. The tracking counts and the steadiness of 16.4 are therefore new
numbers on these photos, not a repeat of 15.5l's tables. Every difference in comparisons 1 and 2
is listed, not tuned away.

**Before the full check** (2026-10-22, on the photos read by then, to test the scripts): 424 of
424 tray positions compared had the same slot and corner as 15.5l, centres at most 0.27 mm apart.

### 16.8 Observations during the run: tray tags missed with nothing in the way (issue #223, 2026-10-22)

**Label: development check.** Looked at because tray 2 was missed twice (the trigger on #223).

From the analysis to about 11:00 UTC (16.4, question 2), 3 photos each missed one tray while
the other 11 tray tags were found: capture 1972 (08:55:53 UTC, tray 2), 2007 (09:30:53, tray 2) and
2039 (10:02:53, tray 6). Map 0 throughout, trays 2 and 6 are plant trays.

- **The tag looks the same.** A crop around the tag in each missed photo and in the photos either
  side (`~/scratch/223-analysis/misses/`) shows no leaf, hand or object over it, and no blur.
  Mean grey level of the crop: 112.7 to 112.9 for tray 2 and 137.4 for tray 6, the same in all 3
  photos of each group. Sharpness (variance of the Laplacian): 57.5 to 63.1 and 100.3 to 101.5, the
  missed photo inside the range of its neighbours.
- **The miss is in the detector's choice between candidates, not in the tag.** Running the
  detector again (OpenCV 4.10 ArUco, the tray settings of `tags.detect_tags`) on the full photo
  repeats the miss every time. On a crop around the tag (900 x 900 px up to 4768 x 4221 px) the
  same photo finds the tag, with all 28 border bits and all 36 code bits right. The tag's square
  is 192 to 198 px across (about 0.2 mm per pixel).
- **What takes its place.** In each missed photo the detector rejects a larger four-sided shape
  around the tag, sides 308 to 399 px, lying on the dark edge around the white tag tile (seen in
  the crops). In the photo before (092953, measured), no such shape is among the rejected ones. The average distance between that shape's
  corners and the tag's is 101 px (2 photos measured). OpenCV puts two candidates in one group
  when that distance is under `minMarkerDistanceRate` (default 0.125) times the smaller one's
  perimeter, here 0.125 x 792 px = 99 px, keeps the largest of each group, and tries the others
  only when their corners lie close to the largest one's (OpenCV 4.10 source,
  `ArucoDetectorImpl::filterTooCloseCandidates` and `identifyCandidates`). The rim shape is the
  largest, cannot be read, and the tag is dropped with it. The one shape reported lies at 101 px,
  just over 99 px; the detector runs 9 threshold window sizes and may form a slightly different
  shape at each (not checked), and the grouping depends on the order candidates are visited, so
  this is the likely mechanism, supported by the tests below, not proven step by step.
- **Tests that support it.** Full photo, tray settings with one change each:
  - one threshold window size alone (each of 11, 21 to 91): tag 2 found in 085553 at every size;
  - grey over the right part (x from 4768 px) or the top part (y under 3723 px), far from the
    tag: found, so content far from the tag changes the grouping;
  - `minMarkerDistanceRate` 0.10: found in 2 of the 3 missed photos (085553, 100253), not in
    093053; 0.08 and 0.05: found in 085553 and 093053 (100253 not run at these). The photos
    before still found their tag: 085453 at 0.10 (all 12 tray tags), 092953 at 0.08 and 0.05.

**Not known.** Why the rim forms a closed four-sided shape in some photos and not in others that
look the same, and why crops do not form or group it the same way. How often it happens over the
run: 3 of about 1660 tray-tag reads to 11:00 UTC. Whether a smaller `minMarkerDistanceRate` for
tray tags changes anything else: not tested on the 15.3e stills or the 20 October photos. No code
was changed.

### 16.9 The whole run: steadiness with area, and tags found (issue #223, method written 2026-11-09, before the whole-run results)

**Label: development check.** Questions 1 and 2 of section 16 over the whole run, now that
area exists. Question 3 is answered in 22.1.

**When this was written.** On 2026-11-09, the morning the last shuffle (12) was done, before any
whole-run table of area changes or tags found was made. Already seen: 17.4's results for
22 and 23 October; the tag shares per tray per day of 22.1 (97.0 to 100%); and, to see the size of
the numbers, the mean area of trays 1, 8 and 9 over two single hours: about 51, 4,530 and
69 mm² on 23 October, and 1,490, 3,030 and 0 mm² on 8 November. The questions below were written
knowing those figures.

**What changed since 16.3 and 16.4.**
- Area exists: the green threshold 0.1 (17.1), stored with each tray reading, and with each cell
  from 6 Nov 12:28 UTC (#364). Every reading of the run comes from the re-read of 2 November.
- Trays 1 to 7 carry growing potato plants. Trays 9 to 12 hold black pots and read nearly no area.
  Tray 8 carries the benchmark, the only object of the run that does not grow and has an area.
- Exclusions are stored per photo (#288, #382): `light changing`, `lights off`, `visit`.
- The run is not stopped: photos after 9 Nov 10:40 UTC are not used.

**Data.** A read-only copy of production's `rig.db`, taken 2026-11-09 at 10:41 UTC (schema 24).
Production is not written to. Photos needed for looking by eye are copied from production to the
controller, read-only, with their saved masks.

**Undisturbed pairs.** Rules 1 to 5 of 16.3, with these added:

6. Neither photo has an exclusion (`light changing`, `lights off`, `visit`), as stored.
7. Rule 1 uses the full shuffle record (`sessions/shuffle-record-2026-10-22.csv`). A shuffle runs
   from its start (shuffle 1: 60 minutes before its finish) to its finish, widened by 15 minutes
   on each side, as in section 22. The 60 and 15 minutes are choices.
8. Per tray: the tray is read in both photos, with placement `placed`, in the same slot, and with
   none of the warnings `no tag`, `tag seen, tray not found in the photo` or `two tags in one
   tray outline`. Pairs with `partly outside the photo` are kept and counted apart.
9. The photos of 28 Oct 08:47:53 to 08:50:01 UTC (17.12) are left out.

**Question 1: steadiness with area.** For each tray and each undisturbed pair: the change in area,
later minus earlier, in mm², and as a percentage of the mean of the two.
- **Tray 8, the still scene.** Per day and per slot: pairs, median, 95th percentile, root mean
  square and largest of the change in percent, and the mean area with its standard deviation.
  This is the rig's own error from one photo to the next.
- **Trays 1 to 7, the plants.** The same, per tray and per day. In one minute a plant grows much
  less than the rig's change from photo to photo (Aaron, 2026-11-09). This is checked, not
  assumed: per tray and day, the growth per minute is the change between the median areas of two
  following days' undisturbed photos, divided by the minutes between them. It is reported beside
  the change.
- **Trays 9 to 12.** The change in mm² only, since a percentage of nearly zero means nothing.
- **Cells**, from 6 Nov 12:28 UTC: the same for each plant cell of trays 1 to 7, with pairs where
  a cell is marked `over_other_cells` counted apart.
- Two scripts, written separately from this text, make the tray tables; their pair counts and
  root mean squares are compared and must agree.

**Question 2: tags found.** As in 16.4, per tray, per chamber day and per movement window, for
lit photos (no exclusion `lights off`). Photos to the end of 5 November (chamber time) are the
Round 2 result; 6 to 9 November is reported apart (16.5).

**Looked at by eye.** The 10 largest changes in percent on tray 8, and the 10 largest on trays 1
to 7, among undisturbed pairs. For each, both photos are cut to the tray, with the mask's edge
drawn in magenta, side by side, and what changed is described. The 10 is a choice.

No threshold is set for what size of change matters (16.4).

**Limits of the evidence (as planned).** All of 16.6 and 17.3. One segmenter, not tuned. No true
area is known for any tray. The benchmark is one flat plastic piece on a card. For plants, leaf
movement counts as the rig's error. Cell areas cover only the last 3 days. The method was written
after the run (see 16.6).

#### 16.9 results (2026-11-09)

**Every area here is from the green threshold 0.1**, the only rule in the app. #352 (log 24) showed
it misses most leaf area. Other rules are to be compared on the same pairs (#395).

**Data and scripts.** The read-only copy of production's `rig.db` of 2026-11-09 10:41 UTC:
experiment 18, 26,042 photos from 22 Oct 08:41 to 9 Nov 10:40 UTC. Two scripts, written
separately: `experiments/round2-run/steadiness/script_a.py` (through `analysis.py`) and
`script_b.py` (from the method text only, with 7 hand-worked tests). Once the two choices below
were agreed, both gave the same 193,086 undisturbed tray pairs. No pair was in one list and not
the other, and the changes agree to 0.00005 percentage points. 37 photo pairs spanning an app
restart were then left out (`restarts.py`), leaving 192,642 tray pairs. Tray 8 keeps 16,006
pairs, 6,112 of them partly outside the photo. Raw outputs in `~/scratch/223-area-jumps/`, not kept.

**Pairs, all trays together** (26,041 consecutive photo pairs, first reason only): 16,118
undisturbed, 8,137 with a photo not read (lights off), 999 with an exclusion (light changing,
lights off, visit), 774 in a shuffle window, 7 across a recorded app start, 6 across the 28 Oct
duplicate tag photos. Then 37 more across an app restart found from the sidecars.

**Differences from the method.**
1. **Trays 9 to 12 did not read near zero**, as the method said. The green test squares and the
   flat target (17.5, 18.5) lay on them until 5 Nov 11:00 UTC: tray 9 about 5,000 mm², tray 10
   23,000 to 26,500, trays 11 and 12 about 1,050 and 2,260. From then on they read 0 to 1.5 mm².
2. **Tray 7 is a plant tray only until 5 Nov 11:00 UTC.** The squares were then moved into it
   (24.4), so it read about 11,000 mm² more.
3. **App restarts (rule 5).** `app_start` begins on 2 Nov 16:19 UTC, so for the 10,187 earlier
   undisturbed pairs a restart was read from the later photo's sidecar (`uptime.app_up_s` no longer
   than the gap): 37 photo pairs, 22 to 28 Oct. All 16,342 sidecars had an uptime.
4. **Shuffle 0** was given a window like shuffle 1's (60 minutes before its finish), as in
   section 22's script.
5. **Tray 8 before the benchmark.** Pairs before 22 Oct 09:34:53 UTC (16.5) were left out (45).
6. **Slot** from the tray's stored centre, as in 22.1.
7. **The by-eye top 10 for tray 8** was chosen without point 5, so 9 of its 10 pairs are from
   before the benchmark was on.

**Question 1, tray 8 (the benchmark).** Change in percent of the mean of the two photos:

| Period | Pairs | Median | 95th pct | RMS | Largest |
|---|---|---|---|---|---|
| Whole run | 16,006 | 0.21 | 2.41 | 1.04 | 19.3 |
| 22 to 25 Oct | 3,314 | 1.34 | 4.35 | 2.18 | 19.3 |
| 26 Oct to 5 Nov | 9,874 | 0.14 | 0.46 | 0.26 | 3.1 |
| 6 to 9 Nov | 2,818 | 0.36 | 1.14 | 0.58 | 2.5 |

- **22 to 25 Oct read high and noisy.** In the same slot and turn (North 6, NE), the benchmark read
  4,363 mm² on 23 to 25 Oct and 4,010 mm² on 27 Oct, 8.8% apart. Its green pixels' centre was pulled
  off the benchmark and drifted back day by day as the area fell (offset -75, -47, -31 px). The
  largest changes of 22 Oct were speckle on the blue tray grid. No camera setting changed between
  25 and 26 Oct (exposure about 5,000 to 4,400 µs, colour gains automatic). Cause not looked for.
- **6 to 9 Nov, South 4, read low.** 3,123 mm² against 3,647 to 3,689 in the other middle slots.
  Photos at 12:00 UTC on 29 Oct, 3 Nov, 7 Nov and 8 Nov show the model unchanged and no leaf over it.
  In South 4 the image is brighter, the model paler, and the mask ragged, missing pale leaf tips.
  The mean colour inside the mask went from RGB 163, 210, 168 to 184, 221, 185. The trays around it
  were mostly blue mats by then. All photos of the run are JPEG 75, 4:2:0.
- **Position.** From 26 Oct to 5 Nov, area rose about 139 mm² per 1,000 px of the benchmark's
  distance from the photo centre, +3.7% at 3,734 mm². The slope rests on two groups of slots: about
  2,650 px (South 2, South 5) and 3,950 to 4,230 px (North 1, North 6, South 1). South 4 in
  6 to 9 Nov lies 11.9% below that line.
- **Turn.** The benchmark sits 31 to 150 px off its tray's centre, and that offset flips side with
  the planned turn in all 13 maps. This confirms the turn of tray 8 in every map, which 22.1 could
  not. In the same slot, the two turns differed by 0.9 to 4.6%. The SW stay always came later, so
  turn and time are mixed.

![Tray 8 area against distance from the photo centre](figures/16.9/area_vs_distance.png)

*The benchmark's area in each undisturbed photo against the distance of its green pixels' centre
from the photo centre, by period (colour and marker) and slot. Same database copy.*

![Where the benchmark sat in the photo](figures/16.9/positions.png)

*The benchmark's green-pixel centre in every photo, on the photo frame, by slot and period.*

![Tray 8 in four slots](figures/16.9/tray8-four-slots.jpg)

*Tray 8 at 12:00 UTC on 29 Oct (South 2), 3 Nov (South 5), 7 and 8 Nov (South 4). Red: tray
outline. Magenta: the edge of the saved mask. The model is the same; in South 4 the mask misses
pale tips.*

**Question 1, trays 1 to 7 (the plants).**

| Tray | Pairs | Median % | 95th pct % | RMS % | RMS % 26 Oct to 5 Nov | 6 to 8 Nov: median area mm², RMS %, RMS mm² |
|---|---|---|---|---|---|---|
| 1 | 16,077 | 3.46 | 19.4 | 8.65 | 6.93 | 1,529, 2.89, 41 |
| 2 | 16,069 | 3.61 | 12.7 | 6.24 | 6.19 | 894, 4.48, 38 |
| 3 | 16,079 | 3.23 | 12.6 | 6.00 | 6.10 | 1,173, 3.48, 41 |
| 4 | 16,075 | 3.73 | 19.4 | 9.00 | 9.17 | 1,061, 2.56, 26 |
| 5 | 16,080 | 3.69 | 19.1 | 9.75 | 8.84 | 1,245, 3.09, 37 |
| 6 | 16,079 | 3.67 | 20.0 | 9.80 | 6.70 | 1,219, 2.92, 33 |
| 7 (to 5 Nov 11:00) | 12,545 | 1.64 | 16.9 | 7.00 | 2.40 | (squares) |

- **The change is about the same in mm² as the plants grow,** so its percent falls: 26 to 41 mm²
  (2.6 to 4.5%) on 6 to 8 Nov, against 6 to 10% over the whole run, which the small early sprouts
  dominate.
- **Growth per minute** (median of the days, per tray) was 0.010 to 0.031%, 100 to 300 times smaller
  than the change between photos. The change is the rig's plus leaf movement. Leaves move through
  the day, with the time of day and with stress such as low water (Aaron, 2026-11-09). This run
  cannot separate fast leaf movement from the rig, so the plant numbers are an upper bound on the
  rig's error for plants. The benchmark gives the rig alone.
- Trays 1, 4, 5 and 6 have a 95th percentile near 19 to 20%, trays 2 and 3 near 12.7%. Not explained.

**Question 1, trays 9 to 12.** In mm², per tray and day: RMS 0.2 to 79, largest 1,659 (tray 9,
26 Oct, while the squares lay on it).

**Question 1, cells** (6 Nov 12:28 to 9 Nov 10:40 UTC, 19 plant cells on each of trays 1 to 7,
352,279 pairs; no cell marked `over_other_cells`). Per tray, the median change is 2.7 to 4.2 mm²,
the 95th percentile 10.5 to 16.8 mm², the RMS 5.1 to 8.0 mm² and the largest 35 to 68 mm². The
median is about the same at every cell size from 10 mm² up, so in percent: 21% at 10 to 20 mm²,
5.9% at 50 to 100 mm², 0.18% at 1,000 mm² and up. Tray 7's cells hold the squares.

**Question 2, tags found**, lit photos, per tray and movement window:

| Period | Nothing moved | Trays may move |
|---|---|---|
| 22 Oct to 5 Nov (the Round 2 result) | 99.4 to 100% | 99.4 to 100% |
| 6 to 9 Nov | 99.5 to 100% | 94.5 to 99.7% |

The low end of 6 to 9 Nov is shuffle 11 (2 h 17 min, trays off the table). No tray's share fell as
the plants grew.

**Looked at by eye** (`~/scratch/223-area-jumps/c/`, not kept). Of the 20 largest changes, none is a
real change on the table. 10 on tray 8 are speckle on the blue grid (9 before the benchmark was
on). 10 on trays 4 to 6 are seedlings of 2 to 17 mm², where the mask gains or drops a few tips. The
largest percent changes all come from the smallest areas.

**What it covers.** With the green threshold 0.1, on production over 18 days:
- One photo's area of a still object changes by about 0.3 to 0.6% (RMS) from the next. It was 2%
  in the first 4 days.
- A grown plant's changes by about 30 to 40 mm², and a cell's by a median of 3 to 4 mm².
- The same object reads about 3.7% more per 1,000 px further from the photo centre (about 5%
  between the middle and the end slots), and up to 17% less where the mask loses pale pixels.

**Limits of the evidence.**
- All of 16.6 and 17.3, and one rule only.
- The method was written after the run.
- Slot and time are mixed for the benchmark, and turn and time too: each slot was used on
  different days.
- The two periods that read worse are described, not explained.
- Leaf movement is not separated from the rig's error.
- Cells cover only the last 3 days.
- The by-eye check of tray 8 looked at the benchmark only once.
- **Decision, not a measurement:** whether these numbers are small enough is Aaron's call (16.4).

#### 16.9 results, the #395 rerun with grow from leaf cores (2026-12-01)

**Label: development check.** The whole-run tables above redone for the production rule chosen
since #373, `grow from leaf cores, core 0.07`, on the same undisturbed pairs as the green
threshold, so the two rules are compared like for like (#395). Answers the question 16.9 itself
raised: a rule closer to the hand outlines (#352, log 24) could still be less steady from photo to
photo; this checks whether it is.

**Data.** The finished Reprocess of experiment 18 (#444, #511, metrology log 41.1): every reading
of the run made by the current code, `rig.db` from the x86_64-box completion, schema matching
production's `v0.5.0`. Both rules' area are stored on the same `tray_reading` row
(`area_mm2`, the green threshold; `grown_area_mm2`, grow from leaf cores), so no second read of
the photos was needed. Script: `experiments/round2-run/steadiness/rerun_395.py`, reusing
`analysis.py`'s pair-finding unchanged from `script_a.py`.

**Check against the published figures.** Before trusting the new rule's numbers, the rerun was
checked against 16.9's own published ones for the green threshold, pairs unchanged: 16,118
undisturbed pairs, 193,086 undisturbed tray pairs, and the same break-down by reason (8,137 not
read, 999 excluded, 774 in a shuffle window, 7 app restarts, 6 the 28 Oct duplicate-tag photos) —
all exact. Tray 8's whole-run RMS came out 1.09% against the published 1.04%, and the position
slope 3.68% per 1,000 px against the published 3.7%; the small gap is the 37 app-restart pairs
that the published figures drop from sidecar files (16.9's point 3) and this rerun does not, for
the same reason script_a.py gives: no sidecar copy was available. This is a known, small gap
(37 of about 193,000 pairs) carried over unchanged, not a new one.

**Question 1, tray 8 (the benchmark).** RMS change in percent of the mean of the two photos:

| Period | Pairs | Green threshold | Grow from leaf cores |
|---|---|---|---|
| Whole run | 16,043 | 1.09 | 0.20 |
| 22 to 25 Oct | 3,321 | 2.29 | 0.32 |
| 26 Oct to 5 Nov | 9,904 | 0.26 | 0.16 |
| 6 to 9 Nov | 2,818 | 0.58 | 0.10 |

Grow from leaf cores is steadier in every period, most in 22 to 25 Oct (the grid-speckle noise of
the original run, 7x steadier) and 6 to 9 Nov (the South 4 pale-tip loss, 5.8x steadier). The one
period where the green threshold was already closest to its best (26 Oct to 5 Nov) still improves,
but by less (1.6x).

![Tray 8 steadiness by period, both rules](figures/16.9/rerun_tray8_rms_by_period.png)

*RMS change in area from one undisturbed photo to the next, tray 8, by period, green threshold
against grow from leaf cores. Same pairs both bars. Made by `rerun_395.py`.*

**Tray 8 by slot**, the spread of area across all its undisturbed photos (standard deviation as a
percent of the mean):

| Slot | Green threshold | Grow from leaf cores |
|---|---|---|
| North 1 | 1.39 | 0.32 |
| North 6 | 6.52 | 0.24 |
| South 1 | 2.14 | 0.33 |
| South 2 | 0.30 | 0.04 |
| South 4 | 2.31 | 0.04 |
| South 5 | 1.46 | 0.09 |
| South 6 | 8.47 | 0.38 |

Under the green threshold, slots range 28x from best to worst, 0.30% to 8.47% (South 2 to South
6). Under grow from leaf cores every slot is under 0.4%, 0.04% to 0.38%, still close to a 10x
range but on much smaller numbers. This matches the two rules' own mechanics: the green threshold
classifies each pixel against one fixed colour cutoff, so a colour shift
between table positions shifts the count with it; grow from leaf cores starts from pixels it is
sure of and grows outward, which does not rest on hitting one fixed colour number.

![Tray 8 steadiness by slot, both rules](figures/16.9/rerun_tray8_slot_spread.png)

*Standard deviation of area across all undisturbed photos of tray 8, by slot, both rules. Made by
`rerun_395.py`.*

**Position: area against distance from the photo centre.** A linear fit of each undisturbed
photo's area against its plant-pixel centre's distance from the photo centre (9152x6944 px,
centre 4576, 3472; `photo_size.py`, log 26.1), by period:

| Period | Green threshold, %/1,000 px | Grow from leaf cores, %/1,000 px |
|---|---|---|
| Whole run | 9.18 | 0.64 |
| 22 to 25 Oct | 53.10 | 0.78 |
| 26 Oct to 5 Nov | 3.68 | 0.02 |
| 6 to 9 Nov | 7.87 | 0.76 |

26 Oct to 5 Nov, the period 16.9 reported as "area rose about 139 mm² per 1,000 px" under the
green threshold (141.0 mm², 3.68%, in this rerun), reads flat under grow from leaf cores: 6.1 mm²
per 1,000 px, 0.02%. The other two periods still show a slope under grow from leaf cores (0.76 to
0.78%), smaller than the green threshold's in the same periods (7.87 to 53.10%) but not zero: those
two periods carry the grid-speckle and pale-tip issues the published 16.9 already described, not
explained here either.

**Question 1, trays 1 to 7 (the plants).** RMS change in percent, whole run, same pairs both rules:

| Tray | Green threshold | Grow from leaf cores |
|---|---|---|
| 1 | 9.01 | 5.87 |
| 2 | 6.36 | 4.08 |
| 3 | 6.04 | 3.71 |
| 4 | 9.23 | 3.67 |
| 5 | 10.01 | 4.52 |
| 6 | 9.84 | 5.04 |
| 7 | 6.45 | 3.84 |

Every tray is steadier under grow from leaf cores, by about a third to a half. As in 16.9, this
plant figure mixes the rig's own error with real leaf movement and cannot separate them, so it is
an upper bound on the rig's error for plants under either rule.

![Plants, trays 1 to 7, whole-run RMS, both rules](figures/16.9/rerun_plants_rms_whole_run.png)

*RMS change in area from one undisturbed photo to the next, trays 1 to 7, whole run, both rules.
Made by `rerun_395.py`.*

**Question 1, cells** (6 Nov 12:28 to 9 Nov 10:40 UTC, as 16.9; 352,146 pairs under this rerun's
restart handling, against the published 352,279). Median change per tray, mm²:

| Tray | Green threshold | Grow from leaf cores |
|---|---|---|
| 1 | 4.16 | 2.15 |
| 2 | 3.50 | 2.59 |
| 3 | 4.12 | 2.29 |
| 4 | 2.83 | 1.50 |
| 5 | 4.18 | 2.17 |
| 6 | 3.32 | 1.56 |
| 7 | 2.73 | 0.98 |
| All | 3.48 | 1.81 |

Lower under grow from leaf cores on every tray but one (tray 2, close: 3.50 against 2.59, still
lower). By cell size, grow from leaf cores' cells are not the same cells as the green threshold's
at a given size bin, since it reads substantially more area per cell (17.1, 24): fewer of its cells
fall in the smallest bins and more in the largest. At matching bins its percent change is lower
throughout: 50 to 100 mm², 5.93% (green threshold) against 2.14% (grow from leaf cores); 100 to
200 mm², 3.72% against 1.29%. Tray 7's largest single change under grow from leaf cores is 137.6
mm², larger than any tray's under the green threshold (35 to 68 mm² in the published 16.9); tray 7
holds the test squares moved in on 5 Nov (16.9's note 2) throughout this cell window, and this one
large change was not looked into further this round.

**Looked at by eye.** Not done this round: the by-eye look at the 20 largest changes needs the
photos themselves, and no per-photo copy was pulled from the T7 archive's disk image for this
rerun (only `rig.db`). The largest magnitudes are reported instead, from the same CSVs 16.9 used:
tray 8's largest change falls from 22.35% (green threshold) to 1.44% (grow from leaf cores); the
plants' largest falls from 131.3% to 79.2%, both rules' largest changes on the smallest areas, as
16.9 found by eye for the green threshold. `experiments/round2-run/steadiness/rerun_395.py` writes
`largest20_tray8.csv` and `largest20_trays1-7.csv` per rule for a future by-eye check.

**What it covers.** Grow from leaf cores is steadier than the green threshold everywhere this
rerun checked it on the same photos and the same pairs: every time period, every table slot, every
plant tray and, at matching cell sizes, every size bin. The position effect that was 16.9's
clearest systematic error (about 3.7% per 1,000 px in its best period) is reduced to near zero in
that same period and much reduced, not gone, in the two periods with other known issues.

**Limits of the evidence.**
- All of 16.9's own limits above still apply: one object stands in for a plant on the benchmark,
  no true area is known, leaf movement is not separated from the rig's error for the plants, and
  the two periods that read worse are described, not explained, for either rule.
- The by-eye check is not done this round (see above).
- Restart detection keeps 16.9's own sidecar gap (37 of about 193,000 pairs).
- Tray 7's one large change under grow from leaf cores, during the window its cells hold the test
  squares, was not looked into.
- **Decision, not a measurement:** whether grow from leaf cores is steady enough to adopt is
  Aaron's call, as the green threshold's numbers were (16.4).

### 16.7 results: the check on 20 October (2026-10-23)

`read_photos.py ~/scratch/223-analysis/exp16 --experiment 16` read 1390 photo records (1 was
already read in the live `rig.db` and came with the copy) from 10:41 to 14:51 UTC on 22 October;
2 had no image (below). Then `check_oct20.py` (23 October); printout
`~/scratch/223-analysis/out/oct20.txt`, tables `oct20-*.csv`; misses chart, Figure 16.7a.

| Compared with 15.5l | 15.5l | The app's readings, this analysis |
|---|---|---|
| Tray positions, tag found or not (1391 stills x 12) | 16692 | 16692 the same, 0 different |
| Of those found, same slot and A1 corner | 11113 | 11113 the same, 0 different |
| Placed centre within 1 mm | | 11113, largest difference 0.29 mm |
| Lit stills with all 12 tags | 613 | 613 read with 12 trays |
| Stills with no tag | 452 dark + 1 light coming up | 453 `no tags found` |

**Tracking against the layouts as laid out** (16.4, question 3; every read photo from a layout's
first settled still to the next move, not only settled ones):

| Layouts | Read photos | Right | Wrong | Doubtful | Not found | Not read |
|---|---|---|---|---|---|---|
| 2 to 19 (the day's shuffles) | 278 | 3285 | 0 | 0 | 51 | 1 |
| 2 to 19 and 20b (to the stop next morning) | 891 | 10641 | 0 | 0 | 51 | 455 |
| 1 (learning layout, apart) | 6 | 72 | 0 | 0 | 0 | 0 |
| 20a (not as planned, apart) | 4 | 20 | 28 | 0 | 0 | 0 |

The 51 not found are more than 15.5l's 47 because photos 15.5l left out as not settled are
counted here; the 455 not read are the 453 dark stills and the 2 records with no image. The 28
wrong in 20a are 7 trays turned from the map in 4 photos, as 15.5l found (3 settled stills there).

**Steadiness** (16.4, question 1; a new number on these photos, change between undisturbed
pairs, not 15.5l's spread about a layout's mean). Pairs: 876 undisturbed; 57 across a shuffle;
454 next to a photo not read (the 453 dark stills); 4 next to the 2 records with no image (no
calibration); 1 with photos missed (07:53 to 07:56, the interval change). The camera event of
11:00:46 UTC was written by a unit test (#241) and is not counted as one.

| Window | Pairs per tray | rms change per tray | Largest single change |
|---|---|---|---|
| Nothing moved (17:00 to 09:30, lit photos only) | 512 | 0.13 to 0.78 mm | 2.46 mm (tray 10) |
| Trays may move (09:30 to 17:00, people in and out) | 344 to 364 | 0.27 to 0.71 mm | 10.17 mm (tray 6) |

**Two records without an image.** Capture 725 (11:00:48 UTC) and capture 912 (14:06:48 UTC), both
lens position 1.0, exposure 20000 us, no calibration and no image, came with the copy and were
counted as not read. Both were written by unit tests into the live `rig.db` (cause found under
#241, written up in 15.5l above); they are 2 of the 6 such records, to be ignored by any analysis.

![Bar charts of 20 October's misses by tray ID and by slot](figures/16.7/misses-by-tray-and-slot-2026-10-20.png)

*Figure 16.7a. 20 October, misses outside the moves 15.5l found, by tray ID and by the slot the
rig last read the tray in: 45, of which 36 are trays 1 and 3 in South 3 and South 2 in layout 19,
most likely the folder and phone laid on them then (15.5l; not checked crop by crop here). Outside
a move is not the same as nothing in the way: only a crop tells them apart. Made with
`misses_chart.py ~/scratch/223-analysis/exp16 --experiment 16 --shuffles
~/scratch/223-analysis/out/oct20-shuffles.csv` (the shuffles file made from 15.5l's moves, as
`check_oct20.py` does).*

**What this shows.** Fed the app's own readings of the 20 October photos, the analysis gives
15.5l's answers tray by tray and still by still: the same tags found, the same slot and corner for
every one, centres within 0.29 mm, the same lit and dark stills, and against what was laid out
no tray in a wrong slot or corner. So the app's readings (#222) and this analysis can stand in
for 15.5l's scripts on the potato run. **Not shown:** that the analysis is right where 15.5l was
not checked (steadiness between pairs, the clock windows, doubtful placements: none occurred);
plants; more than one calibration in an experiment.

**All misses of the run's first day, the same test** (2026-10-23, before #264's test). The 12
misses with the lights on from 08:55:53 UTC on 22 October to 07:01 UTC on 23 October (13 in
all; the 13th, 07:00:53 UTC, is the lights coming on and is left out). For each: the full photo
with the tray settings, then `minMarkerDistanceRate` 0.08 and 0.05; the tag's corners from the
photo before. Script `experiments/round2-run/miss_grouping.py`; printout
`~/scratch/223-analysis/misses/run168.txt`.

| Time (UTC) | Tray | Larger rejected shape near the tag: average corner distance | Threshold 0.125 x perimeter | Found at 0.08 | Found at 0.05 |
|---|---|---|---|---|---|
| 08:55:53 | 2 | 101.6 px | 99.1 px | yes | yes |
| 09:30:53 | 2 | 101.1 | 99.1 | yes | yes |
| 10:02:53 | 6 | 72.7 | 96.7 | yes | yes |
| 11:23:55 | 10 | 95.8 | 97.6 | yes | yes |
| 13:33:54 | 8 | 84.6 | 98.7 | yes | yes |
| 13:53:55 | 12 | 82.5 | 97.8 | yes | yes |
| 14:12:55 | 8 | 84.7 | 98.7 | yes | yes |
| 17:20:53 | 8 | 84.0 | 98.8 | no | yes |
| 18:49:53 | 8 | 83.9 | 98.8 | no | yes |
| 20:05:53 | 10 | 95.9 | 97.6 | no | yes |
| 20:17:53 | 8 | 85.3 | 98.8 | yes | yes |
| 22:50:53 | 7 | 104.6 | 97.7 | yes | no |

- **Every miss has the larger shape.** In all 12, exactly one larger four-sided shape is
  rejected within 150 px of the tag's centre, 72.7 to 104.6 px from its corners on average.
- **A smaller setting finds them, but not always the same one.** 0.08 found 9 of 12, 0.05 found
  11 of 12; each was found by one of the two. 22:50:53 is found at 0.08 and missed at 0.05, so a
  smaller value is not simply better: the grouping depends on more than the distance (16.8
  above). Choosing a value is #264.
- **Nothing else changed in these photos.** At 0.05, each photo found the same tray tag IDs as
  with the tray settings, plus the missed one; no other ID appeared.
- **Where.** Tray 8 has 6 of the 12, all in South 6 (the slot it was last read in); trays 2 and
  10 two each (South 2, North 2); trays 6, 7 and 12 one each.

![Bar charts of the 13 misses by tray ID and by slot](figures/16.8/misses-by-tray-and-slot-2026-10-22.png)

*Figure 16.8a. The potato run's misses outside shuffles (there was none yet), 22 October 10:41
to 23 October 09:05 chamber time, 895 lit photos: by tray ID (left) and by the slot the rig last
read the tray in (right), 13 in all including the lights coming on at 07:00:53 UTC. Made with
`misses_chart.py ~/scratch/223-analysis/exp18 --experiment 18 --shuffles
sessions/shuffles-2026-10-22.csv` from a copy of `rig.db` made on 23 October.*

![Tray 8's tag in the photo before, the missed photo and the photo after, six times](figures/16.8/tray8-misses.jpg)

*Figure 16.8b. Tray 8, the 6 misses: each row is the photo before, the missed photo and the photo
after, cropped around the tag (520 x 520 px, scaled down). Rows 1 to 5 look the same as their
neighbours (mean grey 125.1 to 125.9, sharpness 39.8 to 45.0). Row 6 is the lights coming on
(07:00:53 UTC): the photo before is dark, the missed one dim and red. Cropped from the stills of
`experiments/2026-10-22_df206967`.*

![Tray 2's tag, photo before, missed, photo after](figures/16.8/tray2-miss-085553.jpg)

*Figure 16.8c. Tray 2 at 08:55:53 UTC, the first miss of the run (#223 observation 1), with the
photos either side; no difference to be seen. Tray 6 at 10:02:53 UTC looks the same way
(`figures/16.8/tray6-miss-100253.jpg`).*

## 17. Plant area per tray on the potato run (issues #74, #75, method written 2026-10-23, before the analysis)

**Label: development check.** What the rig's plant area per tray reads on the Round 2 run (section
16), how often it fails, how far it moves with nothing changed, and how much an empty tray reads.
No true area is known for any tray, so nothing here says how close an area is to the truth.

**When this was written.** The green threshold went into the app on 23 October (#280), and plant
area per tray at 11:24 UTC the same day (#281). At 12:40 UTC every photo of the run was queued to be
read again with areas (Reprocess, #75 part 2). This section was written while that ran, before any
area series of the run was looked at. What had been seen by then is listed in 17.1, each from one
photo or a handful; the questions in 17.2 were written knowing those figures.

### 17.1 Observations before the review (23 October)

Each is a development check from the photos named, on the rig's Pi 5 with the live server running
(the camera taking one photo a minute). Calibration `20261022T072523939958` throughout.

- **The method.** A pixel is plant when its normalised excess green (2g - r - b) / (r + g + b) is
  above 0.1 and green is above red (`segmentation.ExGSegmenter`), round 1's threshold (15.5,
  15.6a), not tuned for this run. It is applied to the full-size 9152 x 6944 photo. A tray's area
  is its plant pixels inside the tray outline (tray placement, 15.5g), each weighted by the scale
  field at its 64 px block. Each reading also stores the pixel count, their centre and the
  calibration used (#75 part 2), so another calibration can be applied later.
- **Colours used in the tests.** Mean RGB of 12 x 12 px patches of the still of 08:35:53 UTC
  (`experiments/2026-10-22_df206967/stills/2026-10-23/083553_637710.jpg`): benchmark mint leaf
  156, 228, 188 (passes); dark soil 95, 58, 55; pale soil 146, 95, 88; blue tray 39, 88, 159 and in
  shade 14, 49, 101; black pot 11, 10, 15; yellow benchmark card 254, 224, 54; grey table 235, 227,
  240 (all fail). One patch each, one photo.
- **The potato sprouts fail the threshold on 23 October.** In the same still a sprout is a few
  pixels across; its 12 greenest pixels average 112, 110, 64 (spread about 10 per channel), blurred
  with the soil, and fail "green above red". Whole-frame tint image `~/scratch/seg74_green_overlay.jpg`:
  the benchmark rosettes on tray 8 taken in full, the sprouts not. One photo, one sprout sampled.
- **Dark pixels with a green cast.** In the same still at full size, 4458 of 139,983 plant pixels
  have an RGB sum below 60, nearly all along the chamber's back wall above the table; inside the
  band of rows holding the trays (y 1258 to 5950), 98 of 126,038 (0.08%). No brightness floor was
  added: it would be a chosen number (#75 comment, 2026-10-23).
- **Areas in one photo.** 11:24:55 UTC (the first with areas): tray 8 (benchmark) 4,578 mm²; trays
  9 to 12 (black pots only) 25 to 109 mm²; potato trays 1 to 7, 48 to 109 mm², the same range as the
  empty trays, so the sprouts could not be told from what empty trays read. 11:26:53 UTC: trays 1 to
  6, 19 to 115 mm². Two photos.
- **Outlines past the photo edge, and overlapping.** In the stills 113453_600583 and 113553_609273,
  the outlines of trays 8, 9 and 12 reach 12 to 44 px (about 2 to 9 mm at 4.86 px/mm) beyond the
  photo, into the tray's outer wall; the outlines of trays 5 and 7 share 2,249 and 2,932 px. Where
  outlines overlap, each pixel will count only for the tray whose centre is nearer (Aaron,
  2026-10-23, #282); until then, plant pixels in the overlap count in both.
- **Time.** On one full-size still: decode 0.6 s, threshold 1.1 s, mask saved 0.3 s (42 kB, 1 bit
  per pixel), one tray's area 0.01 s. Reprocess, reading each photo again with stored tags: 17
  photos in about 160 s from its start at 12:40 UTC (about 9 s a photo), alongside the live reader.
  Where the rest of the 9 s goes is not measured.

### 17.2 Questions for the review, and method

**Data.** A copy of `rig.db` taken after Reprocess of experiment 18 finishes (Reprocess's own
count of photos done and failed is noted with it), and the saved masks. Scripts and results in
`experiments/round2-area/` (using the undisturbed-pair code of `experiments/round2-run/`). Nothing is written into the experiment folder, the masks folder or the
live `rig.db`. Lit and dark photos, movement windows and undisturbed pairs as 16.3. Photos up to
the copy; the run continues.

1. **Failures.** Photos of the run read and not read; photos whose reading failed (status `read
   failed`, and Reprocess's failed count, with the reasons from the server log); lit photos with
   trays placed but no area (segmentation failed). Counted per day and lit or dark, each failure
   listed by time.
2. **Benchmark repeatability.** Tray 8's area in lit photos from 09:34:53 UTC on 22 October, the
   first photo after the benchmark was put on (16.5; the 09:33:53 photo was taken while it was
   being put on, Aaron, 2026-10-23).
   Reported: (a) for undisturbed pairs, the change from one photo to the next as a percentage, its
   root mean square and its largest; (b) over each lit period, the mean, standard deviation,
   smallest and largest; (c) the same for the plant pixel count, to separate the threshold from the
   scale (the scale is fixed within a calibration, so the two should move together).
3. **What an empty tray reads.** Trays 9 to 12 in lit photos: per tray and per day, the median, the
   95th percentile and the largest area, and the share of photos above 0. Tray 8 is not used here:
   the benchmark on it is not masked out.
4. **The plant trays.** Trays 1 to 7: area against time in lit photos, per tray, beside the empty
   trays' 95th percentile from question 3. Reported as plotted, with the first time each tray's area
   stays above the empty trays' largest for a whole lit period. Growth, leaf movement and the
   threshold's error are not separated.
5. **Time of day.** For trays 8 to 12, area against time of day in lit photos, to see whether light
   through the day moves the area. Reported as plotted; no test is set.

No threshold is set for what size of change or floor matters. Results are reported as measured;
any target is Aaron's decision, labelled as one.

### 17.3 Limits of the evidence (as planned)

All of 16.6. One segmenter (green threshold 0.1), not tuned; no true area for any tray, plant or
benchmark (the benchmark's known area waits on #228). Tray 8's benchmark is a flat plastic piece
on a card, not a plant. The empty trays hold black pots on blue trays: soil without plants is not
in the run, so what bare soil reads is not covered. Areas of photos taken before 11:24 UTC on 23
October come from Reprocess, the same code, read hours to a day after the photo. Area uncertainty
per reading (#76) is not part of this review.

### 17.4 Results of the review (2026-10-23)

**Data.** Reprocess of experiment 18 ran from 12:40 to 13:30:25 UTC on 23 October: 1,680 of 1,680
photos, 0 failed. Copy of `rig.db` at 13:31 UTC (`~/scratch/area-review/rig.db`, schema version 9):
1,731 photos from 08:41:20 UTC on 22 October to 13:30:53 UTC on 23 October. `experiments/round2-area/
review.py ~/scratch/area-review/rig.db --experiment 18 --out ~/scratch/area-review --break
2026-10-23T08:43:00+00:00 2026-10-23T08:56:00+00:00` (shuffle 1, below); tables, CSVs and charts in
`~/scratch/area-review/review.html`. Two outputs were added after the first run and say so in the
script: the median and 95th percentile of the pair changes, and the benchmark split by slot.

**Shuffle 1** (map 1) was not in the shuffles file when the review first ran. The photos show it:
trays went missing from 08:43:53 UTC on 23 October, and from 08:55:53 all 12 trays read in map 1's
slots and corners. Aaron gave the finish as 10:56 chamber time (08:56 UTC); no start is recorded,
so 08:43 UTC is taken from the photos. Posted to #221.

| Question | Result |
|---|---|
| 1. Failures | 0 photos `read failed`; 0 of 15,329 placed trays without an area. 800 lit photos on 22 October; on 23 October 480 lit, 451 dark |
| 2. Benchmark, pairs | 1,184 undisturbed pairs: change median 1.64%, 95th percentile 5.35%, RMS 4.34%, largest 99.99% (lights off). Pixel count the same to 0.01%: the scale does not move, the threshold does |
| 2. Benchmark, by slot | South 6, 22 October: 741 photos, mean 4,997 mm², SD 3.8%. North 6, 23 October after shuffle 1 (turned 180°): 274 photos, mean 4,475 mm², SD 6.4%, 10% lower |
| 3. Empty trays (9 to 12) | Above 0 in 99.8 to 100% of lit photos. Median per tray and day 27 to 78 mm², each tray steady at its own level; largest 98 mm² outside shuffle 1, 630 mm² inside it |
| 4. Plant trays (1 to 7) | None yet above the empty trays' largest for a whole lit period; latest 20 to 137 mm² |
| 5. Time of day | Plotted only. The benchmark in North 6 rose from about 4,200 to 5,000 mm² over the afternoon of 23 October; not separated from light or exposure |

**Failure modes, each discussed with Aaron on 2026-10-23.**

1. **Photo-to-photo scatter with nothing moved** (question 2): 1.6% typical, 5.4% for 1 pair in 20,
   against under 0.8% in round 1. Exposure, gain and colour balance are automatic; across the run
   the benchmark's area follows the colour gains (correlation about 0.44, which includes the shuffle,
   so not shown to be the cause). *Decision (Aaron):* nothing on the rig changes during the run; the
   scatter is a stated limit of one photo's area; growth is reported over many photos (an hourly or
   daily median); the cause is looked for in the existing photos first (area against the recorded
   gains within undisturbed stretches); fixed colour gains and exposure are tried only on a separate
   run, measured before and after; raw images not now.
2. **Slot.** The benchmark read 10% lower in North 6 than in South 6. Round 1 saw 3.8% to 13.1%
   between slots. Aaron: the lamps are evenly spread over the ceiling; light differs at the table's
   edges because the back, front and side walls reflect differently and the side walls are at a
   different distance; tall objects read most distorted in N/S 1 and N/S 6, where more of their side
   is seen. South 6 and North 6 are about the same distance from the image centre (about 4,150 and
   4,060 px), but the benchmark was turned 180°, so a different side faced the camera. Light and the
   side seen are mixed in this one move. The plant trays already stay in the 8 middle slots. *Next:*
   a table of the benchmark by slot from the planned shuffles; growth compared within the stretches
   between shuffles; a flat target to separate light from the side seen (17.5), which led to 17.6.
3. **Lights fading.** The lights fade rather than switch. Exposure leaves its lit value (5,248 µs) at
   23:05:53 UTC, 24 minutes before the first dark photo (23:29:53), and comes back at 07:24:53, 24
   minutes after the first lit one (07:00:53), with gain rising to 4. Photos in the fades still find
   tags, so they count as lit; the last before dark read the benchmark as 0.4 mm², the first after
   it 2,951 mm². *Decision (Aaron, 2026-10-23 and 10-25):* photos taken while the light is changing
   are left out by rule. The light schedule (fades, their length, several light levels, or none) is
   the researcher's choice for each experiment, so the rule depends on no schedule, fade length or
   "normal" light level: a photo is left out when its exposure or gain differs from the photo
   before or after it by more than a set amount, meaning the camera was still adjusting. A steady
   light level, bright or dim, is kept; a fade is left out however long it lasts; an experiment
   without fades loses nothing. The set amount is a decision, to be chosen from this run's fades
   and labelled as one. Replaced: a 10-minute window around dark photos (proposed before the fades
   were measured, it kept most of them), a 25-minute window, and exposure above a factor of the lit
   median (both assume one schedule or one light level). *Limit:* areas read under a different
   steady light level are not known to match those under the normal one (the threshold depends on
   colour, and this run has one lit level); stated until an experiment with two levels shows it.
4. **People in the frame.** During shuffle 1 single photos gave tray 4 2,117 mm², tray 7 2,034, tray
   6 820 and tray 11 630 (normal under 140), with only 8 to 11 trays found. *Decision (Aaron):* both
   the events log and a rule from the photos: a large area jump that falls back within a few
   photos, together with trays missing or moving, marks a visit, whether logged or not (in practice
   visits will not be logged). Its sizes and times are to be set from shuffle 1 and labelled as
   decisions.
5. **What an empty tray reads.** 85% to 99% of each empty tray's false plant pixels are one piece: a
   round light-blue mark where cell walls meet, 32 to 38 mm from the tray's centre on its long axis,
   about RGB 40, 173, 229 (6 photos of 22 October, trays 9 to 12; `~/scratch/area-review/floor/`).
   Cyan passes the threshold, which asks only for green above red. Without that piece an empty tray
   reads about 1 to 4 mm². The dark pixels of 17.1 are 0.3% to 15% of the rest. *Decision (Aaron):*
   the floor is reported with each area, not subtracted. Whether to change the threshold (for example
   also green above blue) is not decided: it would also change leaf edges against the blue trays,
   which must be measured first.

**Limits.** All of 17.3. One shuffle so far. The benchmark's slot change was also a 180° turn. The
review's lit and dark come from tags found, which the light fades show is not enough.

### 17.5 A flat green target on tray 10 (method written 2026-10-23, before the target was put in)

**Label: development check.** Two of the failure modes the review found (17.4) are: the benchmark's
area changes from one photo to the next with nothing moved, and it read 10% lower after shuffle 1
moved it from South 6 to North 6 and turned it. The benchmark is a 3D-printed piece with height,
so light across the table and the side the camera sees at the table's ends are mixed in its
readings. A flat target has almost no side, so what changes in its area from slot to slot is
light and colour, and the difference from the benchmark is the side seen. Its size is measured, so
it also shows how close the green threshold comes to a known area on a flat green object.

**Questions.**
1. **Accuracy on a flat target.** In each slot, how far is the target's area from its calliper area?
2. **Slot and light.** How much does the target's area change from slot to slot, and between the two
   orientations (A1 at south-west or north-east)?
3. **Side view.** In the slots both the target and the benchmark visit, how much more does the
   benchmark's area change from slot to slot than the target's?
4. **Photo to photo.** For the target, the change between undisturbed pairs (16.3), as for the
   benchmark in 17.2: if a flat target scatters as much, the scatter is not caused by height.

**Target.** A 3D-printed green square, nominally 150.0 x 150.0 mm (Aaron), with two red specks near
its centre, each under 1 mm², which the threshold will not count (under 0.01% of its area together).
Before it goes in: both sides measured with the NEIKO callipers, 3 readings each, and its thickness,
recorded here with the date. The calliper area is the product of the two mean sides; the callipers
are not trusted beyond 0.1 mm (section 3), so about 0.13% in area.

*Measured 2026-10-23 by Aaron, NEIKO callipers, 4 readings each (one more than planned):*

| | Readings (mm) | Mean | SD | Range |
|---|---|---|---|---|
| Side X | 150.31, 149.93, 150.42, 149.92 | 150.145 | 0.258 | 0.50 |
| Side Y | 149.80, 149.78, 150.08, 150.18 | 149.960 | 0.201 | 0.40 |
| Thickness | 0.58, 0.58, 0.57, 0.54 | 0.568 | 0.019 | 0.04 |

**Calliper area 22,515.7 mm²** (150.145 x 149.960). The readings spread by 0.4 to 0.5 mm, more than
the callipers' 0.1 mm, so the print's sides are not perfectly straight or even; the standard error
of the two means gives about 0.11% in area. Its thickness raises its top 0.57 mm above the tray,
about +0.08% in area (0.145% per mm), smaller than that uncertainty and not corrected. Where along
each side the readings were taken was not recorded.

**Placement.** Taped flat on tray 10 (black pots, a still tray, 16.1), clear of cell A1 so the tray
tag stays visible, inside the tray's edges. The chamber time it went in is posted to the events
log on #221. Tray 10 then leaves question 3 of 17.2 (3 empty trays remain). Pairs across the time it
was put in are disturbed (16.3, rule 1).

**Slots it will visit.** The shuffle maps were drawn before the target existed (16.2), so nothing
about them was chosen for this test. From map 2 on:

| Map | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Tray 10 (target) | N6 NE | S1 SW | N6 SW | S6 NE | S5 NE | N6 NE | S6 SW | N4 SW | N6 SW | N1 SW | S1 SW |
| Tray 8 (benchmark) | N1 NE | N6 NE | S5 NE | S2 SW | S1 NE | N1 SW | S5 NE | N6 SW | S1 SW | S4 NE | S6 SW |

(Slot and the corner A1 is at.) Before map 2, tray 10 stays in North 1 with A1 at the south-west.
Slots both visit: N6, S1, S5, S6 (and N1, the target only before map 2).

**Analysis.** From the rig's own readings in a copy of `rig.db`, with `experiments/round2-area/`,
lit photos only, photos inside a shuffle or event left out (16.3). Per slot and orientation, for
the target and the benchmark: photos, median area, standard deviation, and for the target the
difference from the calliper area in percent. Question 3 compares each slot's median with the same
object's median over all its slots. No threshold is set for what difference matters; results are
reported as measured.

**Limits (as planned).** One flat target of one green (printed plastic, not leaf), at tray-top height
plus its thickness, which adds a little side at the ends of the table and raises it above tray-top
height (about 0.145% of area per mm, *The height test*). Only the slots the maps give: mostly the end
slots, two middle slots. Slot, orientation and time of day are mixed: each visit is at a different
time, with automatic exposure and colour balance (17.4). One camera, one lens position, one
calibration.

### 17.6 Tag edges read short against tag spacing (issue to follow, development check, 2026-10-23)

**Label: development check.** Found while checking the flat target of 17.5. Written the same day,
after the measurements below, so this is a finding, not a planned test.

**How it was found.** The flat green target (17.5, 149.9 x 149.8 mm by callipers, re-measured by
Aaron 2026-10-23, 3 readings per side at different places along each edge: east-west 149.80,
150.01, 149.85; north-south 149.94, 149.85, 149.71) was taped flat on tray 10 in North 1 at 14:02
UTC. Its area read 23,788 to 23,817 mm² (3 photos), 5.8% above its calliper area. The mask was the
target (557,224 px, its width times height 751 x 743 px), so the threshold was not the cause. At
14:16 UTC Aaron laid two measured 30 mm calibration sheets in the chamber, a trimmed one flat on the
tray top beside the target (tray 10) and one on the pots of tray 12 (the calibration height). Against
the calibration, their tags read -0.83% to -0.87% in length on the tray top (9 tags; expected about
-0.65%, 8.9 mm below the calibration height) and -0.22% to -0.28% on the pots (30 tags). So the
calibration agrees with the tags, and measured against those tags the target is 156.4 x 154.6 mm.

**The measurement.** Each tag's scale measured two ways in the same photo (14:16:53 and 14:17:53 UTC):
from its edges (mean side in pixels over 30 mm, as `calibration.py` builds the scale field, line
339, and as validation checks it, line 465) and from the distance between the centres of tags on
the same printed page, over their designed spacing (`reference/calibration-sheets/` manifest:
37.5 mm across, 41.1 mm down; the page's 180 mm bar measured 179.93 mm, section 3, so the print is
true to about 0.05%). Centres do not depend on where an edge is found.

| Sheet | Tags, pairs | Scale from edges | Scale from centre spacing | Edges / centres |
|---|---|---|---|---|
| Tray 10, tray top, North 1, 14:16:53 | 9, 16 | 4.807 px/mm | 4.928 px/mm | 0.975 |
| Tray 10, tray top, North 1, 14:17:53 | 9, 16 | 4.809 | 4.928 | 0.976 |
| Tray 12, on pots, South 1, 14:16:53 | 30, 346 | 4.863 | 4.964 | 0.980 |
| Tray 12, on pots, South 1, 14:17:53 | 30, 346 | 4.860 | 4.964 | 0.979 |
| Calibration photo `20261022T072523939958` (stored tags) | 361, 1791 | | | median 0.986, middle half 0.982 to 0.990 |

(Pairs 30 to 90 mm apart on one page, and on the calibration photo only pairs whose two scales agree
within 15%: several sheets there carry the same IDs, so a pair could join two sheets.)

**What it means, if it holds.** Measured by their edges, the tags look 1.4% (22 October) to 2.5%
(today) smaller than their spacing says. The scale field is built from edges, so it is that much too
low in length, and every area reads about 2 x that too high: about 2.9% for the 22 October
calibration, more under today's light. Validation uses the same edges, so it cannot see it. A likely
cause, not tested: blur and the bright paper spreading into the black border, so the corner finder
places corners inside it; that would depend on exposure and focus. With the scale from spacing, the
target is 152.6 x 150.8 mm, +1.8% and +0.6%, which fits the mask taking one or two edge pixels.

**What it does not cover.** Two photos and one calibration photo, two slots (North 1, and South 1 for tray 12), one
lens position, one exposure each. The paper's flatness: a curled sheet would make spacing read
shorter, so it cannot cause this direction. Not checked: other calibrations, the old rig's data, how
the bias changes with exposure and across the frame. Nothing in the code was changed.

### 17.7 Dark photos and the floor: two starting values (decisions, #288, 2026-10-26)

**Label: decision, not a measurement.** Two values chosen by Aaron on 2026-10-26 to start the
rules of #288 (failure modes 3 and 5 of 17.4); both are to be checked against a later run in #293.

**Dark limit: exposure times gain of at least 200,000.** A photo whose exposure (µs) times analogue
gain is at least 200,000 is marked "dark, no data" and its areas are left out. Dark is decided
from the photo's own exposure and gain, never from the time of day, because the light program is
the researcher's choice. What the value rests on, read from `rig.db` (read-only, 2026-10-26 about
14:00 UTC), exposure times gain per photo:

| Experiment | Photos | Under 6,000 | 6,000 to 10,000 | 10,000 to 30,000 | 30,000 to 200,000 | 200,000 or more (dark, about 64,000 µs at gain 4.0) |
|---|---|---|---|---|---|---|
| 16, potato run, 20 to 21 October | 1,393 | 39 | 873 | 17 | 8 | 456 |
| 18, Round 2, 22 to 26 October | 6,067 | 4,008 | 80 | 76 | 27 | 1,876 |

The usual lit level is 6,000 to 10,000 on the potato run and under 6,000 in Round 2.

All 7,460 photos have both values recorded. Dark photos sit at the auto-exposure ceiling, about
256,000; 35 photos (8 and 27) lie between 30,000 and 200,000. The photos between 10,000 and 200,000 are taken to be the fades (not checked one by one), left to the light
changing rule of #288's second part. *Limits:* with auto-exposure off the ceiling is never
reached, so a dark photo is not marked; two experiments, one light program.

**Floor: 100 mm² per tray with the green threshold (`green threshold, 0.1`).** An area below it
is shown as "under 100" in the gallery. Reported with each area, never subtracted (Aaron). From 17.4:
empty trays read 27 to 78 mm² (median per tray and day) and at most 98 mm² outside shuffle 1.
*Limits:* one run, trays 9 to 12; one value for every tray and slot.

*Dark limit checked in section 43 (#293, 2026-11-20): kept as the fallback for photos without the camera's auto-exposure state; it agrees with that state.*

*Floor checked in section 42 (#293, 2026-11-20): grow from leaf cores, the default method since #373, needs no floor (soil-only trays read at most 64 mm² in any photo, two soils). The 100 mm² stays for the fixed green cutoff, on production's soil only.*

### 17.8 Light exclusions: how far the light moves (method written 2026-10-26, before the data was read)

*Replaced by section 29 (#382, 2026-11-09): the first-day norm flagged every lit photo of experiment 18 from 5 November as the scene changed the exposure. The rule now follows the camera: ramps from the exposure moving through each photo, lights off from the camera's auto-exposure state. Kept below as the record of the earlier decision.*

**Label: development check.** #288 part 2 leaves out the plant areas of photos taken while the
light is changing, briefly disturbed, or steady at a level away from the experiment's norm
(exclusions, `GLOSSARY.md`). Three values are open: how far from the norm counts as off norm,
how large a step from one photo to the next counts as the light changing, and how many photos
still count as a short run. This section sets out how they are chosen from photos already taken.

**Data.** `rig.db`, read-only, the photos taken as captures of experiments 16 (potato run, 20 to
21 October) and 18 (Round 2, from 22 October). For each photo: its time, exposure (µs) and
analogue gain, and their product E (exposure times gain), which the camera's auto-exposure raises
as the light falls. Photos with E of 200,000 or more are lights off (17.7) and are not used.
Script `experiments/round2-light/light_review.py`; its per-photo values go to `docs/figures/17.8/`.

**Questions.**

1. *Steady light.* In each experiment's first full 24 hours, outside the fades, how far does E
   move from one photo to the next, and how far from its median (the norm)? Reported as the
   ratio to the previous photo and to the median, median and 99th percentile and largest.
2. *Fades.* In every fade of both experiments (the stretches either side of lights off where E
   leaves its steady range): how long they last, how many photos, and the step from one photo to
   the next. The steps of question 1 against these show whether one value separates them.
3. *Shuffle 1* (23 October 08:43 to 08:56 UTC, people at the table, 17.4): does E move, by how
   much, and for how many photos? If it does not move, people at the table are left to the
   visits rule (#288 part 3), not to the light rules.
4. *Lit levels.* How many steady lit levels each experiment has. With one level only, no photo
   shows what a different steady level does, and the off norm value has no data behind it.

**How the values are chosen.** Shown to Aaron as tables before any value is fixed, then written
here as decisions with the numbers they rest on. A value with no data behind it is left out of
the rules, and that is said here.

**Limits, as planned.** Two experiments, one chamber, one light program with fades. E is what
the camera did, not a light measurement: a change in E is the camera adjusting, whatever the
cause. Nothing here shows that areas read under a different steady level match the norm's.

**Results (2026-10-26, about 15:00 UTC).** `python3 experiments/round2-light/light_review.py
/var/lib/npec-rig/rig.db --experiment 16 18 --out docs/figures/17.8` (read-only); the per-photo
values are `docs/figures/17.8/light-e16.csv` and `light-e18.csv`. One photo a minute in both. E is
exposure times gain; the norm is the median of the first day's steady photos (lit, more than 60
minutes from any lights-off photo).

| Question | Experiment 18 (Round 2) |
|---|---|
| 1. Steady light, first 24 h | 868 photos, norm E 5,248 (5,248 µs at gain 1.0). Off the norm: 99% within 3.0%, largest 6.9%. From one photo to the next: 99% within 3.1%, largest 5.9% |
| 2. Fades | 10 fades, 20 to 26 photos and 19 to 25 minutes each, E up to about 20 times the norm. From one photo to the next: median 7.4% to 8.4%, largest 63% to 73% |
| 3. Shuffle 1 | E moved: 8% to 11% low, in runs of 1 to 3 photos, steps 8% to 12% |
| 4. Lit levels | One level on the first day. From 08:25 UTC on 26 October, after sheets and squares were put on the pots (18.4, 18.5), E has been 9% to 27% low and steady for 397 photos so far |

Experiment 16 (potato run) is not usable for question 1: its first day already holds 5 levels of E
(bands of 25%), with 99% of steady photos within 107% of the norm.

What this shows. A fade's steps are larger than the steps of people at the table, so step size
alone does not separate them; how long the light stays off the norm, and whether it reaches lights
off, does. People at the table move E by little more than steady light does, so visits are left
to the visits rule (#288 part 3). E follows what is on the table as well as the lamps: the sheets
and squares lowered it by up to 27% with the lamps unchanged.

**Decisions (Aaron, 2026-10-26).** These are decisions, not measurements; revisited in #296.

- *Off norm:* a lit photo whose E differs from the norm by more than 3 times the first day's
  largest steady swing (for experiment 18, 3 x 6.9%, about 21%). The limit comes from each
  experiment's own first day, so a noisier experiment gets a wider one; only the factor 3 is
  fixed. Chosen over a fixed 10%, which would sit just above experiment 18's steady swing and
  could not adapt to another experiment (Aaron: "I'm scared that we hard-code in a value that
  will bite us later").
- *Steady photos on the first day:* lit and more than 60 minutes from any lights-off photo; all
  lit photos when the first day has no lights-off photo.
- *Short run:* 3 photos or fewer off the norm, returning to it: "light disturbed", no warning.
- *Changing:* an off-norm stretch that reaches lights off, or in which E keeps moving: "light
  changing", no warning. A longer steady stretch is "light off norm" and counts toward the warning.
- Each exclusion stores the norm and limit it used, and all of an experiment's exclusions are
  worked out again whenever a photo is read, so a changed rule corrects older photos.
- *Warning:* more than 2 hours of "light off norm" within any 24 hours. Each photo off norm
  counts from its own time to the next photo's, at most the experiment's usual gap between
  photos (the median), so a pause is not counted. The researcher can dismiss it after a
  confirmation; the dismissal is stored with its time and the end of the hours it covered, and
  later hours raise it again, also in a stretch still going on (Aaron, 2026-10-23 and 10-27,
  #288 part 2 PR 2, review of #300).
  A decision, not a measurement. Experiment 18's one off-norm stretch, the sheets on the pots on
  26 October, lasted 1.9 hours, so it raises no warning.

*Limits.* One usable experiment, one light program, one lit level. A ramp program with no lights
off makes a wide limit and may leave dim photos in. Whether areas read under a steady level away
from the norm are wrong is not known.

### 17.9 Visits: people at the table (method written 2026-10-27, before the data was read)

**Label: development check.** #288 part 2 leaves out the plant areas of photos taken while
someone is at the table: handling a tray, taking one away or putting it back, blocking it for a
moment, or wearing green gloves or a green sweater. Such a photo gets the exclusion "visit"
(`GLOSSARY.md`), is left out of averages and exports, and raises no warning. The whole photo is
left out, not only the trays that changed: at one photo a minute a visit costs a few minutes of
photos, and one exclusion per photo is what the rig already stores (Aaron, 2026-10-27). When a
photo is both a light exclusion and a visit, it keeps the light one.

What the rig sees in the photos, by kind (Aaron, 2026-10-27):

1. *A short disturbance that returns.* A tray found before and after is missing for a few
   photos, or a tray's plant area jumps up or down and comes back. These are visits.
2. *A tray taken away.* The photos of its going and of its return, if it returns, are a visit.
   While it is away it has no area and the other trays are not affected. A tray that never
   returns is already shown as "not found since" (`database.tray_readings`).
3. *A change that stays.* A green notebook or target left on a tray, a tray swapped, a plant
   cut back: the area steps and does not come back. The rig cannot tell such a step from a real
   change. Not part of this rule; counted here only to size a later issue.

Two values are open: how large a jump in a tray's area counts, and within how many photos it
must come back. This section sets out how they are chosen from photos already taken.

**Data.** `rig.db`, read-only: the photos taken as captures of experiment 18 (Round 2, from 22
October), each tray's saved area (`tray_reading`, green threshold) and the trays found, and each
photo's light exclusion (17.8). Photos with a light exclusion are not used. Script
`experiments/round2-visits/visit_review.py`; its per-photo values go to `docs/figures/17.9/`.

**Known visits.** The times written in this log before the data is read: shuffle 1, 23 October
08:43 to 08:56 UTC (17.4); the green target put on tray 10, 23 October about 14:02 UTC (17.5,
kind 3 after it is down); sheets and squares put on the pots from 26 October 08:25 UTC, and a
tray moved about 10:30 UTC (17.8). Reported by Aaron on 2026-10-27, before the analysis, in
Dutch local time and given here in UTC: 23 October 10:56 CEST (08:56 UTC, the end of shuffle 1);
26 October 11:35 CET (10:35 UTC, near the tray move); 27 October 09:45 CET (08:45 UTC) and 10:49
CET (09:49 UTC). Aaron was also in the chamber several times on Monday 26 October at times not
noted, so that whole UTC day is left out of the photos taken as no one at the table, and its
marks are reported apart. Every other photo is taken as no one at the table, which is not known
for certain: an unlogged visit would show as a false mark.

**Questions.**

1. *Jumps.* For each tray in each photo: its area against its usual level, the median of the
   same tray's areas in the 10 photos before. Reported in mm² and as a ratio, up and down, for
   photos away from known visits (median, 99th percentile and largest) and at each known visit.
   The plants are small Arabidopsis: a ratio alone can be large for a tray near the
   floor of 100 mm² (17.7), so both are shown.
2. *Missing trays.* How often a tray found in the photos before and after is missing from one
   photo, away from known visits (tag reads that fail with no one there) and at each known visit.
3. *Length.* How many photos each known visit lasts, from the first photo that differs to the
   first photo back to how it was. This sets how many photos still count as "comes back".
4. *Steps that stay.* How many times a tray's area steps by more than the chosen jump and does not
   come back within that many photos (kind 3).

**How the values are chosen.** The smallest jump that marks every known visit, if one exists
that marks few other photos; the number of photos from the longest known visit. Shown to Aaron
as tables before any value is fixed, then written here as decisions with the numbers they rest
on.

**Limits, as planned.** One experiment, one chamber, a handful of known visits, all by people
who know the rig. Areas are the green threshold's; a person in dark clothes with bare hands may
change no area and hide no tag, and is not seen. Nothing here shows that areas between visits
are free of people.

**Results (2026-10-27, run again at about 11:50 UTC after the review of #301).**
`python3 experiments/round2-visits/visit_review.py /var/lib/npec-rig/rig.db --experiment 18 --out
docs/figures/17.9` (read-only); one row per photo in `docs/figures/17.9/visits-e18.csv`, with the
rule's marks. 4,736 photos of experiment 18 had their trays read and no light exclusion, from 22
October 08:41 to 27 October 11:50 UTC. Monday is the chamber's local day (25 October 23:00 to 26
October 23:00 UTC); the chosen rule's marks come from `exclusions.visits`, the code the rig runs,
not from a copy in the script. The first run, at about 11:00 UTC on 4,658 photos with Monday as a
UTC day, gave the same marks and the same table.

One known visit was added after the first run, from Aaron's answer to its marks: the benchmark
put on tray 8, 22 October 11:33 CEST (09:33 UTC). The first run also marked 11 photos of tray 7
on 22 October between 13:16 and 16:06 CEST; Aaron has no record of being in the chamber then
(2026-10-27), so they are taken as false marks.

1. *Jumps.* Away from known visits and Monday, the largest jump per photo has a median of 68
   mm², 99% within 554 mm² and largest 1,336 mm², but never 2 times the usual level (largest
   ratio 1.94). The large ones are the large green objects: the benchmark on tray 8 (about 4,000
   to 5,000 mm²) moves about 10% from photo to photo, and the target on tray 10 (about 23,000 mm²)
   by a few hundred mm². The small ones near the floor move by large ratios: tray 7 (usual 64 to
   114 mm²) reaches 247 mm², more than 2 times, with no one there. A jump must therefore be large
   both in mm² and as a ratio. At the known visits the largest jumps were 2,401 mm² (shuffle 1,
   tray 7 from 64), 4,355 mm² (the benchmark, tray 8 from 809), 22,994 mm² (the target, tray 10
   from 61), 5,089 mm² (the tray move, tray 9 from 3) and -419 mm² (27 October 10:49 CET, tray 7
   from 448, a hand over it). 27 October 09:45 CET changed no area by more than 235 mm² on tray
   10 (usual 26,463). The sheets on the pots fall in photos already left out by the light rules.
2. *Missing trays.* Away from known visits, 42 of 3,793 photos (1.1%) miss one tray found before
   and after, spread over every hour including nights (trays 12, 8, 10, 2, 7, 6): tag reads that
   fail, not visits. At known visits 0 to 5 photos each. A missing tray is not used.
3. *Length.* With the rule below, the marks of one visit run 1 to 8 photos, with up to 4
   unmarked photos between two marks of the same visit (the tray move).
4. *Steps that stay.* 13 jumps over the rule after which the tray was still over it 10 to 30
   photos later: the benchmark, the target, and trays put in new slots in the tray move.

| Jump of more than (and 2 times) | Photos marked with no one there | Photos marked at known visits |
|---|---|---|
| 100 mm² | 20 | 32 |
| 150 mm² | 8 | 27 |
| 200 mm² | 2 (tray 7, 247 and 242 mm²) | 25 |
| 250 mm² | 0 | 24 |

**Decisions (Aaron, 2026-10-27).**

- *Visit:* a photo in which a tray's area is more than 250 mm² and more than 2 times away from its
  usual level, up or down; the usual level is the median of the same tray's areas in the 10
  photos before. The photos between two such photos at most 4 photos apart are visits too.
- A missing tray is not a visit on its own.
- A light exclusion wins over a visit; the whole photo is left out (above).
- With these values, experiment 18 has 29 photos marked: the benchmark 6, shuffle 1 6, the
  target 6, the tray move 8, 27 October 10:49 CET 1, and 2 on Monday 26 October 13:09 to 13:16
  UTC (Aaron was in the chamber that day; not known whether then). None away from known visits.
- A step that stays is marked for its first few photos (until the usual level catches up),
  which are the photos of the object being put down. Steps that stay are not otherwise handled;
  left for a later issue.

*Limits.* The margin is thin: the largest false jump was 247 mm² against 250; a noisier tray, a
larger plant or another segmenter would give false marks, and larger plants will move by more
mm² with no one there. A visit that changes no area by that much (27 October 09:45 CET) is not
seen. To be checked again with the light values in #296.

### 17.10 Touching trays: plant in a shared strip counted once (#282, 2026-10-27)

**Label: development check.** The method was not written before the check was run; this is a
check that a code change does what it should on real photos, not a measurement of accuracy.

*The change.* Where two tray outlines overlap, a plant pixel now counts only for the tray whose
centre is nearer the pixel's centre (Aaron, 2026-10-23); at the same distance, for the lower tray
in the list. A pixel inside one outline only stays with that tray. Before, it counted in both.
The review of #281 measured trays 5 and 7 sharing 2,249 to 2,932 px of outline (about 100 to
125 mm² of tray) on the 23 October photos.

*How it was checked.* `experiments/round2-touching/overlap_check.py`, read-only on `rig.db`
and the saved masks: each tray's outline rebuilt from its stored centre, tilt and the
calibration's scale, then measured the old way (each tray alone) and the new way (all trays
together). The old areas matched the stored ones exactly, so the rebuilt outlines are the ones
the rig used.

*Results* (experiment 18, "Potato Plants v001"):

| Photo (UTC) | All trays, old | All trays, new | Trays that change |
|---|---|---|---|
| 23 Oct 11:34:53 (113453_600583) | 4,794.4 mm² | 4,794.4 mm² | none: no plant in a shared strip |
| 23 Oct 11:35:53 (113553_609273) | 4,702.1 mm² | 4,702.1 mm² | none |
| 27 Oct 14:34:53 (143453_829671) | 40,227.9 mm² | 40,227.5 mm² | tray 10 −0.4 mm², tray 1 less than 0.1 mm² |

*Limits.* Three photos, one experiment. The change matters as leaves grow over the tray walls;
its size then is not measured. Photos read before the change keep their areas until Reprocess,
and nothing stored tells the two rules apart.

### 17.11 Trays past the photo edge (#282, 2026-10-27)

**Label: development check.** Not written before the check was run; it sets a decision.

*What was measured.* How far each tray's outline reaches past the photo edge, at its farthest
corner, in mm at the tray's scale: `experiments/round2-photo-edge/past_edge.py`, read-only on
`rig.db`, with each outline rebuilt from its stored centre and tilt (the method of 17.10). Photos
are 9152 x 6944 px.

| Photo (UTC) | Tray 8 (North 6) | Tray 9 (South 6) | Tray 12 (South 1) | Tray 10 (South 1) |
|---|---|---|---|---|
| 23 Oct 11:34:53 | 8.4 mm | 11.9 mm | 3.1 mm | |
| 23 Oct 11:35:53 | 8.5 mm | 11.9 mm | 4.9 mm | |
| 27 Oct 14:34:53 | 10.4 mm | 11.1 mm | | 0.3 mm |

All other trays lie inside. The review of #281 gave 12 to 44 px (about 2 to 9 mm); these figures
are larger because they are taken at the farthest corner of a slightly turned tray.

*Decision* (Aaron, 2026-10-27, labelled as one): a tray is shown as "partly outside the photo"
when it reaches more than **13 mm** past the edge, the widest measured outer wall (11 to 13 mm),
where no plant grows. 10 mm was agreed first and raised after these figures: it would have marked
trays 8 and 9 on every photo with only their wall outside.

*Limits.* Tray outlines are placed to within about 10 mm (15.5l), so the mark is approximate: a
tray 13 mm past may in fact be up to about 10 mm more or less. Three photos of one experiment.
Leaves hanging past the tray's own outline are not seen by this check at all.

### 17.12 Two trays carrying the same tag, in the chamber (#302, method written 2026-10-28, before the check)

**Label: development check.** Whether the rig marks both trays when a misprint gives two trays
one tag, on real photos, with the code of branch `302-duplicate-tags` (rig.db version 13).

*Before the change.* `rig.db` allowed one row per tag in a photo. A photo in which two trays carry
one tag failed to save its reading and was stored as `read failed`, with no trays and no areas
(found while writing the test, 2026-10-28; no such photo exists in the potato run).

*Method.* During the potato run, in the lit hours. A second printed tag 1 (a duplicate of the tag
of tray 1) is laid on another tray of the 12, in that tray's own cell A1 area, for about 3 minutes,
then removed. The rig keeps its photo a minute. Read from `rig.db` (read-only) and the gallery:

1. Photos with the duplicate: two rows for tag 1, each with its own area, both shown as "not
   counted" with "2 trays carry tag 1"; the other trays counted.
2. The photo before and the photo after: one tray 1, counted, no mark.
3. No "moved" line for tray 1 while the duplicate is there.

*What it disturbs.* The photos with the duplicate: the tray it lies on gains a second outline
over its own, so its area, and the duplicate's, are wrong for those photos. The duplicate's
two tag-1 areas are marked, the tray under it is not. Those photos are also likely to be marked
as chamber activity (the person placing it).

*Result* (2026-10-28, potato run, experiment 18, branch `302-duplicate-tags` at rig.db version
13; times UTC, Dutch time is UTC+1). Read from `rig.db` read-only and the gallery's API. Areas in
mm2.

| Photo | What lay on the table | Tag 1 rows (slot, area) | Tray 10 (South 1) | Marked not counted |
|---|---|---|---|---|
| 08:46:53 | as usual | South 2, 91 | 26,709 | none |
| 08:47:53 | a second tag 1 in tray 10's cell A1, beside tray 10's own tag | South 2, 75; South 1, 12,041 | 14,401 | both tag 1 rows |
| 08:48:53 | the same | South 2, 82; South 1, 12,049 | 14,367 | both tag 1 rows |
| 08:49:53, 08:49:56, 08:50:01 (two taken by hand) | tray 10's tag taken away, the second tag 1 in its place | South 2, 79 to 82; South 1, 26,645 to 26,652 | not found since 08:49:53 | both tag 1 rows |
| 08:50:53 | as usual | South 2, 91 | 26,634 | none |

1. Holds. Both tag 1 trays keep their own area and both are marked "2 trays carry tag 1"; the
   other 10 or 11 trays are counted. With the tag in place of tray 10's, the South 1 tray keeps
   tray 10's area (26,645 to 26,652 against 26,634 to 26,709 before and after).
2. Holds. The photos before and after have one tray 1, counted, with no mark.
3. Holds. No "moved" line in any of the 6 photos. Tray 10 shows as not found while its tag was
   away, as for any missing tag.

![Tags picture of 08:49:53](figures/17.12/084953-tags.jpg)

*The gallery's Tags picture of the photo of 08:49:53 UTC (1600 px wide), from
`/gallery/image/tags/experiments/2026-10-22_df206967/stills/2026-10-28/084953_704526` on the branch.
Both tag 1 trays are outlined: South 1 (its label cut by the photo edge, with tray 10's tag
replaced by the second tag 1) and South 2.*

*Found.* With both tags on tray 10, the second tag 1's outline lies over tray 10's own, and the
plant is shared between them by the nearer centre (17.10): tray 10 read 14,401 instead of about
26,700, and is not marked. The two parts add up to 26,442 and 26,416, within 1.1% of the readings
before and after. Neither photo was marked as chamber activity: tray 10 fell by 1.85 times, under
the factor of 2 (17.9).

*Limits.* One tray, 6 photos, one printed duplicate. A duplicate on a tray of its own (a real
misprint) was shown only by the swap of tray 10's tag. The photos of 08:47:53 to 08:50:01 hold a
wrong area for tray 10 or a tray 10 not counted, and are left out of the run's analysis (#223).

*Follow-up (#315, 2026-10-28).* Every row stored as `two trays in one slot` in `rig.db`, read-only
on the same day: 6 rows in 3 photos, all of experiment 18. Two are the photos of 08:47:53 and
08:48:53 above (the spare tag 1 on tray 10). The third is 27 Oct 09:57:53 UTC: tray 11 carried by
hand over North 3 during the tray move of that morning, its tag seen and its outline placed over
tray 3 (`docs/figures/17.12/095753-tags.jpg`). Two real trays never lie in one slot (Aaron), so the
status means a tray carried over the table or a loose tag on a tray.

Decision (Aaron, 2026-10-28): such a photo is too abnormal to measure. It is chamber activity
("visit", 17.9): the whole photo is not counted, and nearby marks join as for any visit. Both trays
also show "2 trays in South 1" in Info. A light exclusion still wins over it, so 09:57:53 stays
"light disturbed"; 08:47:53 and 08:48:53 become visits. A loose tag left on a tray marks every photo
until it is removed, shown on the page.

![Tags picture of 27 Oct 09:57:53](figures/17.12/095753-tags.jpg)

*The gallery's Tags picture of the photo of 27 Oct 09:57:53 UTC (10:57:53 Amsterdam), 1600 px wide,
from `/gallery/image/tags/experiments/2026-10-22_df206967/stills/2026-10-27/095753_613513` on main.
Tray 11, carried by hand, is outlined at a slant over North 3 and labelled "two trays in one
slot", as is tray 3 under it.*

### 17.13 The benchmark rosettes against a phone scan scaled by callipers (#228, method written 2026-10-28, before the analysis)

**Label: reference comparison.** The benchmark "Benchy Yellow-4" (15.1) lies on tray 8 in North 6
in the potato run. Its four rosettes are measured from above with a second instrument, a phone
photo scaled by calliper readings of the benchmark itself, and compared with the rig's area of
tray 8 and with the 3D scan of 15.5e.

*Reference instrument.* Two photos taken by Aaron in the chamber on 2026-10-28 with a Google Pixel
11 Pro XL (back camera, 4032 x 3024, held above the tray) and analysed on the phone by its 2D
phenotyping app (`android_ios_foliage_tray_pipeline_v1`, foliage mode): at 09:36:53 UTC
(`142a6558...`) and 09:39:41 UTC (`baee65e4...`). For each green object found, the app gives its
area in pixels and its centre, on a 1080 x 1440 copy of the photo (`analysis/analysis-input.png`),
and no scale. Kept in `experiments/round2-benchmark-plants/data/<id>/` (the photo, the app's input copy,
its reports and the manifest; the app's overlay picture is not kept); SHA-256 of the photos
`bdd63ae7...` and `ccafad89...`, matching each package's manifest. The app's own outline of each plant is the
reference mask: its edge rule is not known.

| Photo | Objects found by the app |
|---|---|
| 09:36:53 | 4: NE and NW merged into one, the other two rosettes, the green square on the black card |
| 09:39:41 | 5: the four rosettes separately and the green square |

*Calliper readings* (Aaron, 2026-10-28, vernier calliper; the spacings his best estimate from
several readings). Base sides: north 187.76, south 187.90, west 187.74, east 187.83 mm (mean
187.81). Rosette centre to centre: NW to NE, NE to SE, NW to SW and SW to SE each 70.0 mm (the
last given as "NE:SE" a second time, taken to be SW:SE). Heights and diameters: 15.1.

*Method.* `experiments/round2-benchmark-plants/`, on the files above only:

1. The base's four corners are found in `analysis-input.png` from the yellow of its top face.
2. A plane-to-plane map (homography) takes them to a 187.81 mm square: the scale at the base's
   top face, with any tilt of the phone corrected within that plane.
3. Each object's area in mm2 is its app area in pixels times the map's local area factor at its
   centre.
4. Height check, reported and not applied: the four rosette centres (the beads, 12.8 to 19.1 mm
   above the base) mapped onto the base plane give their spacings in mm, against the 70.0 mm
   measured. The ratio shows how much larger the rosettes read at bead height than at the base.
   Applying it is a decision for Aaron, labelled as one.
5. Compared with: the 3D scan per rosette (15.5e: NE 2009.9, SE 1343.7, NW 753.4, SW 413.7 mm2);
   and the rig's area of tray 8 in its 20 photos of 09:20:53 to 09:58:53 UTC (rig.db read-only,
   3986 to 4054 mm2). The rig gives only the tray's total, so the phone's four rosettes plus the
   green square are compared with it.

*Pass rule.* None set before the analysis.

*Not covered.* The rosettes' own height range (leaves from the base to 19.4 to 28.0 mm above it)
beyond the height check; living plants (#223); the app's edge rule, which is not known.

*Result* (2026-10-28). Script `experiments/round2-benchmark-plants/phone_scan.py`, run from the
repository root as `phone_scan.py docs/figures/17.13 experiments/round2-benchmark-plants/data
experiments/round2-benchmark-plants/data/142a6558 experiments/round2-benchmark-plants/data/baee65e4`;
values in `experiments/round2-benchmark-plants/data/results.csv`. A merged object is named by the
beads inside the app's box for it. The rig's side: `rig_tray8.py 2026-10-28T09:20
2026-10-28T09:59` (rig.db read-only; captures with tray 8 placed alone in its slot). Areas in mm2.

The base was found as a clean four-sided outline in both photos: sides 574 to 577 px (09:36:53)
and 657 to 664 px (09:39:41), so the phone was about 15% nearer for the second.

*Height check (step 4).* The beads, mapped onto the base plane, lie 72.20 to 72.81 mm apart
(09:36:53) and 73.05 to 73.68 mm apart (09:39:41), against 70.0 mm measured: 3.1% to 5.3% long.
At bead height, areas read 7.6% large in the first photo and 9.7% large in the nearer second
(the mean of the squared ratios). The phone was close (its focus setting gives 44 and 37 cm), so height
counts about 4 times more per mm than on the rig: about 0.6% per mm at the beads, against 0.145%.

| Object | 09:36:53, at the base | 09:39:41, at the base | 09:39:41, divided by the bead factor | 3D scan (15.5e) |
|---|---|---|---|---|
| NE | 2777.7 (NE + NW, merged) | 2081.0 | 1896.4 | 2009.9 |
| SE | 1258.1 | 1298.5 | 1183.4 | 1343.7 |
| NW | (merged) | 758.9 | 691.6 | 753.4 |
| SW | 365.7 | 394.7 | 359.7 | 413.7 |
| Four rosettes | 4401.5 | 4533.1 | 4131.1 | 4520.7 |
| Green square on the black card | 123.6 | 126.2 | not divided (flat) | |

*Repeatability, two photos.* At the base, the two photos differ by 2.2% (NE + NW), 3.2% (SE) and
7.9% (SW). Divided by each photo's own bead factor, by 0.2%, 1.2% and 5.9% (each against the first photo). The measured height
effect accounts for most of the difference between them.

*Against the 3D scan.* At the base, the phone reads within 4.6% of the scan for each rosette (NE
+3.5%, SE -3.4%, NW +0.7%, SW -4.6%). Divided by the bead factor, 5.6% (NE) to 13.1% (SW) below it.
The scan counts the white beads (15.5e); whether the phone app counts them is not known. The two
are not independent: the 3D scan was made by the same application, on an iPhone with LiDAR, and
the phone scan by a beta version of it on Android, so they may share the rule for where a leaf
ends. The 3D scan is the least reliable of the three instruments, an order of size with very low
precision (Aaron, 2026-10-28): neither its agreement with the phone nor its 10% to 39% gap from
the rig in 15.5e confirms anything.

*Against the rig.* The rig's tray 8 area in the 39 photos of 09:20:53 to 09:58:53 UTC (all
counted, North 6, green threshold 0.1): median 4021.6, range 3986.4 to 4054.0. (The method said
20 photos: a miscount of the same span.) The rig gives the tray's total, so it is compared with
the four rosettes plus the green square:

| Phone photo | Phone total, at the base | Rig against it | Phone total, divided by the bead factor | Rig against it |
|---|---|---|---|---|
| 09:36:53 | 4525.1 | -11.1% | 4214.3 | -4.6% |
| 09:39:41 | 4659.3 | -13.7% | 4257.3 | -5.5% |

*What it shows.* The rig reads the benchmark 4.6% to 13.7% smaller than the phone scan, depending
on which phone scale is taken. The true top-down area lies between the two phone scales or below
them: most leaf surface sits between the base and the leaf tips (12.8 to 28.0 mm up), and a leaf
above the beads reads even larger than the bead factor allows for. The rig has its own, smaller,
height effect the other way: at about 0.145% per mm (15.5), rosettes 17 to 23 mm above the tray top
read about 2.5% to 3.4% large, so the rig's shortfall at true scale is larger, not smaller.

*Limits of the evidence.* Two phone photos, one benchmark, one day. The app is a beta version;
its edge rule is not known and has not been checked, and it found the NE and NW rosettes as one in the first photo. The bead centres are the
middle of each white blob, at bead height, which the callipers measured centre to centre. The
green square is not scaled for its own height, which is below the base's top face. No pass rule
was set. A tray's plant in the run is measured by the rig only, so the comparison holds for this
benchmark and this tray, not for each slot.

*Decision* (Aaron, 2026-10-28, labelled as one): the reference is the phone at the bead-height
scale, 4131.1 mm2 for the four rosettes in the 09:39:41 photo (NE 1896.4, SE 1183.4, NW 691.6, SW
359.7). Against it, the rig reads the benchmark about 5% small (4.6% and 5.5% against the two
photos, totals with the green square). Two effects not allowed for work in opposite directions:
leaf tips above the beads would make the true area smaller and the rig's shortfall less, and the
rig's own height effect (2.5% to 3.4% large, above) would make its shortfall at true scale more.

*What the data provides* (talked through with Aaron, 2026-10-28):

1. A reference for the benchmark's area seen from above, built from three parts. The scale comes
   from vernier calliper readings of the base itself, independent of any application; the tilt
   correction from the base's four corners, plain plane geometry; each rosette's outline from the
   beta phone application, the one unchecked part. The reference is as good as that outline.
2. A measurement, not an estimate, of the height effect at close range: the measured 70.0 mm bead
   spacing reads 3% to 5% long in the photos, so areas at bead height read 8% to 10% large. Taking
   each photo's own effect out brings the two photos, taken from different distances, together.
3. The rig reads the benchmark about 5% small against that reference, at the edge of the final
   target of 5% per tray. Part or all of it may be the rig's edge rule (a flat 10 mm circle read
   21% small in round 1, 15.5), but the application's edge rule is unchecked as well, so which is
   nearer the truth is not known. Where a leaf ends is the largest open question, and the plant
   segmentation comparison with ImageJ (#297) is the check on it.

![Corners and beads found, 09:39:41](figures/17.13/baee65e4-corners-beads.jpg)

*The 09:39:41 UTC phone photo at the app's 1080 x 1440 size, with the base's four corners
(magenta dots and outline) and the four beads (magenta rings) found by `phone_scan.py`. The
09:36:53 picture is `figures/17.13/142a6558-corners-beads.jpg`.*

### 17.14 The benchmark rosettes measured by the supervisor with a phone app (#297, noted 2026-10-29)

**Label: reference comparison** (a reference value only; not yet compared with the rig). Given by
Aaron on 2026-10-29: the supervisor's areas of the four rosettes of "Benchy Yellow-4" (15.1),
measured on 29 October with the app iPhonoType on two phones.

| Rosette | iPhone (mm²) | Galaxy S24 (as given: px; cm) | Galaxy S24 px per cm² (computed) |
|---|---|---|---|
| NE | 1692.05 | 3391 px; 3.63 | 934 |
| SE | 1064.17 | 7428 px; 6.75 | 1100 |
| NW | 611.92 | 21243 px; 19.31 | 1100 |
| SW | 325.37 | 13770 px; 12.51 | 1101 |

The iPhone areas are in mm² (Aaron, 2026-10-29) and follow the size order of the 3D scan
(15.5e: NE 2009.9, SE 1343.7, NW 753.4, SW 413.7 mm²). The Galaxy S24 areas were given in "cm",
taken to be cm². They do not agree with the iPhone or the 3D scan: their order runs the other
way (NW largest, NE smallest), and NE has a different px per cm² from the other three. Recorded as
given; whether the Galaxy labels or the NE reading are mixed up is not known.

*Method as given.* The supervisor's segmentation uses SAM 2.1 small. His description: "for SAM 2.1
small: it auto-generate points and box prompts from RGB color-shape cues, run SAM 2.1 small locally
via ONNX Runtime with cached image embeddings, and then post-process the overlapping masks before
measuring each plant region." He recommends this approach for #297.

*Not known yet.* The iPhone model; how the app sets its scale and which height it applies to;
the time of day. The photos and the app's outlines are not kept in the repository.

## 18. Tag edges against tag spacing in the stored photos (issue #286, method written 2026-10-25, before the analysis)

**Label: development check.** Step 1 of the plan in issue #286: section 17.6 found the scale from
tag edges 1.4 to 2.5% below the scale from tag spacing in three photos. This section measures the
same thing in every stored photo that shows calibration sheets, with no new photos and no camera.

**Question.** Is the edges/spacing ratio the same in every photo, or does it change with exposure
time, gain, lens position, slot or distance from the image centre? A constant ratio could be
corrected once; a changing one could not.

**Photos.** Read only, nothing under `/var/lib/npec-rig/` is written:

1. The 22 October calibration (`20261022T072523939958`) and the rounds of its validation
   (`20261022T072759980696`, sheets in all 12 slots).
2. The two photos of 23 October 14:16:53 and 14:17:53 UTC (17.6, two sheets).
3. Every other calibration and validation photo still on disk: 16 calibration and 31 validation
   photos in `rig/`, and 88 calibration photos from before #103 in `calibration/frames/`.

**Tags.** The tag corners stored with each photo in `rig.db` (`capture_analysis`, kind `tags`,
version 2), opened read-only. Where none are stored, tags are detected again with
`tags.detect_tags`, the rig's detector, and the table says which. Only calibration sheet tags (IDs
300 to 449) are used.

**Sheets and slots.** Tags are grouped into printed sheets with the rig's own grouping
(`certainty_map.group_sheets`, with the scale field of the calibration the photo belongs to), and
each sheet is named by its slot with `certainty_map.sheets_by_slot` and the saved slot layout of
that calibration. A photo the grouping refuses (two sheets touching) or one without a slot layout
is listed with the reason; its sheets are still measured, by image position.

**The measurement, per pair of tags.** For two tags of one sheet that lie on the same page of the
sheet manifest (`reference/calibration-sheets/apriltags-36h11-30mm-a4-300-449.manifest.json`) and
whose designed centres are 30 to 90 mm apart:

- edge scale = mean side of the two tags in pixels / 30.0 mm (the calliper value, CLAUDE.md
  Facts; the rig uses the same mean side, `calibration.py:339`);
- spacing scale = distance between the two tag centres in pixels / designed distance in mm. A
  tag's centre is the mean of its four corners (`tags.py:139`), so a shift of all four corners
  toward the middle of the tag does not move it;
- ratio = edge scale / spacing scale. Below 1 means edges read short.

Both scales are taken at the same place in the same photo, so the ratio does not depend on the
scale field, the camera height or the print scale (the 180 mm bars agree with the design within
0.05%, section 3). Per sheet: the median ratio of its pairs and their middle half, and the ratio
also split into pairs across the page (37.5 mm) and down it (41.1 mm). The shortfall is also
given in pixels per edge, (30.0 mm x spacing scale - mean side) / 2: a corner finder that sits a
fixed number of pixels inside the black square gives the same pixels per edge at every scale.

**Recorded with each sheet:** photo, kind (calibration or validation), calibration, slot, sheet
centre and its distance from the image centre (4576, 3472), tags and pairs, exposure time,
analogue gain, colour gains and lens position (from the photo's sidecar, or for the older
calibration photos the lens position in the calibration file only), the calibration's
`calibration_tag_size_mm`, and where the tags came from.

**Check before the full run.** On `20261022T072523939958` the script must give the 17.6 result:
median 0.986, middle half 0.982 to 0.990. If it does not, the difference is found before any other
photo is measured.

**Output.** One table (one row per photo and sheet) and charts of the ratio by slot, against
distance from the image centre, and against exposure time. Script:
`experiments/round2-tagedge/`.

**Limits of the evidence (as planned).** The photos were taken for calibration and validation, not
for this question: exposure and lens position were not varied on purpose, and may change together.
The sheets lay where trays put them, at pot or tray-top height. A ratio that differs between
photos taken at different exposures shows that something changed between them, not that exposure
caused it. The older calibration photos may come from before the rig was rebuilt; the ratio does
not depend on the rig's geometry, but their sheets may be other prints.

### 18.1 Results (2026-10-25)

**Changes to the method while running it.** Six calibration files of an older format (21 and 22
September) no longer load in the rig; the script reads only their scale field, lens position and
tag size from them. Three calibration photos with no saved calibration (16 October 14:05 and
14:07, 23 October 09:14) were grouped with the calibration before them; none of them had a sheet
with pairs. The two 17.6 photos are experiment stills, read from the experiment folder; the second
had no stored tags and was detected again. In two validation photos a sheet lay off its slot, so the rig's slot
naming refused the photo; their sheets are measured but carry no slot name. The calibration files store the tag size the operator
entered: 30.0 or 30.02 mm, and 29.3106 mm (the previous rig's size, entered by mistake) for five
photos of 21 September whose sheets were the current 30 mm prints (section 3). The ratio uses
30.0 mm for every photo, so this entry does not affect it.

**Check.** On the 22 October calibration the script gives a median of 0.9857 over its 12 sheets
(1,781 pairs), against 0.986 in 17.6; on the two 17.6 stills 0.977 to 0.979 per sheet, against
0.975 to 0.980 in 17.6 (there a ratio of mean scales, here the median of pairs).

| Photos | Photos, sheets, pairs | Edges / spacing, median per photo | Inset per edge, px |
|---|---|---|---|
| Calibration and validation photos, 8 to 21 October | 38, 456 | 0.9857 to 0.9889, median 0.9875 | 0.8 to 1.1 |
| The same, 22 October (calibration 07:25 and its 3 validation rounds, a validation round at 07:17) | 6, 72 | 0.9807 to 0.9866 | 1.0 to 1.4 |
| Experiment 18 stills, 23 October 14:16 and 14:17 (17.6) | 2, 4 | 0.9776 to 0.9779 | 1.6 to 1.7 |
| Calibration photos before #103, 21 September to 8 October (73 of 88 with sheets in pairs) | 73, 935 | 0.9582 to 0.9886, median 0.9784 | 0.8 to 3.0 |

All 1,467 sheets in 119 photos read below 1: no photo has tag edges as long as their spacing says.

**Not constant.** From 8 to 21 October, 38 photos at exposures 2,338 to 4,001 µs agree within
0.003 (0.9857 to 0.9889). The 22 October photos are lower, and the 23 October stills lower again.
Within one photo the pairs spread more than that: the middle half of a sheet's pairs is about
0.008 wide.

**Exposure.** Not shown to be the cause. The same exposure, 4,001 µs, gave 0.9870 on 9 October and
0.9807 on 22 October 07:17. Exposure was never varied on purpose; the stills of 23 October were at
4,988 µs, the highest of the set.

**The edges move, the spacing does not.** Slot by slot from the 22 October calibration to its
validation rounds and the 23 October stills, the spacing scale stays within about 0.5% (sheets
were moved and laid on different trays between photos), while the edge scale of North 1 went from
4.849 px/mm (calibration) to 4.815 (07:17 the same morning) and 4.811 (23 October, tray top). In the
South 1 sheet on the pots of tray 12 on 23 October the spacing scale was 4.965 px/mm against 4.945
at the calibration, +0.4%: either the magnification changed after the calibration or that sheet
lay about 3 mm higher than the calibration's. These data cannot tell the two apart.

**Older photos.** The calibration photos from before #103 read lower and spread more (0.958 to
0.989). Those before 29 September have tags 131 to 136 px across against 145 to 147 px since, so
they come from an earlier geometry of the rig; they have no exposure record; their lens positions
(6.04 to 6.38) changed together with the date and the setup. A trend with lens position is visible
(about 0.987 at 6.04 to 6.16, about 0.975 at 6.30 to 6.38) but cannot be separated from those.

**Across the frame.** Against each photo's own median, slots North 5 and South 5 read 0.004 to
0.005 lower in every photo since 8 October; the other 10 slots lie within 0.002. There is no
pattern with distance from the image centre beyond that. Pairs across the page (37.5 mm) and down
it (41.1 mm) give the same median (0.9866, 0.9868).

**What it means for areas.** The rig measures areas with the scale field fitted to the tag edges
of the calibration photo (`calibration.py:339`), a smooth plane over all 12 sheets, not with each
sheet's own edges. Compared at each sheet's centre with that sheet's spacing scale, the field of
the calibration in use since 22 October is low by 0.6% to 2.0% in length, so areas read high by:

| Slot | N1 | N2 | N3 | N4 | N5 | N6 | S1 | S2 | S3 | S4 | S5 | S6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Area read high, % | +3.9 | +4.1 | +2.5 | +1.4 | +3.6 | +3.6 | +2.9 | +3.5 | +1.1 | +1.7 | +3.6 | +2.8 |

(`experiments/round2-tagedge/field_vs_spacing.py docs/figures/18/sheets.csv 20261022T072523939958
2026-10-22/072523_939958`). This is in every photo measured with that calibration, with no
warning; validation measures with tag edges and cannot see it. The difference between slots is
larger than the slots' own edge ratios suggest, because the plane does not follow each sheet.
These are the spacing scales of the sheets in the calibration photo, at their heights then. Because
the edge ratio changes between photos, one correction factor taken from the calibration photo would
not hold for later photos; scale from spacing does not depend on where an edge is found.

**Edge inset in pixels.** The shortfall is about 1 px per tag edge in the photos since 8
October and up to 3 px in the older ones. A fixed inset in pixels is what a corner finder placed
a little inside a blurred black square would give; it is consistent with blur, but blur was not
measured, so this is not shown to be the cause.

![Edge scale against spacing scale: each photo by date and by exposure, each sheet by slot and by distance from the image centre](figures/18/tag-edges-against-spacing.png)

*Figure 18a. Edge scale over spacing scale. (a) Each photo's median over its sheets, by date. (b)
The photos since 8 October by exposure time. (c) Each sheet since 8 October against its photo's
median, by slot. (d) The same against the sheet's distance from the image centre. Made with
`experiments/round2-tagedge/measure.py` and `chart.py` (commands in their docstrings); the table is
`docs/figures/18/sheets.csv`.*

### 18.2 The flat green target over two days (2026-10-25)

**Label: development check.** The target of 17.5 has lain on tray 10 (North 1) since 23 October
14:02 UTC. The rig reads it in every experiment still as tray 10's green area, so its history
needs no new photo. Read from `rig.db` (`tray_reading`, tray 10, read-only), 2,307 stills from
23 October 14:05 to 25 October 20:39 UTC, with the calibration of 22 October.

| Exposure | Stills | Area read, mm² (median, range) | Against callipers (22,455 mm², the re-measurement of 17.6) |
|---|---|---|---|
| 4,832 to 5,300 µs, gain 1.0 (lights on, steady) | 2,198 | 23,815 (23,724 to 23,889) | +6.1% (+5.7% to +6.4%) |
| 5,404 to 29,932 µs, gain 1.0 to 1.5 (lights changing) | 95 | 23,773 (23,585 to 23,856) | +5.0% to +6.2% |
| 30,036 to 50,771 µs, gain 2.0 | 8 | 23,621 (23,606 to 23,681) | +5.1% to +5.5% |

The first calliper measurement (17.5, 22,515.7 mm²) is 0.3% larger and would give +5.8% under steady light. Under steady light the area repeats within 0.7% (range), over two days. While the lights change it
reads up to about 1% lower. Six dark photos (gain 4) find no target or part of it and are left out.

**Where the 6% comes from, in the 23 October 14:16 still.** Two measured parts, no model:

- **Mask edge, +2.2%.** Against the spacing scale of the 9 tags lying beside the target at the
  same height (4.923 px/mm), the target's calliper side (149.85 mm) is 737.7 px. Its mask is
  748.6 px across west to east and 743.3 px north to south (the mean over the middle 200 rows or
  columns), +10.9 and +5.6 px.
- **Scale, +3.5%.** The 22 October calibration's scale field at the target's centre is 4.840
  px/mm, against 4.923 from the tags beside it: 1.7% low in length.

Together +5.8%, against +6.0% read in that still (23,800 mm²) and +6.1% over two days. Height is
inside the scale part: the tags beside the target lie at its height.

**The mask edge.** Across the middle of each edge, the mask ends 0.5 to 4.7 px outside the point
where the green channel is half way between tray and target. The target lies on the blue tray;
the green index (`segmentation.py`) is a ratio of colours, so at a blurred edge where the target's
green mixes with the darker blue it stays above the threshold for some pixels beyond the half-way
point. On soil or black pots the mixture is different, so this result does not give the edge error
for plants: in round 1, small red shapes read 16% to 21% small with a different threshold (15.5).

![Profiles across the four edges of the flat green target, with the mask edge and the half-brightness point](figures/18/target-edges-2026-10-23.png)

*Figure 18b. The flat green target in still 141653_607387 (23 October 14:16:53 UTC): the green
channel and the green index across the middle 200 px of each edge, the mask edge (orange) and the
half-brightness point. On the north to south second edge a white calibration sheet lies a few
millimetres south of the target, which raises the green channel there. Made with `experiments/round2-tagedge/target_edges.py`
(command in its docstring).*

### 18.3 Limits of the evidence

- The photos were taken for calibration and validation; exposure, lens position and the sheets'
  heights were not varied on purpose, and changed together with the date.
- The cause of the shortfall is not shown. It changes between photos taken minutes apart (22
  October 07:17 against 07:25) and between days.
- The spacing is trusted from the print: the 180 mm bars agree with the design within 0.05%
  (section 3). Paper that curls would make spacing read short, the other direction.
- The target's mask edge was measured on one still, on the blue tray. Not on soil, pots or leaves
  (on the pots: 18.4).
- Nothing in the rig's code was changed.

### 18.4 Sheets on the pots through a lights ramp, and the target raised (2026-10-26)

**Label: development check.** Planned in issue #286 on 25 October, before the sheets went in: no
camera setting was changed, so the chamber's own lights ramp is the only change in exposure.
Before the first still of 26 October 07:44 UTC (lights off), Aaron put measured 30 mm sheets on the
pots of trays 9, 11 and 12 (South 1, South 4, South 6 that day), moved the partial sheet of tray 10
(North 1) from the tray top onto the pots, and moved the green target of 17.5 onto the pots too.
Measured with `measure.py --stills` from the stored tags of every still, 26 October 00:00 to 08:22
UTC, and for comparison 25 October 07:00 to 08:59 and 12:00 to 12:59 (the tray 10 sheet alone, on
the tray top). Calibration of 22 October. Tables: `figures/18/sheets-2026-10-25.csv` and
`sheets-2026-10-26.csv`.

**Exposure.** Per sheet, the edge to spacing ratio:

| Sheet | Lights on, 08:01 to 08:09 (11 to 61 ms, gain 1.5 to 4) | 08:12 to 08:22 (5 to 10 ms, gain 1.0) | Spacing scale over the ramp, px/mm |
|---|---|---|---|
| North 1 (pots) | 0.9725 to 0.9747 | 0.9750 to 0.9768 | 4.952 to 4.961 |
| South 1 | 0.9758 to 0.9776 | 0.9781 to 0.9796 | 4.958 to 4.961 |
| South 4 | 0.9822 to 0.9832 | 0.9825 to 0.9834 | 4.944 to 4.946 |
| South 6 | 0.9842 to 0.9861 | 0.9861 to 0.9872 | 5.004 to 5.007 |

On 25 October the tray 10 sheet gave 0.9715 to 0.9731 at 11 to 31 ms and 0.9756 to 0.9780 under
steady light (4,988 µs, gain 1.0), with a spacing scale of 4.924 to 4.933 px/mm all day. So over a
ramp the edges change by 0.1% to 0.5% in length while the spacing holds within 0.2%. Exposure moves
the edge shortfall a little, but it does not explain most of it, and the sheets differ more from
each other (0.975 to 0.987) than any one changes with exposure. In the stills with the lights off
(66 ms, gain 4) the ratio is 0.986 to 0.995: the edges read close to the spacing in a dark photo.

**The calibration against the sheets on the pots**, still 082253_610657, area read high from
scale alone (`field_vs_spacing.py`): North 1 +4.5%, South 1 +3.6%, South 4 +1.6%, South 6 +3.4%.
The values of 18.2's slot table for the same slots are +3.9%, +2.9%, +1.7% and +2.8%, taken from
other sheets in other places within each slot.

**The target raised onto the pots.** Tray 10's green pixel count went from 558,496 (median of 60
stills, 25 October 12:00 UTC) to 570,067 (10 stills, 26 October 08:10 to 08:19 UTC), +2.1%. The tags
of the North 1 sheet moved from 4.927 to 4.956 px/mm, which predicts +1.2% for the same move. Its
area now reads 24,341 mm², +8.4% against the calliper area of 17.6:

- **Scale, +4.9%.** The calibration's field at the target's centre is 4.839 px/mm, against 4.956
  from the tags on the pots beside it. On the tray top the height difference had hidden part of
  this (18.2: +3.5%).
- **Mask edge, +3.4%.** At 4.956 px/mm the calliper side (149.86 mm) is 742.7 px. Across the middle
  200 rows or columns the mask is 763.4 px west to east and 750.2 px north to south (+20.7 and +7.5
  px). The mask ends 10.6 and 10.4 px outside the half-brightness point on the west and east edges
  and 3.4 and 4.8 px on the north and south edges (figure 18c). On the west and east edges the green
  channel rises slowly over about 10 px outside the target before its sharp edge.

So the same target, moved about 9 mm up and onto another background, gained 1.2 points of mask
edge error. The mask edge depends on what lies around and under an object, not only on the object.

![Profiles across the four edges of the green target on the pots](figures/18/target-edges-2026-10-26-on-pots.png)

*Figure 18c. The green target on the pots of tray 10 in still 082253_610657 (26 October 08:22:53
UTC), as figure 18b. Made with `experiments/round2-tagedge/target_edges.py PHOTO 795 2041 OUT 742.7`.*

**Limits.** One ramp, with the lights; exposure and light level change together. The sheets were
not in the same places as in the calibration photo. The target's edges were measured on one still.
Why the green channel rises outside the west and east edges is not shown.

### 18.5 Green test squares on the pots: the mask edge by size (method written 2026-10-26, before the session)

**Label: development check.** Purpose: measure how much the green mask adds at the edge of a flat
green object, by object size, with the scale error removed. The result becomes a rule in the error
band (issue #286, agreed 2026-10-26). A one-time measurement by us; researchers need no green test
squares.

**Objects.** Twelve green test squares, 3D printed by Aaron in the green of the 150 mm target (17.5),
measured by Aaron on 2026-10-26 with the NEIKO callipers, 3 readings per side and, for six of them,
3 of the thickness. Square C's second Y reading was first written as 0.03 and corrected by Aaron to
9.93.

| Square | Size | X mean (mm) | X range | Y mean (mm) | Y range | Thickness mean (mm) | Calliper area (mm²) |
|---|---|---|---|---|---|---|---|
| A | 10 mm | 9.953 | 0.04 | 9.907 | 0.01 | 0.650 | 98.60 |
| B | 10 mm | 9.953 | 0.04 | 9.943 | 0.06 | not measured | 98.97 |
| C | 10 mm | 9.947 | 0.03 | 9.940 | 0.05 | 0.650 | 98.87 |
| D | 10 mm | 9.910 | 0.05 | 9.983 | 0.03 | not measured | 98.93 |
| H | 20 mm | 19.950 | 0.12 | 19.920 | 0.06 | 0.657 | 397.40 |
| E | 20 mm | 19.953 | 0.03 | 19.933 | 0.02 | not measured | 397.74 |
| F | 20 mm | 20.007 | 0.04 | 19.957 | 0.03 | 0.640 | 399.27 |
| G | 20 mm | 19.957 | 0.08 | 19.983 | 0.06 | not measured | 398.80 |
| K | 40 mm | 40.007 | 0.07 | 39.990 | 0.08 | 0.647 | 1,599.87 |
| L | 40 mm | 39.970 | 0.06 | 39.930 | 0.07 | not measured | 1,596.00 |
| I | 55 mm | 54.957 | 0.04 | 54.930 | 0.09 | 0.657 | 3,018.77 |
| J | 55 mm | 54.973 | 0.09 | 54.993 | 0.07 | not measured | 3,023.17 |

**Correction (2026-11-27): the letters D and F are swapped in this section.** The square called
D here, 10 mm, is the one Aaron calls F, and the square called F here, 20 mm, is the one he calls
D. Found while placing the squares for the M5 acceptance test (section 51, issue #78): his
callipers of F on 2026-11-26, 3 readings per side (9.96 / 9.96 / 9.96 and 9.92 / 9.91 / 9.90 mm,
mean 9.960 x 9.910 mm, 98.7 mm²), agree to 0.2% with the row labelled D above (98.93 mm²), and
his size list makes D 20 mm and F 10 mm. No reading in this section changes: each square's error
was worked out against the calliper area in its own row, so each row's size and area still belong
together and only the two letters are wrong. The letters are left as they were written, here, in
the sections that follow, in `figures/18/*.csv` and in `experiments/round2-tagedge/`; section 51
uses Aaron's letters and scores D and F against the rows labelled the other way round (issue
#573).

The callipers are not trusted beyond 0.1 mm (section 3): about ±2% in area on a 10 mm square, ±1% on
20 mm, ±0.5% on 40 mm and ±0.4% on 55 mm. The repeat readings spread by 0.01 to 0.12 mm. Thickness
(about 0.65 mm) raises a square's top about +0.09% in area (0.145% per mm), not corrected.

**Placement.** One square per pot on the pot tops of trays that carry a tag sheet on their pots
(trays 9 to 12, 18.4), at least 10 mm from each other and from the tag sheet, taped underneath only.
Aaron records the tray and cell of each square; cell A1 holds the tray tag. The 150 mm target stays on
the pots of tray 10.

**Session.** 60 to 90 minutes of the experiment's own stills (one per minute) under steady light,
no camera setting changed. Stills during a lights ramp are left out.

**Analysis** (read-only, a script in `experiments/round2-tagedge/`):

1. In each still, the green threshold's mask (`segmentation.py`, threshold 0.1), split into
   connected pieces. Each square is the piece inside its recorded cell.
2. The scale beside it: the tag spacing of the tag sheet on the same tray (median over its pairs,
   `measure.py`), at the same height. Not the calibration's scale field.
3. Per square and still: area read = pixels / scale²; error = area read / calliper area - 1.
4. The edge width: (area read - calliper area) / perimeter, in mm, and in px at that scale. If the
   mask adds a fixed width at the edge, this width is the same for every size and the error falls
   as 1 / size. That is the rule to check. If the width changes with size, the rule is a table by
   size instead.
5. Spread: per square over the stills, and between the copies of one size.

**What it covers and does not.** Flat green squares at pot height, on black pot tops, under the
chamber lights at their steady level, with the threshold of 17.5. Not soil, not leaves, not plant
shapes: a rosette has more edge per area than a square of the same area, which the width (step 4)
is meant to carry over, but that is not shown here.

**Results (2026-10-26).** Placed 10:42 UTC on the pot tops of trays 7 to 12, cells as Aaron
recorded them (G on tray 7, which has plants and no tag sheet, and D on tray 8, which has no tag
sheet: both take the median tag spacing scale of the tag sheets in the photo, less certain, about
±0.8% in length). Three backgrounds, one after the other, each read with
`experiments/round2-tagedge/squares.py` (each square matched by size and by its cell's distance
from the tray tag; every match checked by eye on crops):

1. **Open pot tops**, 10:45 to 11:58 UTC, 66 to 73 stills per square. Some squares lie over the
   dark pot opening, some on the light plastic rim.
2. **A dark layer under the squares**, laid by Aaron at 12:00 UTC, the plastic rims still in view;
   12:05 to 13:15 UTC, about 69 stills (the last few while Aaron changed the layout; without the stills
   after 13:10 every median moves by 0.2 points or less).
3. **Black paper only** (0.33 mm thick), no plastic in view, from 13:19 UTC; 13:22 to 13:48 UTC,
   26 stills.

| Square | Size | Open pot tops | Dark layer | Black paper | Edge width on black paper (mm) |
|---|---|---|---|---|---|
| A | 10 mm | +16.8% | +34.2% | +28.5% | 0.71 |
| B | 10 mm | +28.6% | +40.6% | +31.8% | 0.80 |
| C | 10 mm | -27.1% | -18.0% | +9.0% | 0.22 |
| D | 10 mm | +18.8% | +28.3% | +30.1% | 0.75 |
| H | 20 mm | +23.1% | +24.3% | +18.2% | 0.91 |
| E | 20 mm | +18.1% | +21.4% | +14.6% | 0.73 |
| F | 20 mm | +4.4% | +7.5% | +9.2% | 0.46 |
| G | 20 mm | -5.4% | -1.3% | -1.0% | -0.05 |
| K | 40 mm | +11.2% | +9.7% | +8.0% | 0.79 |
| L | 40 mm | +7.9% | +9.1% | +6.0% | 0.60 |
| I | 55 mm | +4.2% | -1.9% | +6.5% | 0.89 |
| J | 55 mm | +5.1% | +5.3% | +7.7% | 1.06 |

Medians over the stills. Within one background each square repeats within ±3 points from still
to still. Tables: `figures/18/squares-open.csv`, `squares-darklayer.csv`, `squares-paper.csv`.

- **The background decides the sign and size of the error.** Over a dark opening the mask grows:
  just outside the edge the pixels are dark (20 to 50 of 255) with green 5 to 20 counts above red
  and blue, fading over about 12 px; the index divides by brightness, so these pass the threshold.
  On a bright white rim the mask shrinks: square C read -27% there (figure 18d).
- **On black paper every square but G reads high**, and the mask adds a strip 0 to 1.1 mm wide
  (0.2 to 1.1 mm for all but G) at every edge: up to +32% on 10 mm squares, +18% on 20 mm, +8% on
  40 and 55 mm. C and G looked paler, more brightly lit, than the others (figure 18e).

![The squares on open pot tops: C on a bright rim, E, H over dark openings, G beside soil](figures/18/squares-open-crops.jpg)

*Figure 18d. Squares C, E, G and H in still 105253_615512 (26 October 10:52:53 UTC), the mask
outline in red. Made with `squares.py` and the crop code of this section.*

![The squares on black paper](figures/18/squares-paper-crops.jpg)

*Figure 18e. Squares B, C, F, G and J on black paper in still 134753_674253 (13:47:53 UTC).*

**What this does and does not show.** It shows how the green threshold treats the edge of a flat,
uniformly green object on these backgrounds. It does not give the segmentation error for plants:
leaves are not flat or of one colour, and soil is neither black paper nor a pot opening. No error
band for plant segmentation is derived from it (Aaron, 2026-10-26).

### 18.6 The scale from tag spacing, checked on the stored photos (2026-10-26)

**Label: development check.** The fix of #286 step 4 (branch `286-spacing-scale`): the scale field
fitted to tag spacing instead of tag edges, and validation scored by tag spacing. Run read-only on
stored tags with that branch's code:

- The 22 October calibration (`20261022T072523939958`, photo `rig/2026-10-22/072523_939958`, 345
  tags, 1,791 pairs) refitted: residual 0.66% (edges: 0.58%).
- Against the tag sheets on the pots on 26 October 08:22 UTC (18.4), area read from scale alone:
  **-1.6% to +1.5%** with the refitted scale, **+1.0% to +4.8%** with the scale in use (13 groups
  of tags, 1 to 20 tags each).
- The three stored validation rounds of 22 October, scored against the refitted scale by tag
  spacing: table median +0.1%, +0.1% and +0.6% (limit 2.5%); slots -1.5% to +1.2%.

### 18.7 The squares split into scale and mask edge, against validation (2026-10-26)

**Label: development check.** After the fix was applied on the live rig (26 October 15:32 UTC: the
22 October calibration rebuilt as twin `20261026T153214381640`, its validation scored again as
session `20261026T153214526314`, experiment 18 reprocessed), the squares of 18.5 on black paper read
from 13:22 to 18:56 UTC: 334 stills per square, all twelve found in every one (table:
`figures/18/squares-paper-long.csv`).

**Steady over time.** Each square's hourly median stays within 1 point over the 5.5 hours, except B
(+30.9% falling to +26.9%). From still to still a 10 mm square varies by about ±6 points, a 20 mm by
±3, 40 and 55 mm by ±1. Between squares of one size the spread stays: 10 mm +3% to +41% in single
stills (medians +9.7% to +29.9%), 20 mm -5% to +22% (-1.0% to +16.9%), 40 mm +5% to +9%, 55 mm +6%
to +9%.

**The split.** Each square's error read with the twin's scale field (what the rig reports) is the
sum of two parts: the scale error at the square, (tag spacing of the tag sheet on its tray / the
twin's scale there)^2 - 1, and the mask edge, measured against that tag spacing (18.5). The scale
part set against the rescored validation median of the square's slot:

| Square | Slot (tray) | Scale error at the square | Validation median, slot | Total | Mask edge |
|---|---|---|---|---|---|
| A, 10 mm | South 1 (9) | +0.26% | +0.22% | +28.8% | +28.5% |
| K, 40 mm | South 1 (9) | +0.18% | +0.22% | +8.1% | +7.9% |
| I, 55 mm | South 1 (9) | -0.15% | +0.22% | +6.3% | +6.5% |
| B, 10 mm | South 6 (11) | +0.36% | +0.63% | +29.2% | +28.7% |
| H, 20 mm | South 6 (11) | +0.66% | +0.63% | +17.6% | +16.9% |
| E, 20 mm | South 6 (11) | +0.90% | +0.63% | +14.0% | +13.0% |
| C, 10 mm | North 2 (12) | +0.37% | +0.77% | +10.1% | +9.7% |
| F, 20 mm | North 2 (12) | +0.45% | +0.77% | +9.6% | +9.1% |
| L, 40 mm | North 2 (12) | +0.86% | +0.77% | +6.9% | +6.0% |
| J, 55 mm | North 6 (10) | +0.45% | -0.03% | +7.9% | +7.4% |

Medians over the 334 stills. D (North 1, tray 8) and G (South 4, tray 7) have no tag sheet on their
tray; their scale comes from the other trays' sheets and is left out of the comparison.

D and F are named as in 18.5, where the two letters are swapped (the correction of 2026-11-27
there): the square called F here, 20 mm, is the one Aaron calls D.

- **The scale part agrees with validation**: within 0.5 points of the slot's median in every slot,
  inside the slot bands (95% at ±1.2% to ±1.7%). The bands are right for what they measure.
- **The mask edge is 6 to 30 times the scale part**, and no band covers it: validation's tag
  sheets have no green.
- **The mask edge follows the slot.** All three squares in North 2 read low for their size (10 mm
  +9.7% where the others read +28% to +30%, 20 mm +9.1% where the others read +13% to +17%), and G
  in South 4 lowest. Within one size, brighter paper goes with a smaller error (mean grey of the
  paper just outside each square in the 18:55:53 still): 10 mm, C 90 at +9.7% against A, B, D 57
  to 73 at +28% to +30%; 20 mm, G 92 at -1.0%, F 87 at +9.1%, E 89 at +13.0%, H 81 at +16.9%. Not
  for every square: L in North 2 sits on paper of 73. The index divides by brightness, so the same
  faint green tint passes on darker paper and not on brighter. Whether the tint is light reflected
  from the square or blur is not separated.

Not covered: plants, soil, the lights' other levels, and any slot without a square.

### 18.8 Four green thresholds from the literature, tried on the squares (2026-10-26)

**Label: development check.** The comment on #286 of 26 October 14:03 UTC lists the published ways
to pick out green pixels. Aaron agreed in the session of 26 October to try them offline on the
stored stills of 18.5 and 18.7. The method was agreed in that session and not written here before
the run.

**Method.** The same stills, read-only from `rig.db` and the photo files; nothing on the rig
written. Each still was decoded once, and all four methods read the same tray crops. The scale is
the tag spacing of the tag sheet on the square's tray, as in 18.5, so the error is the mask edge
plus the scale part of 18.7 (under 1 point). The squares were found and matched the same way for
every method (size, shape and distance from the tray tag, `squares.py`). The thresholds are the
published values, not tuned on these squares:

| Method | Rule | Source |
|---|---|---|
| exg (in use) | 2g - r - b above 0.1 and G above R, on r = R / (R + G + B) and so on | Woebbecke et al., 1995 |
| canopeo | 2G - R - B above 20 on 8-bit values, R/G and B/G below 0.95 | Patrignani and Ochsner, 2015 (rule as reimplemented) |
| exg_exr | (2g - r - b) - (1.4r - g) above 0 | Meyer and Camargo Neto, 2008 |
| exg_otsu | 2g - r - b above an Otsu threshold chosen per tray crop, and G above R | common practice |

Stills: pot tops 10:45 to 11:58 UTC (73), dark layer 12:05 to 13:10 (65), black paper 13:22 to
18:55 (333, the 18.7 set without its last still, 18:55:53), all at steady exposure. Code: `experiments/round2-tagedge/methods.py`, summary by
`methods_summary.py`. Table per method, background and size: `figures/18/methods.csv`.

**Results.** Edge width is the extra strip at every edge, (area - calliper area) / perimeter.
Ranges are over single stills and all three backgrounds.

| Method | Edge width, median by size | 10 mm squares | 20 mm squares | 55 mm squares | Squares found |
|---|---|---|---|---|---|
| exg (in use) | 0.56 to 0.90 mm | -33.8% to +45.9% | -6.9% to +26.3% | -2.3% to +8.6% | 97 to 100% |
| canopeo | 0.61 to 0.99 mm | -9.7% to +42.6% | +0.3% to +25.4% | -1.3% to +9.1% | 99 to 100% |
| exg_exr | 0.64 to 0.97 mm | -17.9% to +59.7% | -3.7% to +33.3% | -1.4% to +9.8% | 49 to 100% |
| exg_otsu | 0.87 to 1.18 mm | +10.5% to +47.9% | +5.5% to +59.8% | -1.2% to +9.0% | 25 to 100% |

- **None of the four removes the mask edge.** Every method reads the squares large by a strip of
  about 0.6 to 1.0 mm at each edge (median), on every background.
- **canopeo** finds every square and has fewer low readings on 10 mm squares (lowest -9.7% against
  -33.8%), but its medians are no smaller than those of exg (10 mm on black paper +29.2% against
  +28.1%).
- **exg_exr and exg_otsu** miss up to half of the squares on some backgrounds, and exg_otsu reads
  larger than exg.
- **Decision (Aaron, 2026-10-26): the green threshold in use (exg, 0.1) stays for the moment.** No
  other colour rule narrows the strip; the edge methods of 18.9 are compared on plants in #297.

**What the strip means for small areas.** A strip of fixed width is a larger share of a small
object: a square of side s gains about 4 x 0.7 / s of its area. Measured: 10 mm squares read
+17.7% to +31.5% (median by background), 55 mm squares +4.5% to +7.1%. Below 10 mm nothing was
measured. Extended to smaller squares with the same strip (an extrapolation, not a measurement), 5
mm would read about +56% and 3 mm about +93%, and a leaf has more edge for its area than a square.
For plants below the 10 mm squares, such as the young plants of the potato run, the areas are
therefore not measured, and the early part of a growth curve reads flatter than the plant grows,
because the strip's share falls as the plant grows.

**Agreed with Aaron (2026-10-26):** a green object below 100 mm² (a 10 mm square) has no measured
error; one of about 100 mm² reads about 28% high on black paper (18.7). The floor of 17.7 (100 mm²
per tray) was set from empty trays and is not an accuracy limit: 100 mm² on a tray may be several
plants, each smaller.

**Limits of the evidence.** Flat paper squares, not leaves or soil; three backgrounds and one
light level; one camera position and focus; published thresholds only, none tuned. Why the strip
is there (blur, reflected light or the JPEG's colour detail) is not separated. A trained model
(the second literature comment on #286) was not tried.

### 18.9 Edge methods on the squares (method written 2026-10-26, before the run)

**Label: development check.** The comment on #286 of 26 October 20:26 UTC lists methods that find
an object's edge instead of judging each pixel's colour. Aaron asked on 26 October to try the ones
that work on stored stills and compare them with 18.8.

**Tried on the stored stills of 18.8** (same 471 stills, same squares, same scale from the tag
sheet on each tray, read-only). Each square is first found by the threshold in use (exg, 0.1);
then, in a box 30 px larger on every side:

- **half way, linear**: the JPEG values are converted back to linear light (the sRGB curve), and
  each pixel's green is taken as 2G - R - B in linear light. The square's level is the median inside
  the exg mask shrunk by 8 px, the background's the median of a ring 20 to 30 px outside it. A pixel
  counts when it is above half way between the two, and the area is the connected piece holding
  the square's centre (Burns, 2000, the ISO 12233 idea of an edge on linear data).
- **partial area, linear**: each pixel in the box counts as the fraction (green - background) /
  (square - background), clipped to 0 to 1, summed over the pixels within 15 px of the exg mask.
  An edge pixel that is part square, part background then counts as that part (after
  Trujillo-Pino et al., 2013, simplified: no subpixel edge fit).
- **GrabCut**: OpenCV's `grabCut` (Rother et al., 2004) on the box, started from the exg mask
  shrunk by 8 px as certain square, the mask itself as probable square, the ring of 15 px around
  it as probable background and the rest as background; 5 iterations, no border matting (not in
  OpenCV).

Compared with exg from 18.8 on the same stills, by error against the calliper area and by edge
width. **Not tried:** Chan and Vese (2001), which needs a library the rig does not have; points 1
and 2 of the comment (JPEG colour detail, colour denoise, glare), which need new stills with other
camera settings.

**Results (2026-10-26).** All 471 stills; every square found by exg was read by every method. Error
against the calliper area, all three backgrounds together; ranges over single stills; edge width as
in 18.8. Table per method, background and size: `figures/18/edges.csv` (exg rows repeat 18.8).

| Method | 10 mm, median (single stills) | 20 mm | 40 mm | 55 mm | Edge width, median by size and background |
|---|---|---|---|---|---|
| exg (in use, 18.8) | +27.8% (-33.8% to +45.9%) | +11.3% (-6.9% to +26.3%) | +7.8% (+5.5% to +12.3%) | +6.5% (-2.3% to +8.6%) | 0.44 to 1.0 mm (18.8: 0.56 to 0.90 mm, by size only) |
| half way, linear | -2.9% (-8.6% to +6.6%) | +1.1% (-4.9% to +3.6%) | +0.4% (-1.5% to +1.2%) | +1.3% (-3.3% to +3.1%) | -0.09 to +0.27 mm |
| partial area, linear | +2.0% (-7.0% to +11.3%) | +2.2% (-4.8% to +10.2%) | +0.7% (-1.4% to +3.5%) | +1.3% (-4.5% to +4.1%) | -0.00 to +0.28 mm |
| GrabCut | +4.7% (-23.3% to +25.7%) | +3.1% (-3.5% to +25.0%) | +2.5% (-0.5% to +5.3%) | +3.6% (-2.8% to +12.0%) | 0.05 to 0.53 mm |

- **Half way, linear removes most of the strip.** Median error within 3 points at every size and on
  every background (10 mm: -3.6% to -1.6% by background, against +17.7% to +31.5% for exg); single
  10 mm stills within -8.6% to +6.6%, about a fifth of the exg spread. It reads 10 mm squares
  slightly small and 55 mm squares slightly large (+0.9% to +2.0% by background).
- **Partial area, linear** is close: medians +2% or less except 20 mm (+1.9% to +4.5%), with a wider
  spread on small squares (10 mm up to +11.3%).
- **GrabCut** is better than exg but has single stills off by up to 26% on small squares and keeps
  a strip of 0.3 to 0.5 mm on the large ones.
- The scale part of 18.7 (under 1 point) is still in every figure.

**Limits of the evidence.** Squares, not leaves: each square has a solid middle (8 px inside) and
clear background 20 to 30 px around it, which half way needs and plants may not have (thin leaves,
touching leaves and plants). Each square was first found by exg, so a method's result starts from
exg's object. One light level, three backgrounds, one camera position and focus. Not a band for
plants: plants are compared in #297.

## 19. Segmentation methods on the potato plants (issue #297)

### 19.1 Every method tried, on one still (2026-10-29)

**Label: development check** for the plant counts (against the known contents of the trays);
**reference comparison** for the Benchy rosettes (against the supervisor's phone app, 17.14, and
the 3D scan, 15.5e). **The method was not written before the run.** It was put together during an
exploratory session on 2026-10-29, and its settings (crop, piece size, join distance, tiles) were
chosen while looking at this still and four others of the same run. The counts below are therefore
optimistic for this still; they say which methods are worth carrying forward, not how well any of
them will do.

*Still.* Production rig, experiment 18 ("Potato Plants v001"),
`experiments/2026-10-22_df206967/stills/2026-10-29/120453_603102.jpg`, 2026-10-29 12:04:53 UTC
(13:04 Dutch time), exposure 4469 µs, gain 1.0, calibration `20261026T153214381640` (the one the
rig read it with). Copied read-only; nothing written on production.

*Truth* (Aaron, 2026-10-29, from what was planted): trays 1 to 6, 19 plants each (20 cells, A1 holds
the tag); tray 7 (North 5), 6 plants and a green benchmark, 7 green objects; tray 8 (South 2), the
Benchy (15.1): 4 plastic rosettes and a green benchmark, 5 green objects. Trays 9 to 12 hold test
targets and sheets and are not counted.

*Where it ran.* The development rig `npec-rig-01` (Raspberry Pi 5, 8 GB), offline on the copied
still; its camera and app were not used. Its accelerator is a **Hailo-10H** (HailoRT 5.1.1), not the
Hailo-8 of production, so round 1's `fast_sam_s.hef` (Hailo-8) does not run there. Models, with
SHA-256 of the files used:

| Model | Source | Runs on | SHA-256 |
|---|---|---|---|
| FastSAM-s | Hailo Model Zoo v5.1.0, hailo10h, `fast_sam_s.hef` | Hailo-10H | `d6e30803...` |
| CLIP ViT-B/32 image encoder | Hailo Model Zoo v5.1.0, hailo10h | Hailo-10H | `a831d634...` |
| CLIP ViT-B/32 text encoder | Hailo Model Zoo v5.1.0, hailo10h | Hailo-10H | `405a17c8...` |
| CLIP text tables | hailo-apps resources: `token_embedding_lut.npy`, `text_projection.npy`, `clip_tokenizer.json` | CPU | `36138bdc...`, `c1720633...`, `6d9109cc...` |
| SAM 2.1 small | `onnx-community/sam2.1-hiera-small-ONNX`, full precision: `vision_encoder.onnx` (+ data), `prompt_encoder_mask_decoder.onnx` (+ data) | CPU, ONNX Runtime 1.31.1, 4 threads | `aacf1f71...` (+ `260fd1f0...`), `079c59b2...` (+ `f9e59a58...`) |

*Shared steps, the same for every method.*

1. Tags: `npec_rig.tags.detect_tags` on the full still. Trays: `tray_placement.place_trays` with
   copies of the rig's calibration and slot layout for `20261026T153214381640`; all 12 trays placed.
2. Crop: the full width, rows from the highest to the lowest corner of the 4 corner tags; each
   corner tag (and its green holder) painted grey to 1.5 tag sides from its centre.
3. Green pieces: the green threshold in use (`ExGSegmenter`, excess green above 0.1) on a half-size
   copy; pieces of at least 0.5 mm² (at 4.86 px/mm).
4. A plant belongs to the tray its centre lies in. Areas in mm² from the calibration's scale at
   the plant's centre (tray-top height; no height correction).

*Methods.*

| Method | What counts as one plant | Area |
|---|---|---|
| exg join 3, 5, 10 mm | green pieces closer than 3, 5 or 10 mm | green pixels |
| FastSAM point | the smallest FastSAM object holding a 3 mm blob's centre; blobs in the same object are one plant; blobs with no object are dropped | the object's mask |
| FastSAM + CLIP "foliage", "leaves", "plants" | FastSAM objects that CLIP scores higher for the word than for "soil", "blue plastic", "white paper", "black and white pattern" and "grey metal" | the object's mask |
| SAM 2.1 | SAM 2.1 small with a box (the blob's box, 25% wider per side) and a point (its green pixel nearest the centre) per 3 mm blob; one image embedding per tile (3 x 2 tiles, 300 px overlap, about 3 times reduced) used for all its prompts; masks sharing 30% of the smaller merged | the merged mask |
| SAM 2.1, green inside | the same plants | green pixels (full size) inside the merged mask |

The three CLIP words follow the supervisor's use of "foliage" with a SAM variant (17.14); his own
method (SAM 2.1 small with prompts from colour and shape) is the SAM 2.1 row, with our green blobs
as the prompts.

*Script.* `experiments/round3-segmentation/compare.py` (with `fastsam_plants.py`,
`clip_prompts.py`, `sam21_plants.py`), run on the development rig as
`compare.py 120453_603102.jpg --fastsam-hef ... --clip ... --sam ... --calibration ... --slots ...
--rig-reading ...`; results `docs/figures/19.1/per_tray.csv` and `summary.json`.

*Result: plant counts.*

| Method | Trays 1 to 6 (true 114) | Tray 7 (true 7) | Tray 8 (true 5) | Mean error per tray, trays 1 to 8 | Worst tray | Time |
|---|---|---|---|---|---|---|
| exg join 3 mm | 135 | 16 | 6 | 3.9 | +9 | 0.4 s |
| exg join 5 mm | 106 | 16 | 6 | 3.3 | +9 | 0.4 s |
| exg join 10 mm | 103 | 15 | 6 | 2.8 | +8 | 0.5 s |
| FastSAM point | 101 | 8 | 5 | 2.0 | -6 | 6.8 s |
| FastSAM + CLIP "foliage" | 30 | 1 | 5 | 11.3 | -18 | 18.9 s |
| FastSAM + CLIP "leaves" | 72 | 2 | 5 | 5.9 | -12 | 18.9 s |
| FastSAM + CLIP "plants" | 35 | 8 | 18 | 11.6 | -16 | 18.9 s |
| SAM 2.1 | 103 | 16 | 6 | 2.9 | +9 | 224.6 s (100.5 s in its own run) |
| SAM 2.1, green inside | 103 | 16 | 6 | 2.9 | +9 | 225.0 s |

Mean error per tray is the mean of |found - true| over trays 1 to 8. Times are each method's own
steps; the shared steps took 10.9 s (most of it tag detection on the full still). The CLIP times
include FastSAM, run once for all three words.

| Tray | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| True | 19 | 19 | 19 | 19 | 19 | 19 | 7 | 5 |
| exg join 3 mm | 26 | 21 | 22 | 19 | 26 | 21 | 16 | 6 |
| exg join 5 mm | 21 | 17 | 18 | 13 | 21 | 16 | 16 | 6 |
| exg join 10 mm | 20 | 17 | 18 | 13 | 19 | 16 | 15 | 6 |
| FastSAM point | 20 | 16 | 18 | 13 | 18 | 16 | 8 | 5 |
| CLIP "foliage" | 4 | 4 | 6 | 9 | 6 | 1 | 1 | 5 |
| CLIP "leaves" | 14 | 10 | 14 | 14 | 13 | 7 | 2 | 5 |
| CLIP "plants" | 3 | 4 | 8 | 11 | 6 | 3 | 8 | 18 |
| SAM 2.1 | 20 | 17 | 18 | 13 | 19 | 16 | 16 | 6 |

- **No method gets every tray right.** FastSAM point is closest: it drops green specks on the blue
  plastic of tray 7's empty half (no FastSAM object there) and joins pieces of one plant that fall
  in the same object. Like every method here it starts from the green pieces, so it cannot find a
  plant the green threshold missed: tray 4 reads 13 of 19 in every green-based method except
  exg join 3 mm (19, while it counts trays 1 and 5 seven too many).
- **Joining by distance alone has no right setting.** 3 mm counts trays 1 and 5 seven too many;
  5 mm already loses 6 plants on tray 4.
- **The CLIP words do not find seedlings.** At most 72 of 114, and "plants" mostly picks the tag
  sheets (134 objects on trays 9 to 12).
- **SAM 2.1 counts as exg join 5 to 10 mm does**, since its prompts are the 3 mm blobs and nearly
  every blob's mask overlaps another piece of the same plant.

*Result: areas.* The green area per tray agrees with the rig's own stored reading of the same still
(trays 1 to 8: green inside the SAM 2.1 masks within 1.9%, exg join 5 mm within 6%, the half-size
copy reading slightly low on the smallest plants). Mask areas do not: SAM 2.1's masks are 12 to 24
times the green area on trays 1 to 6 (tray 1: 2228 against 183 mm²), and FastSAM point includes
whole pots on trays 1, 2 and 6 (5848, 9717, 9508 mm²).

*Result: the Benchy rosettes*, the four largest objects on tray 8, matched to the references by
size order (17.14; which rosette is which in the still was not checked):

| | Largest | 2nd | 3rd | Smallest |
|---|---|---|---|---|
| exg (green pixels; SAM 2.1 green inside the same) | 1689 | 1043 | 565 | 258 |
| FastSAM point (mask) | 1887 | 1230 | 732 | 399 |
| SAM 2.1 (mask) | 2620 | 1478 | 885 | 492 |
| iPhone, iPhonoType (17.14) | 1692 | 1064 | 612 | 325 |
| 3D scan (15.5e) | 2010 | 1344 | 753 | 414 |

In mm². exg is within 2% of the iPhone on the two largest rosettes and 8% and 21% below it on the
two smallest. FastSAM's masks are 3% to 9% below the 3D scan. SAM 2.1's masks are 39% to 55% above
the iPhone: at this tile size its mask is 256 cells across about 3000 px (one cell about 2.4 mm), and
it fills the gaps between the leaf tips; the largest rosette's mask also runs into its shadow. The
two references differ from each other by 16% to 21%, so which is right is not known (17.13, 17.14).

*Timing.* Target: under 1 minute per still for the whole pipeline (Aaron, 2026-10-29), with area
work possibly moved to the dark hours (lights off about 00:28 to 08:03 UTC). SAM 2.1 small on the
CPU took 100.5 s in its own run (6 tile embeddings 54.9 s, 175 prompts 33.8 s, tags 10.6 s) and
224.6 s in this run, where the development rig's CPU was throttled for heat (79 °C, throttle flags
`0xe0000`: frequency capped, throttled, soft temperature limit). A single embedding took 6.5 s cool
(4.8 s with the 8-bit encoder) and each prompt 0.13 to 0.19 s. FastSAM on the Hailo-10H took 6.8 s
per still, CLIP 12 s more for 664 objects.

*Figures* (made by `compare.py` and `sam21_plants.py` on 2026-10-29, scaled down; full size on the
development rig in `~/sam297/out/13-compare/` and `12-sam21/`):

- `docs/figures/19.1/exg-join5.jpg`: green pieces joined within 5 mm (magenta boxes), trays
  outlined with found and true counts.
- `docs/figures/19.1/fastsam-point.jpg`: FastSAM point; green outlines are the chosen objects,
  including whole pots.
- `docs/figures/19.1/clip-leaves.jpg`: FastSAM objects kept for "leaves".
- `docs/figures/19.1/sam21.jpg`: SAM 2.1 plants.
- `docs/figures/19.1/benchy-sam21.jpg`: tray 8 at full size with SAM 2.1's masks and areas
  (from the `sam21_plants.py` run of the same still): the masks fill between leaf tips and the
  largest runs into its shadow.

**Limits of the evidence.** One still at one time of day, with settings chosen on it. Truth is the
number of plants planted, not a count from the photo; pots where a plant died or did not come up
would count against every method alike. Every method starts from the green threshold's pieces, so
none is tested on plants the threshold misses, and the SAM methods are not tested with their own
prompts. Young plants only (seedlings of a few mm² to about 600 mm² on tray 7): older plants that
touch or hang over a pot edge (the development rig's photo) and the black tray of loose pots are not
covered. The Benchy rosettes are matched by size, not by position, and are 20 to 30 mm above the
tray top, so the rig's figures read about 3% to 4% large (0.145% per mm) before any method's edge.
CLIP's image side was not tested on its own, and Hailo's 8-bit CLIP may score differently from the
original. The timings are from the development rig, not the production rig, and the SAM 2.1 time
in this run is throttled. What the rig reports is unchanged: the green threshold stays (Aaron,
2026-10-26), so `docs/measurement-trust.md` is not changed by this section.

### 19.2 ExG minus ExR as the colour rule, and the expected count from the tag (2026-10-29)

**Label: development check.** The same still, crop, trays and truth as 19.1, the same script
(`compare.py --light --cv-threads 2`, which leaves out CLIP and SAM 2.1). The green threshold in use
is replaced by **ExG minus ExR > 0** (excess green minus excess red, 1.4 r - g, in chromatic
coordinates; Meyer and Neto 2008; the rule of 18.8, `experiments/round2-tagedge/methods.py`), on the
same half-size copy, pieces of at least 0.5 mm²: joined within 3, 5 and 10 mm, and as the points for
FastSAM. Question: does holding back the red-brown soil keep pale seedlings the green threshold
misses (tray 4, 13 of 19 in 19.1)?

*Expected count from the tag.* Each tray's tag ID sets its type (PLAN.md, Tag ID allocation): IDs 1
to 75 are 4 x 5 trays (19 plants, A1 holds the tag), 76 to 150 4 x 4 (16; correction 2026-11-02,
#327: these are 2 x 2 trays, 4 plants), 151 to 225 1 x 1 (1), 226 to 250 black trays and 251 to 299
other trays (no fixed number). All 12 trays here are 4 x 5 (IDs 1 to 12), so each is expected to
hold at most 19. A tray read above its expected count is certainly wrong; one read below may be
wrong or only partly planted (tray 7), which the tag cannot tell. `compare.py` lists the trays read
above it.

*Result.* Results `docs/figures/19.2/per_tray.csv` and `summary.json`; the green threshold rows are
those of 19.1, run again (identical).

| Method | Trays 1 to 6 (true 114) | Tray 4 (true 19) | Tray 7 (true 7) | Tray 8 (true 5) | Mean error per tray, 1 to 8 | Trays above 19 | Time |
|---|---|---|---|---|---|---|---|
| exg join 5 mm (19.1) | 106 | 13 | 16 | 6 | 3.3 | 1, 5 | 0.4 s |
| exg join 10 mm (19.1) | 103 | 13 | 15 | 6 | 2.8 | 1 | 0.6 s |
| FastSAM point, exg (19.1) | 101 | 13 | 8 | 5 | 2.0 | 1 | 6.9 s |
| ExG - ExR join 3 mm | 263 | 28 | 28 | 35 | 25.0 | 1 to 8, 12 | 0.6 s |
| ExG - ExR join 5 mm | 171 | 17 | 18 | 18 | 10.6 | 1, 2, 3, 5, 6, 12 | 0.6 s |
| ExG - ExR join 10 mm | 153 | 17 | 12 | 7 | 6.3 | 1, 2, 3, 5, 6, 12 | 0.7 s |
| FastSAM point, ExG - ExR | 97 | 10 | 14 | 18 | 4.6 | 12 | 6.9 s |

- **ExG minus ExR is worse here on every count.** With its threshold at 0 it takes in soil and, on
  the Benchy, much of the yellow base: tray 4's area is 140681 mm² (rig 53 mm²) and the Benchy's
  largest object 36801 mm² at 3 mm.
- Its 17 on tray 4 is not a gain: with the soil taken in, the objects there are mostly not plants.
- The expected count flags the green threshold's over-counts (trays 1 and 5 at 5 mm), but not its
  misses, which is where its errors now are.

*Figure.* `docs/figures/19.2/exgr-join10.jpg`: ExG minus ExR joined within 10 mm (magenta boxes),
trays with found and true counts; made by `compare.py`, scaled down.

*Incident: the development rig's app was killed by these runs.* The full runs of 19.1 (about
2.3 GB with CLIP and SAM 2.1) left too little memory on the 8 GB development rig, whose app holds
about 4 GB, and the kernel's out-of-memory killer stopped the app three times (13:01:00, 13:03:08,
13:17:30 UTC); systemd restarted it each time. Its running experiment ("development rig") lost no
still; 8 stills were 4 to 89 s late; the lens read 6.10 (the locked position) throughout, not
flagged. The app's restart record did not log the three kills. 19.1's statement that the app was
not used is true of the camera but not of its memory. The runs of 19.2 used `ulimit -v` (3 GB) and 2
OpenCV threads: peak 1.7 GB, 24 s, no kill. The app's memory is #326.

**Limits of the evidence.** As 19.1. ExG minus ExR is tried only with its literature threshold of 0;
a higher threshold might keep less soil, but would then be a second tuned threshold, not the
literature rule.

### 19.3 Older plants on 2x2 trays, the development rig (2026-10-29)

**Label: development check.** One still of the development rig's own experiment ("development
rig"), `experiments/2026-10-28_8cb40de9/stills/2026-10-29/133905_854292.jpg`, 2026-10-29 13:39:05
UTC, exposure 3585 µs, gain 1.0, calibration `20261021T140121832677`. Nine 2x2 trays (#327: the
trays called "4x4" so far), five in the north row and four in the south row, with no tray tags.
Older potato plants on North 1 to 3 and South 1, young ones on the others. Truth (Aaron,
2026-10-29): 4 plants per tray, except North 2 (2), North 3 (3) and South 1 (3), counted by
position along each row: 32 plants.

*Method.* `experiments/round3-segmentation/slot_counts.py`: the crop, green pieces and FastSAM point
of 19.1 and 19.2 (2 OpenCV threads, `ulimit -v` 3 GB, peak 1.8 GB, no app restart), each plant put
in the nearest slot of the calibration's 12-slot layout.

*Result.*

- **The slots do not fit these trays.** The layout was made for twelve 4x5 trays; the nine larger
  2x2 trays sit across it: slot South 2 is bare floor and North 1 to 3 each cover parts of two
  trays. Counts per slot (`docs/figures/19.3/per_slot.csv`) therefore say nothing, and the truth
  used for them (12 slots, 44 plants) was wrong. Not used further.
- **Young plants: every plant found**, one green piece per pot (Aaron, from the figure).
- **Older plants: found, but in pieces.** Each large plant is split into several pieces, even when
  pieces within 10 mm are joined, and the plants hang over their pot edges into neighbouring cells.
- **Extra objects:** small green specks at the frame's top and right edges, outside any tray.
- Total objects: 65 (join 10 mm) to 94 (join 3 mm), FastSAM point 73, against 32 plants; the
  difference is the split older plants and the specks.

*Figure.* `docs/figures/19.3/dev-2x2-exg-join10.jpg`: green pieces joined within 10 mm (magenta
boxes) and the 12 slots (cyan) with their counts; made by `slot_counts.py`, scaled down. The slot
labels show the mismatch, not results.

**Limits of the evidence.** One still; truth by position, not by tag; plant identity across the
split pieces not checked one by one. Placing trays from the photo rather than from slots is #328.

## 20. Finding trays from the photo (issue #328, method written 2026-10-29, before the results)

**Label: development check.** Several ways of outlining each tray from the photo itself, rather than
from a slot, compared on stored stills. This is the first round of the "test before use" of #328
(decision 9): it chooses which methods go on to the full test, and does not itself clear a method
for use.

*Stills (read only, copied to the controller; nothing written on the rigs' data).*

| Set | Rig, experiment | Stills | Trays | Known answer |
|---|---|---|---|---|
| prod | production, `2026-10-22_df206967` (Potato Plants v001), 2026-10-29 08:30 to 14:30 UTC, one per 30 min | 13 | 12 tagged 4x5, touching within two rows of six; sheets, cards and green squares on parts of 5 trays | the rig's tag placement (`tray_placement.place_trays`, good to about 10 mm, 15.5l) |
| dev | development, `2026-10-28_8cb40de9`, same times | 13 | 9 untagged 2x2, five north and four south; two layouts (trays moved about 12:15 UTC, two north trays then touching) | top-rim corners marked by eye on full-size crops, repeatable to about 5 px (1 mm); North 1 lies partly outside the frame and is not scored |
| hard | production, `2026-10-19_ad4876e5` ("simple segmentation test"), the 18 shuffle stills of 15.5 | 18 | 12 tagged 4x5 full of pots, with gaps and touching within rows | the tag placement; it matches the shuffle plan in every still. Tags not detected (tag 5 in 3 stills, tag 1 in 1) leave that tray unscored |

FastSAM-s ran on the development rig's Hailo-10H (Hailo Model Zoo v5.1.0 HEF) over every still at
three tile sizes (the whole still, 4096 px and 2560 px tiles, objects with score 0.05 or more), one
still per process with memory capped at 1.5 GB (two runs of several stills per process were killed
after 4 stills each). The finders run on the controller.

*Scoring, set before the results.* A tray is found when an outline's centre lies within 30 mm of the
known centre (the distance of decision 2) and the two outlines overlap by at least 80% (intersection
over union, a guard against an outline of two trays or half a tray), and, where both carry a tray
ID, the IDs agree. Also counted: outlines that match no tray. Good (Aaron, 2026-10-29): 12 of 12 on
every prod and hard still, at least 7 of the 8 scored trays on every dev still.

*Methods.* A: FastSAM objects on the blue plastic; B: a blue colour threshold; C: the tag placement
alone (baseline; finds no untagged tray); D: blue regions first, then rims, seams and corner bumps;
E: tray-sized rectangles fitted to the whole picture at once. With a tag, the tag decides which tray
it is. Each method may use only the still, its tags, its scale and the known tray size (305 x 366
mm), never the known answer or the number of trays. Code: `experiments/round3-tray-outlines/`.

**Limits of the evidence (set before the results).** Three experiments on two rigs; 4x5 and 2x2
trays only (not the 1x1 or black trays); stills within a set are mostly repeats of one or two
layouts, so they test steadiness more than variety; the prod and hard known answer is the tag
placement, so a method that agrees with the tag is not shown to beat it. Methods were developed on
the same stills they are scored on; the full test of decision 9 needs stills not used here.

*Result (2026-10-29; scores copied 2026-11-02 from `~/scratch/sam297/328-99-comparison-1/notes.txt`,
kept as `experiments/round3-tray-outlines/first-round-scores.txt`).* Each method's best run, made
by `compare.py`. "Worst / mean" is the trays found on the worst still and on average; "extra" is
outlines matching no tray, per still; "median mm" is the median distance from the known centre.
The time leaves out FastSAM's own 15 to 20 s per still on the Hailo.

| Run | prod worst / mean (of 12) | dev worst / mean (of 8) | hard worst / mean (of 11) | Extra per still (prod / dev / hard) | Median mm (prod / dev / hard) | s per still |
|---|---|---|---|---|---|---|
| C tag (v2, baseline) | 12 / 12 | 0 / 0 | 11 / 11.78 | 0 / 0 / 0 | 0 / - / 0 | 0 |
| B blue, with tags (v7) | 12 / 12 | 8 / 8 | 11 / 11.78 | 0 / 0 / 0.22 | 2.5 / 2.1 / 4 | 0.5 |
| B blue, photo only (v7p) | 12 / 12 | 8 / 8 | 11 / 11.78 | 0 / 0 / 0.22 | 3.3 / 1.8 / 8.3 | 0.3 |
| D rims, with tags (v3) | 12 / 12 | 8 / 8 | 11 / 11.78 | 0 / 0 / 0.22 | 3.7 / 3.8 / 8.9 | 0.5 |
| D rims, tags hidden (v3) | 12 / 12 | 8 / 8 | 11 / 11.78 | 0 / 0 / 0.22 | 3.4 / 3.8 / 9.6 | 0.6 |
| A FastSAM, with tags (v5b) | 12 / 12 | 8 / 8 | 9 / 11.5 | 0 / 0.08 / 4.44 | 3.9 / 2.8 / 5.4 | 1.5 |
| A FastSAM, photo only (p5b) | 12 / 12 | 8 / 8 | 2 / 6.06 | 0 / 0.08 / 0.22 | 3.9 / 2.8 / 22.9 | 1.5 |
| E fitting (v4) | 12 / 12 | 8 / 8 | 11 / 11.78 | 0 / 0 / 0.17 | 3.9 / 2.3 / 8.7 | 13.1 |

The hard set's "of 11" counts the trays scored on its worst still (one tag not read); its mean
is over all scored trays, so it can be above 11. B and D, in both versions, met the target on all
three sets and went on to the held-out test (20.1). A FastSAM missed trays on the hard set (worst
still 9 and 2), and with tags added 4.44 outlines per still matching no tray; E fitting met the
target but took 13 s per still. Both were left out of 20.1. The tag baseline finds no untagged
2x2 tray.

*Figure.* `docs/figures/20/sheet-hard-121231_081714.jpg`: one hard-set still (12 trays full of
pots, touching in rows of six) with every run's outlines side by side; made by `compare.py`,
copied 2026-11-02 from `~/scratch/sam297/328-99-comparison-1/`.

![Hard-set still, every finder's outlines side by side](figures/20/sheet-hard-121231_081714.jpg)

### 20.1 Held-out stills, truth by inspection (method written 2026-10-29, before the truth)

**Label: development check.** The finders frozen at commit `49c868e` (B blue v7 with tags and photo
only, D rims v3 with tags and with tags hidden; A FastSAM and E fitting left out after the first
round) on 24 stills used for no tuning: production experiments `631bb6b5`, `44a9e96e`, `17cb7bfb`,
`57f74959`, `c2c49f62`, `e7a53c3e` and `df206967` (12 to 28 October: pots, empty trays, calibration
sheets on every tray, edge tags, cards and squares) and development `907f12cd` and `8cb40de9`
(23 and 28 October, today after 16:00), each with the calibration its photo was taken under. One
still per rig is in the dark (lights off): no tray should be found. Chosen from 53 stills spread
evenly over every experiment and day, for variety, by looking at a contact sheet.

*Truth.* Aaron, by inspecting each still's sheet (`~/scratch/sam297/328-held-1/`, outlines
numbered): the trays really there, and per finder which outlines are wrong and which trays are
missed. Scored as in section 20: a tray found, missed, an outline wrong, an outline matching no
tray.

*Result (Aaron's inspection, 2026-10-29; `experiments/round3-tray-outlines/heldout-truth.json`).*
The sheets were first drawn with the photo-only outlines in light blue, which Aaron could not see
on the blue trays; they were redrawn in red (`~/scratch/sam297/328-held-2/`, the same outlines)
and the red outlines rechecked on every still answered before. On still 22 Aaron answered
"everything right"; the agent then saw that the rims method with tags hidden had 11 outlines and
missed South 1 under a paper sheet, and it is scored wrong.

| Finder | Stills right, of 22 lit | Wrong on |
|---|---|---|
| B blue, photo only | **22** | none |
| D rims, tags hidden | 14 | 1, 4, 5, 22 (one tray missed, the tray at a frame edge or under a sheet); 14, 15 (south row missed under sheets); 16 (North 6 missed); 7 (a row of 6 extra outlines) |
| B blue, with tags | 13 | 6, 8, 9, 10, 11, 14, 15, 16, 17 (extra and overlapping outlines) |
| D rims, with tags | 12 | 1 (South 1 missed); 6, 8, 9, 10, 11, 14, 15, 16, 17 (outlines shifted or extra) |

Both dark stills: no tray found by any finder, as it should be.

- **The photo-only blue finder was right on every still**, both rigs, every kind of scene: trays
  full of pots, empty trays, calibration sheets on every tray, soil, cards, 2x2 trays.
- **Every failure of the tag versions comes from tags not placed as the 4x5 cell-A1 tag**: the
  20 mm edge tags of 15 to 19 October (IDs 13 to 24, and 0 to 17 in pairs) and the tags of the 12
  to 15 October layout. The tag placement then disagrees with the photo, and the finder returns
  the tag's tray at the wrong place, or twice (once from the tag, once from the photo). The
  rims finder with tags shifted outlines with no warning (still 14).
- The rims finder alone (tags hidden) misses trays whose rims are covered or at the frame edge.

*Figures.* `docs/figures/20.1/held-14-prod_631bb6b5_20261012_133117_986053.jpg`: calibration
sheets on every tray, 12 October; red (photo only) right, green overlapping, yellow shifted right,
purple missing the south row. `docs/figures/20.1/held-09-prod_44a9e96e_20261015_120350_220119.jpg`:
18 tags including edge tags, 15 October; red and purple right, green and yellow with outlines
everywhere. Both from `heldout.py`, scaled down.

![Held-out still 14, calibration sheets on every tray](figures/20.1/held-14-prod_631bb6b5_20261012_133117_986053.jpg)

![Held-out still 9, edge tags](figures/20.1/held-09-prod_44a9e96e_20261015_120350_220119.jpg)

**Limits of the evidence.** 24 stills, chosen for variety by eye, not at random; truth by one
person's inspection of quarter-size pictures, so an outline a few mm off its rim is not judged;
2x2 and 4x5 trays only (no 1x1 or black trays); the finders return which tray from tags only in
the tag versions, so the photo-only finder's outlines carry no tray ID: joining them to tags is the
next step, and must not repeat the tag versions' failures.

## 21. Trays found from the photo in the app, named by the tag inside them (issue #331)

The blue finder of section 20 (photo only), built into the app: `tray_placement.find_outlines`
finds each tray's outline from its lit blue rim on a quarter-size copy of the photo, at the
calibration's scale at each tray; `tray_placement.name_trays` names each outline by the tray tag whose centre lies inside it
(Aaron, 2026-10-29, replacing decision 2 of #328). Slots are not used. A tray tag inside no outline
is reported as seen, with no outline and no area: placing a tray from its tag (section 15.5) is
dropped, because it assumes the tag lies in cell A1 and put trays about 176 mm off for tags lying
elsewhere (21.1). The tray outline size, 305 x 366 mm, is the measured outside size of the blue
4x5 and 2x2 trays (`reference/trays.md`, #327).

### 21.1 The built finder on 92 copied stills (2026-10-29)

**Label: development check.** Branch `331-tray-blue-finder`, commit `a3e6006` with the naming rule
above, on copies of 72 production stills (the 24 held-out stills of 20.1 and about one capture per
6 hours of every experiment, 12 to 29 October) and 20 development stills (23, 28 and 29 October).
Nothing was written on either rig. Tags from each rig's `rig.db` where stored, else detected on
the still. Comparison: for each tray named by a tag, the distance from its outline centre to the
centre the rig stored for the same tray ID by tag placement (section 15.5; stored for 34 stills,
production from 22 October and development 23 October). Aaron treats production's stored
placements as mostly correct for trays with their tag in cell A1. Pass: within 30 mm (as in 20).

*Result.*

| Group | Stills | Lit | Outlines | Named by a tag | Within 30 mm of stored | Largest distance |
|---|---|---|---|---|---|---|
| Held-out stills of 20.1 | 24 | 22 | 258 | 185 | 72 of 72 | 21.6 mm |
| Edge-tag stills, 12 to 19 Oct (other) | 8 | 8 | 97 | 46 | none stored | |
| Other production | 45 | 33 | 395 | 394 | 311 of 311 | 6.8 mm |
| Other development | 15 | 11 | 105 | 24 | 24 of 24 | 21.6 mm |

- On all 24 held-out stills the outline count equals 20.1's photo-only count, which Aaron judged
  right on all 22 lit stills.
- All 19 lights-off stills: no outline and no tag (right).
- Time: 0.1 to 0.3 s per quarter still on the controller (Raspberry Pi 5, 4 GB), plus 0.1 to
  0.2 s to decode the 64MP still at quarter size.
- **One finder error by eye:** on a still of 16 October (`docs/figures/21/false-outline-aisle.jpg`)
  a false, tilted outline lies across the aisle between the rows, over parts of four trays. It
  holds four tags, so it carries the warning "two tags in one tray outline" and trays 5 and 7 are
  named twice in that still.
- **Edge tags** (20 mm tags on the table beside the trays, 12 to 19 October): every tray is
  outlined from the photo, the tags lie outside every outline and are reported as seen
  (`docs/figures/21/edge-tags-seen.jpg`). A side trial on 5 of these stills
  (`~/scratch/sam297/331-edge-tags-1/`, not kept) showed that placing a tray from such a tag put
  its outline about 176 mm from the real tray; letting a tag within 20 mm of an outline name it
  helped on 4 of 5 stills but left 3 to 8 wrong outlines per still. Both were dropped.
- **"Partly outside the photo"** is set for every tray cut from a blue area that touches the frame
  edge, also for trays wholly inside the photo. A known weakness, not yet fixed.
- One tray outlined but not named: its tag at the frame edge was not found by the tag search.

*Figures.* `docs/figures/21/prod-agrees.jpg`: production, 25 October, 12 outlines from the photo
(green) on the rig's stored tag placements (thin yellow, mostly hidden beneath).
`false-outline-aisle.jpg` and `edge-tags-seen.jpg` as above. Orange crosses: tags seen with no
outline around them. All scaled down from the run's pictures.

**Limits of the evidence.** Copies of stills only, with trays square to the table; no skewed tray,
no 1x1 tray and no black tray. Stored placements exist for 34 of 92 stills. Spare trays of another
height read a different size (about 0.145% per mm, see *Facts*), not tested here.

### 21.2 The live rig, trays covered, added, moved and removed (method written 2026-10-30, before the session)

**Label: development check.** Development rig `npec-rig-01`, experiment 2 (one photo a minute),
branch `331-tray-blue-finder` at `4c4fb87`. Nine blue 2x2 trays with taped tray tags. Aaron changes
the trays; after each step the agent takes 2 photos through the rig's capture call and records
their capture IDs; Aaron looks at the overlay and the tray view of each, against the expected
result below. Tags 82, 83 and 84 had never been read in experiment 2. Checklist used in the
chamber: `~/scratch/sam297/331-chamber-test/331-chamber-test.pdf` (not kept; the steps are below).

| Step | Change | Expected | What it checks |
|---|---|---|---|
| 1 | None (baseline) | 9 outlines, each named | Starting point |
| 2 | Cover tray A's tag | Tray A outlined as "No tag"; "Not seen in this photo: tray A"; card warning; others unchanged | A covered or lost tag is reported, the tray still measured |
| 3 | Uncover it | Tray A named again; warning gone on both photos; area close to step 1 | The warning clears by itself |
| 4 | Loose tag 83 laid in tray B, which has its own tag | Both numbers and "two tags in one tray outline"; neither area counted | Two tags in one outline give a warning, not a guess |
| 5 | Tag 83 taken out | One number again; "Not seen: tray 83" appears (tag 83 was read as a tray in step 4) | Recovery |
| 6 | Tag 83 on the table, touching no tray | A cross, "Tag 83, no tray found"; no outline; neighbours unchanged | A loose tag creates no tray and names no neighbour |
| 7 | Tag 83 taken away | Cross gone | |
| 8a | One tray turned 90 degrees | Outline on the rim; same number; area steady | Any turn |
| 8b | One tray turned about 15 degrees | As 8a | A skewed tray, never tested before |
| 8c | One tray slid about 10 cm into open table | As 8a | Any place on the table |
| 8d | Two trays pushed together until touching | Two outlines, each with its own number, no two-tags warning | Touching trays split |
| 9 | Spare blue tray with tag 82 on open table | Tray 82 named on its first photo | A new tray picked up without setup |
| 10 | Tray 82 removed for good (time noted) | "Not seen in this photo: tray 82" and the card warning on every photo after | A removed tray is reported |

Pass: every step as expected on both of its photos. The spare tray is another height than the
chamber's trays, so tray 82's area is not a measurement and is not judged.

Two checks need no chamber time and are read from development's `rig.db`, read only:

- **Lights off:** the dark photos the rig takes every night, from 29 October 18:18 UTC (when the
  finder went on development) and the night after step 10: each read as "no trays found", no tray
  reported as not seen because of them, and the first lit photo after normal.
- **48 hours:** a tray is reported as not seen only within 48 hours of the last read photo that had
  it (`database.NOT_SEEN_FOR`, a decision, not a measurement: Aaron, 2026-10-30). Photos up to 48
  hours after tray 82 (and tray 83) was last seen report it; photos after do not. Checked on
  1 November. Experiment 2 must still be running.

Not covered: a tray covered for days, a table full of skewed trays, the 1x1 and black trays.

*Result (2026-10-30, 11:19 to 11:28 chamber time, 10:19 to 10:28 UTC).* Aaron ran the steps and
noted the trays used: tray A = 81, tray B = 77, 8a tray 76, 8b tray 86, 8c tray 85, 8d trays 85
and 87, tray 82 removed at 11:28. The photos are experiment 2's (one a minute) and others taken
during the session, captures 2730 to 2757 on development; readings and the tray view's data were
read from development's `rig.db` and API, read only, and each step matched to its photos by
their content. Aaron looked at the overlays of steps 4, 8b and 8d and found nothing wrong.

| Step | Photos | Result |
|---|---|---|
| 1 | 3 | 9 trays, each named |
| 2 | 2 | Outline at tray 81's place, "no tag", area 4323 mm2 (4192 to 4366 before); "not seen: tray 81" |
| 3 | 2 | Tray 81 named again, not-seen line gone |
| 4 | 1 | Trays 77 and 83 on one outline, "two tags in one tray outline", both not counted |
| 5 | 1 | Tray 77 alone, warning gone; "not seen: tray 83" |
| 6 | 2 | Tag 83 seen with no tray, no outline, neighbours unchanged |
| 7 | 1 | Gone |
| 8a | 3 | Tray 76 named, area 632 to 694 mm2 (590 to 689 before) |
| 8b | 1 | Tray 86 turned about 25 degrees (by the outline's tilt; 15 planned), outline on the rim, named |
| 8c | 4 | Tray 85 slid about 130 mm, named |
| 8d | 1 | Trays 85 and 87 touching: two outlines, own numbers, no warning |
| 9 | 3 | Tray 82 named on its first photo (area 28 to 44 mm2: empty tray, another height, not judged) |
| 10 | from 10:28:30 UTC | "Not seen: tray 82" on every photo after |

- **Every step as expected.** Steps 4, 7, 8b and 8d had one photo each where the method asked for
  two: by the method's own rule they passed on one photo.
- **A person over a tray gives a wrong area with no warning.** Not a planned step: on the photo of
  10:26:06 UTC (capture 2750) Aaron leaned into the frame over the lower part of tray 86. Its
  outline shifted towards the visible part and its area read 12718 mm2 against 15088 to 15483 mm2
  on the photos around it, about 17% low, with nothing on the page saying so. Not new with #331:
  tag placement would have measured the hidden tray the same way. Issue #333 (High).
- **A tag seen on the table counts as the tray seen.** Tray 83's 48 hours run from its last photo
  as a loose tag (step 6, 10:21:11 UTC), not from step 5. As designed: the warning is about the
  tag number, wherever it was seen.
- Still to come: the lights-off check (dark photos of the nights of 29 and 30 October) and the
  48-hour check on 1 November (tray 82 last seen 10:28:05 UTC, tray 83 10:21:11 UTC).

*Figures* (`docs/figures/21/`, overlays as the Gallery draws them, scaled down):
`live-step4-two-tags.jpg` (step 4), `live-step8b-skewed.jpg` (step 8b),
`live-step8d-touching.jpg` (step 8d), `live-person-over-tray-86.jpg` (the person over tray 86).

**Limits of the evidence.** One session of 9 minutes on one rig, nine 2x2 trays; each change made
once, on one tray; one skewed tray at one angle; the steps matched to photos by their content, as
no step times were noted. Covered tags only, not dirty or damaged ones.

*Result of the lights-off and 48-hour checks (read 2026-11-02).* A copy of development's
`rig.db` (online backup, 2026-11-02 08:39 UTC; integrity check ok) was read on the controller
with #331's own code (`database.tray_readings` at commit `44c5d93`). Development had moved on to
the #332 branch (`86c9a10`, which includes #331) and schema version 15, which only adds
`experiment.dwell_limit_h`; the copy was marked version 14 so #331's code would open it.
Experiment 2 ran throughout: 4215 photos from 2026-10-30 10:28 UTC to 2026-11-02 08:39 UTC, none
more than 2.5 minutes apart, all but the newest read.

- **48 hours: as expected.** Tray 83 (last seen 2026-10-30 10:21:11 UTC) was reported as not seen
  on every photo up to 2026-11-01 10:21:05 and on none from 10:22:05. Tray 82 (last seen
  10:28:05) up to 2026-11-01 10:28:05 and on none from 10:29:05. Trays 12, 13, 26 and 27 (last
  seen 2026-10-29 12:20 UTC) were still reported on 31 October at 08:01 and no longer on
  1 November.
- **Lights off: as expected.** Four nights (about 451 dark photos each, 00:30 to 08:00 UTC): every
  dark photo read as "no trays found", with no tray reported as not seen. Dark photos did not add
  to the count of photos a tray was missing from: tray 82's count grew by the lit photos only
  (843 lit photos by 31 October 08:01, against about 1290 minutes since it was removed). The first
  lit photo of each morning showed all 9 trays named.
- **Three days of lit photos, 2860:** 2828 (98.9%) had all 9 trays outlined and named. The other
  32 each carried a warning:
  - 31 photos: one tray's tag not read (trays 85, 79, 86 and 77; 23 of them tray 85), so that
    tray was outlined as "No tag" and reported as not seen in that photo.
  - At each lights change, one photo (6 in all, 00:29 and 08:01 UTC) where all 9 tags were read
    but no tray rim was found: all 9 trays reported as "tag seen", with no area.
  - 1 photo, 2026-10-31 00:28:05 UTC, under the dimming light a minute before lights off: a false,
    tilted "No tag" outline across the aisle and tray 79's outline shifted off the tray
    (`docs/figures/21/dimming-false-outline.jpg`; Aaron found nothing else wrong).
  All the dimming and lights-change photos are already left out of the experiment's numbers
  (`exclusions.py`: "light changing" or "lights off"), so none of these gave a wrong number
  without a warning.

*Figure.* `docs/figures/21/dimming-false-outline.jpg`: the overlay as development's Gallery drew
it on 2026-11-02, with #332's code (the area names after each tray number, such as "NW", are
#332's), scaled down.

**Limits of the evidence.** One rig, nine 2x2 trays that did not move after the live test; one
removed tray. A tray that comes back after more than 48 hours was checked by the unit tests only.

## 22. Tray movements on the potato run: the shuffle plan against the rig (issue #332, 2026-10-30)

**Label: development check.** Whether the tray positions the production rig stored through the
potato run (section 16) follow the planned shuffles, tray by tray, so that the time each tray
spends in each table location (#332) can be built on them. The known answer is a plan and a
person's record of carrying it out, not an independent measurement of the trays, so this is not a
reference comparison.

**Question.** For each of the 7 layouts of the run so far (map 0 at the start, then shuffles 1 to
6) and each of the 12 trays: did the rig read the tray in its planned slot, with cell A1 at its
planned corner, and in the planned table location? How long after the recorded finish of a
shuffle did the rig first read each tray in its new place? And did the rig read any change of
place outside the shuffles?

**Known answer.** The shuffle maps `experiments/round2-run/sessions/shuffle-maps-2026-10-22.json`
(seed 20261022, committed in `d8c192e` before any tray was moved; section 16.2) and the
collaborator's own record of each shuffle, `sessions/shuffle-record-2026-10-22.csv`, copied as
written in chamber time (Europe/Amsterdam; UTC+2 until 25 October, UTC+1 after), with
`sessions/shuffle-record-README.md`. Shuffle k puts map k on the table.

| Shuffle | Date | Start | Finish (chamber time) | Finish (UTC) |
|---|---|---|---|---|
| 0 | Thu 22 Oct | not written | 12:41 | 10:41 |
| 1 | Fri 23 Oct | not written | 10:56 | 08:56 |
| 2 | Mon 26 Oct | 11:28 | 11:35 | 10:35 |
| 3 | Tue 27 Oct | 10:49 | 11:02 | 10:02 |
| 4 | Wed 28 Oct | 11:10 | 11:23 | 10:23 |
| 5 | Thu 29 Oct | 09:00 | 09:11 | 08:11 |
| 6 | Fri 30 Oct | 09:05 | 09:17 | 08:17 |

**Data.** A copy of production's `rig.db` (`ac-testing`, schema version 13) taken on 2026-10-30
at about 14:28 UTC, opened read-only; nothing was written on the rig. Experiment 18, "Potato Plants
v001": 11,871 photos from Thu 22 Oct 10:41 to Fri 30 Oct 15:28 chamber time, 8,204 of them read
with trays (of the rest, 3,665 are lights-off photos with no tags found, 1 failed to read and
1 was never read). Each tray's slot, A1 corner and
centre in every photo, as stored by the production rig's code of the run, which places each tray
from its tag in cell A1 and the slot grid (section 15.5). Calibration `20261022T072523939958` and
its slot layout throughout.

**Method.** Script `experiments/round2-run/movements.py` (results from commit `710ef87`; a later
change only leaves out readings with no tag, of which this run has none; how to run it is in its
docstring):

- **Table locations.** A 3 x 2 grid (Aaron, #332, 2026-10-30): NW, NM, NE over SW, SM, SE. The grid is
  laid out in the calibration's table frame, a homography from the centres of the four table
  (corner) tags to a unit square, so its lines are straight lines on the table. North and south
  are split halfway between the northern and southern rows of table tags; the columns are thirds
  of the full photo width, measured along that middle line. A tray's centre decides its location; a
  planned slot's location is that of the slot's centre in the slot layout. Each location holds exactly 2
  slots: NW North 1 and 2, NM North 3 and 4, NE North 5 and 6, and the same for South.
- **Planned.** Map k holds from shuffle k's recorded finish until shuffle k+1's finish. **Map 0
  holds from the experiment's start, 10:41, not from its recorded finish of 12:41**: the trays
  were laid out and the experiment started at 10:41, map 0 was written from the layout already on
  the table and its time recorded at 12:41, and no tray moved in between (Aaron, 2026-10-30, and
  the rig's photos; `shuffle-record-README.md`).
- **Measured.** Per tray, the photos in which its tag was read, in time order, are cut into runs
  of one value (a slot and A1 corner, or a table location). A run shorter than 1 hour, first to last photo,
  lying between two others is ignored (Aaron, #332, 2026-10-30: a tray counts as moved after
  1 hour elsewhere), so a missed tag or a short stay elsewhere does not end a stay. The first and
  last runs are always kept. What is left are the tray's stays.
- **Compared**, per shuffle and tray: the slot stay that overlaps most of the time from that
  shuffle's finish to the next shuffle's start (or the end of the data), against the map. "Change"
  is the stay's first photo minus the recorded finish, in minutes.
- **Outside shuffles.** Every run, of any length, of a new slot, A1 corner or table location that starts
  outside a shuffle window. A window runs from the recorded start to the finish, widened by
  15 minutes on each side. **Shuffle 0 has no window**: it moved no tray (map 0 was written from
  the layout already on the table). **Shuffle 1 has no start written**; its window starts 60
  minutes before the finish. The 60 and the 15 minutes are choices, not measurements.

**Result.**

| Check, 7 shuffles x 12 trays = 84 | Matched |
|---|---|
| Slot | 84 of 84 |
| A1 corner | 84 of 84 |
| Table location | 84 of 84 |
| Photo readings agreeing with the map in force | 95,476 of 95,482 |

- **Timing.** From the recorded finish to the rig's first photo of a tray in its new slot: -5.1
  to +0.9 minutes over the 72 tray moves of shuffles 1 to 6 (per shuffle: -4.1 to +0.9, -5.1 to
  -0.1, -4.1 to +0.9, -3.1 to -0.1, -5.1 to +0.9, -3.1 to -0.1). Negative means the tray was in
  place before the finish was written down; +0.9 minutes is within one photo interval (one photo a
  minute). So the rig dates each move to within the time it takes the collaborator to finish a
  shuffle and write it down.
- **Table locations.** 63 of the 72 moves changed location; the other 9 changed slot within the same location, as
  the maps planned.
- **Stays.** Under the 1-hour rule every tray has 7 slot stays, one for each map. No move was
  found that the plan does not hold. Plan and rig give a different table location for a tray only in the
  minutes around each shuffle: 5 to 14 minutes per tray over the 8 days (0.08 to 0.23 hours).
- **Outside shuffles: 2 events, neither a move.** They are the 6 disagreeing photo readings above.

| Tray | Chamber time (UTC) | Photos | What the rig read | What it was |
|---|---|---|---|---|
| 1 | Wed 28 Oct 09:47 to 09:50 (08:47:53 to 08:50:01) | 5 | A second tray 1 in South 1, table location SW, beside tray 1 in its own slot South 2 | The printed duplicate of tag 1 laid on tray 10 for the check of section 17.12. Tray 1 itself stayed in South 2 in all 5 photos |
| 2 | Thu 29 Oct 13:23 (12:23:53) | 1 | A second tag 2 in South 6, over tray 10, marked "two trays in one slot"; tray 2 read in its own slot South 5 in the same photo | Not known: a misread or a loose tag. The photo is marked a visit (17.9) |

The 1-hour rule ignores both, as it should: neither tray left its slot.

![Plan against rig after each shuffle](figures/22/comparison.png)

*Plan against rig, one cell per shuffle and tray: ok or WRONG, the planned slot and A1 corner, and
the minutes from the recorded finish to the rig's first photo of the tray in its new slot. Made
by `movements.py` (command in its docstring) from the database copy; copied from
`~/scratch/332/analysis/comparison.png` on 2026-10-30.*

![The 3 x 2 table locations on the photo](figures/22/areas_on_photo.png)

*The 3 x 2 table locations on the photo, in pixels, drawn from the calibration's table frame, with the four
table tags and each slot's centre labelled with its location. Same script and run.*

![Table location per tray over time, trays 1 to 6](figures/22/timelines_trays_1-6.png)

![Table location per tray over time, trays 7 to 12](figures/22/timelines_trays_7-12.png)

*Table location per tray over time, chamber time: the plan (the map in force after each
recorded finish, dotted lines S1 to S6) above what the rig read (stays, 1-hour rule). A black bar
under a tray marks the minutes where plan and rig disagree, all at the shuffles. Same script and
run.*

![Changes read outside shuffle windows](figures/22/outside_shuffles.png)

*The two changes the rig read outside the shuffle windows, as the script lists them ("stay" and
"read as" are slot and A1 corner). Same script and run.*

**What it covers.** Tray identity and position as stored by the production rig over 8 days, 22 to
30 October 2026, through the chamber's light cycle and 6 shuffles by the collaborator: 12 blue
4 x 5 trays (7 with potato plants, 5 with black pots) in a 2 x 6 slot layout, 40 mm tags in
cell A1, trays placed from the tag and the slot grid. On this run, the stored positions are good
enough to count how long each tray spends in each table location.

**Limits of the evidence.**

- **Map 0 is not independent.** It was written from the layout already on the table, and 16.2
  checked it against the rig's own readings. Its 12 checks show the rig held the start layout
  until shuffle 1, not that the start layout was read right. The independent checks are the
  72 of shuffles 1 to 6.
- **Plant area is not checked here.** Only identity and position.
- **One layout.** 12 trays in 2 rows of 6 slots, square to the table. Not covered: other layouts,
  fewer trays, trays laid anywhere on the table or skewed, other tray types, and the photo-only
  finder of section 21 (#331), which production did not run.
- **Table locations from slots.** Every tray stood on a slot centre, well inside its location. A
  tray lying near a line between two locations, as trays will when slots are dropped, is not tested.
  The script cuts the columns in thirds along the table's middle line; the app (#332) cuts them
  along each tray's own row. Both give the same locations for this layout, which lies square to
  the table, but the app's rule is not what was checked here.
- **Timing rests on the written finish times** and the one-minute photo interval; no time per
  tray was recorded (16.2).
- The window for shuffle 1, the 15-minute widening and the 1-hour rule are choices;
  the photo width of 9152 px is a constant in the script, not read from the photos.
- Raw data: the database copy `~/scratch/332/prod/rig.db` and the script's tables in
  `~/scratch/332/analysis/` (`expected.csv`, `comparison.csv`, `measured_slot_stays.csv`,
  `measured_area_stays.csv`, `outside_shuffles.csv`), not kept; the script remakes them from a
  new copy of production's `rig.db`.

### 22.1 The whole run: shuffles 0 to 12 (issue #223, 2026-11-09)

**Label: development check.** The comparison of section 22 repeated over the whole potato run,
22 October to 9 November 2026, after the collaborator's record of shuffles 7 to 12 arrived.
**The method was written on 2026-11-09, after the data were in**, and only as far as the stored
data allow (see Method).

**Known answer.** The same shuffle maps, and the shuffle record with shuffles 7 to 12 added
(`sessions/shuffle-record-2026-10-22.csv`; the collaborator labelled all times CET, and 22 and
23 October are read as summer time, UTC+2).

| Shuffle | Date | Start | Finish (chamber time) | Start to finish (UTC) |
|---|---|---|---|---|
| 7 | Mon 2 Nov | 09:14 | 09:25 | 08:14 to 08:25 |
| 8 | Tue 3 Nov | 09:08 | 09:20 | 08:08 to 08:20 |
| 9 | Wed 4 Nov | 11:49 | 12:01 | 10:49 to 11:01 |
| 10 | Thu 5 Nov | 09:05 | 09:16 | 08:05 to 08:16 |
| 11 | Fri 6 Nov | 09:05 | 11:22 | 08:05 to 10:22 |
| 12 | Mon 9 Nov | 09:30 | 09:42 | 08:30 to 08:42 |

**Data.** Two read-only copies of production's `rig.db` (`ac-testing`, schema version 24), taken
on 2026-11-09 at 09:17 UTC and at 10:41 UTC, the second to include shuffle 12. Nothing was
written on the rig. Experiment 18: 26,043 photos from 22 Oct 08:41 to 9 Nov 10:40 UTC; 17,868
read with trays, and 8,175 with no trays found, all taken between 23:00 and 08:00 UTC, when the
lamps are off. Every photo records calibration `20261022T072523939958`; readings were worked out
with its twin `20261026T153214381640` (section 18, #294), whose slot layout and table tags are
the same to 0.0 px. Two GET requests to production at about 09:20 UTC (`/api/experiments` and
the Table locations page of experiment 18); no other request.

**What changed since section 22.** Production now finds each tray from its blue plastic (#331,
section 21), and experiment 18 was read again with that code on 2 November. Since then
`tray_reading.slot` and `a1_corner` are left empty: 260 of 212,198 readings have them. Cell
readings (#364), which hold the cell of the tray's tag and so its A1 corner, start on
6 Nov 12:28 UTC.

**Method.** Scripts in `~/scratch/223-shuffle-check/` (copied from section 22's `movements.py`
through a wrapper that points it at the full record; the repository was not changed):

- **Slot**: the slot of the slot layout nearest each reading's stored tray centre
  (`tray_placement.nearest_slot`), against the map in force. A map holds from its shuffle's
  recorded finish to the next shuffle's start (shuffle 1, with no start: 60 minutes before its
  finish).
- **A1 corner**: from the cell reading that holds the tag. A1 is SW when that cell lies south of
  the tray's centre in the photo, else NE. Only from 6 Nov 12:28 UTC, so only for maps 11 and 12.
- **Timing**: per shuffle, the first photo in which any tray had left its old slot, and the first
  in which all 12 trays sat in their new slots.
- **Outside shuffles**: every change of a tray's slot more than 30 minutes from a shuffle
  window. 30 minutes is a choice.
- The 28 Oct 08:47:53 to 08:50:01 UTC photos (duplicate tag check, 17.12) are left out of the
  timing and outside checks, and counted in the slot check.

**Result.**

| Check | Matched |
|---|---|
| Slot, 13 maps x 12 trays | 156 of 156 |
| Slot, photo readings | 209,001 of 209,012 |
| A1 corner, tag cell readings after shuffles 11 and 12 | 34,101 of 34,101 |
| A1 corner, maps 0 to 10 | not checked (no data stored) |

- **The 11 readings off the map**: trays 1 and 4 read in North 6 in one photo, 27 Oct 08:37:53 UTC
  (cause not known); tray 1 in South 1 in 5 photos, 28 Oct 08:47:53 to 08:50:01 (the duplicate
  tag, 17.12); tray 2 on 5 Nov and tray 11 on 6 Nov in South 3 for South 4, each at 00:28:53 and
  08:00:53 UTC, the last photo before the lamps go off and the first after they come on, where
  only the tag was found ("tag only") and the tag's centre stands for the tray's. None is a move.
  Section 22's second event (tray 2, 29 Oct 12:23:53 UTC) no longer appears after the re-read.
- **Timing**, shuffles 7 to 12:

  | Shuffle | Recorded (UTC) | First tray out of its old slot | All 12 in their new slots |
  |---|---|---|---|
  | 7 | 08:14 to 08:25 | 08:20:53 | 08:24:53 |
  | 8 | 08:08 to 08:20 | 08:15:53 | 08:20:53 |
  | 9 | 10:49 to 11:01 | 10:56:53 | 11:00:53 |
  | 10 | 08:05 to 08:16 | 08:12:53 | 08:16:53 |
  | 11 | 08:05 to 10:22 | 08:32:53 | 10:20:53 |
  | 12 | 08:30 to 08:42 | 08:38:53 | 08:42:53 |

  Over shuffles 1 to 12, the last tray reached its new slot from 1.1 minutes before to
  0.9 minutes after the recorded finish, within one photo interval. The first tray left its slot
  2 to 10 minutes after the recorded start (28 minutes in shuffle 11).
- **Shuffle 11** took 2 h 17 min. From 08:14 UTC, 1 to 3 trays were unread per photo; trays moved
  from 08:32; trays 1 to 8 were off the table from 09:31 to 10:15; the new layout was
  complete at 10:20:53. Why it took longer was not recorded.
- **Outside shuffles: no move.** The only changes are the one-photo and lamp-edge readings above.
- **The app's Table locations page** (09:20 UTC, before shuffle 12) gives every tray its planned
  location for maps 0 to 11, with 0 mismatches. Every move it shows lies between a shuffle's
  start and 14 minutes after its finish. It shows no dwell warning (limit 96 hours), and 4 short
  extra stays from shuffle 11 (trays 2, 5 and 11).
- **Tags found**, per tray per day, of the photos read with trays: 97.0 to 100%, except 6 Nov,
  91.3 to 100%. That day, 531 of 1,644 tray readings were missing inside shuffle 11's window and 3
  outside it.
- **Photos**: none missed (`photos_missed` 0). 7 gaps of 25 to 36 s in the schedule, none during
  a shuffle or in the hour after one.

**What it covers.** Tray identity and slot as stored by the production rig over 18 days, through
the light cycle and 12 shuffles, with 7 trays carrying growing potato plants. The table locations
the app shows for this run follow the shuffle plan.

**Limits of the evidence.**

- **The A1 corner of maps 0 to 10 is not checked.** The data for it are not stored since #331.
  The corner of maps 11 and 12 comes from the tag's cell, so it shows the tag lay at the planned
  end of each tray. It cannot show a tag moved off cell A1, since a 4 x 5 tray's A1 is defined
  as the corner nearest its tag (#391).
- **The slot is worked out from the tray's centre**, not read from a stored slot, and the
  readings come from the re-read of 2 November, not from the photos as they were first read.
- **The method was written after the data**, unlike section 22.
- **Tags under leaves are not checked apart**; the per-day share of tags found is the only
  measure of it.
- The Table locations page was not checked after shuffle 12.
- Raw data: the database copies `~/scratch/223-shuffle-check/prod/` and `prod2/`, and the scripts
  and outputs in `a/`, `b/` and `c/` there, not kept.

## 23. Time per table location in the app, tried on the development rig (issue #332, 2026-11-02)

**Label: development check.** Whether the app's count of time per table location (#332), its
too-long warning and hiding a tray behave as decided, on a live rig with real photos. The answer
is what Aaron saw on the pages and the rig's own readings, not an independent measurement, so this
is not a validation. The method was not written down before the session: Aaron tried each
feature while the agent guided him, and this entry is written afterwards.

**Setup.** Development rig `npec-rig-01`, branch `332-tray-dwell` (PR #336) from 2026-11-02 08:05
UTC, rig.db version 15, then 16 from 09:04 UTC. Experiment 2, "development rig", running since
2026-10-28 13:24 UTC, one photo a minute; its tagged trays 76 to 87 (section 21.2) were first
read on 2026-10-30 from 08:13 UTC. Table locations as decided on #332: a 3 x 2 grid, NW NM NE over
SW SM SE, between the table tag rows; a move only when a tray's centre stays over 1 hour in
another location; absences up to 48 h do not break a stay.

**What was tried, and what was seen.** All times UTC.

| Step | Done by Aaron | Seen |
|---|---|---|
| Time per location | Opened the Table locations panel | Each tray's hours per location. The export code, run on the rig at 08:26, gave 72.15 to 72.22 h for each of trays 76 to 87, each in one location: 30 Oct 08:13 to 2 Nov 08:26 is 72.2 h, nights included |
| Limit | Stepped the limit through 1, 2, 3, 4 and 5 days, saving each | Warnings appeared and disappeared with the limit, in the panel, the Experiments page's Running box and the Gallery banner |
| Locations in the Gallery | Opened a photo's Info | Each tray named by its location |
| Hide | Hid trays 12, 13, 26 and 27 (each read in 7 to 12 of about 3,000 photos, likely misread tags) and 82 and 83 (laid on the table for a few minutes in section 21.2), reloaded | Each stayed one line, "hidden"; after the review, Hide first asks for confirmation |
| Swap | Swapped trays 78 (NE) and 81 (SM) by hand | The rig read each in the other's place from the 08:31:49 photo. From about 09:32, 1 hour later, the panel showed the move on both trays: an arrow on its map and its timeline split in two named pieces (Aaron, 2026-11-02) |

Readings: tray 78 in NE in 2,996 photos from 30 Oct 08:14 to 2 Nov 08:30, then in SM in 127
photos from 08:31:49 to 10:36; tray 81 the reverse, 2,992 and 127 photos (rig.db read-only,
2026-11-02 10:36).

**Result.** Every feature behaved as decided. One swap of two trays was counted as a move on
both, after 1 hour, as the rule says.

**Limits of the evidence.**

- One swap, of two trays, between two locations far from any line. A tray moved near a line
  between locations, a tray off the table for over 48 hours and a stay over the 4-day default
  were not tried live; they are covered by unit tests only (`tests/test_dwell.py`).
- The live trays had stayed in place since 30 Oct, so the warnings were seen only with limits
  of 1 to 5 days against stays of about 3 days, never at the 4-day default in a real experiment.
- The pages were looked at, not measured; times on the panel are shown in UTC.
- Raw data: development's `rig.db`, experiment 2 (kept on the rig); the export output of 08:26 at
  `~/scratch/sam297/332-live-export/` (not kept).

## 24. Hand outlines of the potato plants, against the green threshold (issue #352, method written 2026-11-04, before pass 2 and before any rule is compared)

**Label: development check.** Which colour rule finds the leaf area that a person outlines on the
rig's own photo, and how much that person's outlines vary between two passes. The outlines are
drawn on the rig's pixels and turned into mm² with the rig's scale, so they test the colour rule
only, not the camera or the scale. That is why this is not a reference comparison.

**Why.** The development check on issue #352 (2026-11-03) found the green threshold in use
(greenness (2G - R - B) / (R + G + B) > 0.1 and G > R, `segmentation.py`) reads about 0.6 of the
area found at a cut of 0 on trays 1 to 6 (mean 0.59, sd 0.10, n = 30, 26 October to 3 November),
and that the soil sits at greenness -0.155 to -0.165 and the leaves at +0.035 to +0.085 on every
day. Neither cut has been checked against an outline. The supervisor's SAM 2.1 mask of tray 6 is
not used as the reference: it was made on a photo from a different camera at very close range
(Aaron, 2026-11-04).

**Order of events.** The rulebook below was written at 2026-11-04 08:12 UTC. Pass 1 was done the
same morning and saved by 09:38 UTC, before this entry was written. Pass 2 and every comparison
with a rule come after it. Aaron has not seen any rule's outline on these crops, and will not
until pass 2 is saved.

**The still.** Production rig `ac-testing`, capture 19380, `2026-11-03_105853_597207` (UTC),
experiment 18 "Potato Plants v001": exposure 4625 µs, analogue gain 1.0, lens 6.05 (locked), full
size 9152 x 6944 px, no flags.

**The plants.** 5 plants on each of trays 1, 3 and 6 (as numbered in the still's tray readings;
tray 6 is the supervisor's tray 1), 15 in all, chosen by `imagej_crops.py` (see Raw data):

- A loose rule finds where plants are, only to choose where to cut: greenness > 0, G > R, not
  blue (B above both R and G), inside the tray outline, and not within 60 px of white tag paper
  (all three channels above 140). Pieces up to about 14 px apart are joined (a 15 px maximum
  filter); pieces under 150 px (about 6 mm²)
  are dropped.
- The pieces are ranked by size, and 5 are taken evenly along the ranking, smallest to largest.
- Each crop is the piece's box plus 40 px on every side, in the still's own pixels, saved as
  lossless TIFF with nothing drawn on it. `manifest.csv` holds each crop's corner in the full
  still and the tray's mm² per px (its stored area divided by its stored pixel count,
  0.0407 to 0.0408 mm² per px, about 0.20 mm per px).
- Tray 6 plant 1: its first crop (109 x 109 px) cut off part of the plant, because the loose rule
  found only part of it. It was replaced by a 220 x 220 px crop centred on the plant by eye
  (`t6_p1b`), and the first outline is not used.

**The outlines.** ImageJ (version not recorded), by Aaron, on a Mac, by these rules
(`RULES.txt`):

| Rule | What it says |
|---|---|
| R1 | No rule's outline is looked at before or during outlining |
| R2 to R4 | Same screen and room light each pass; no brightness or contrast change; 800% zoom; polygon tool, a point at least every 2 px on curves |
| R5, R6 | Only the plant nearest the crop centre; everything green or yellow-green attached to it counts: true leaves, cotyledons, stalks |
| R7, R8 | Overlapping leaves are outlined once, from outside; soil between leaves is left out where the gap is at least 2 px wide |
| R9, R10 | Dark shadow next to a leaf is soil unless leaf colour or texture shows in it; pale, yellow or brown parts of a leaf count |
| R11 | The edge is traced through the middle of the blur, halfway between leaf and soil colour |
| R12 | A doubtful part over about 4 px across goes in if more than half of it looks like leaf, and is noted |
| R13 to R15 | Two passes: pass 1 in file order, pass 2 on another day in reverse order without opening pass 1; one sitting each; pass 1 is not corrected afterwards |

ImageJ's area for a polygon is the count of pixels whose centres lie inside it (section 5.1).
Areas are taken in pixels and turned into mm² with the tray's mm² per px.

*Pass 1 as saved.* 16 rows and 16 outlines (`pass_1_2026.11.04_Results.csv`,
`pass_1_2026.11.04_Results.roi.zip`). `t6_p1b` was measured twice in the sitting (3526 and
3670 px); the saved outline is the second (same box, 3674 px by the polygon's own area), so 3670
is used. The old `t6_p1` row is left out: 15 plants.

**The rules compared.** Fixed here, before any comparison:

| Rule | Plant where |
|---|---|
| A, in use | greenness > 0.1 and G > R |
| B | greenness > 0 and G > R (the valley between soil and leaf in the #352 check lay at -0.025 to +0.025) |
| C | greenness > 0 and not blue, without G > R |
| D | greenness above halfway between the tray's soil and leaf peaks on this still, and not blue, without G > R (peaks found as in the #352 check, from the tray's greenness histogram in steps of 0.01) |

ExG minus ExR at 0 is not tried again: it took in the soil in section 19.2.

**What is worked out, per plant and per rule, inside its crop.**

- Area ratio: the rule's pixels in the crop divided by the hand outline's pixels.
- Missed share: hand-outline pixels the rule does not count, divided by the hand area.
- Extra share: rule pixels outside the hand outline, divided by the hand area.
- For each rule: mean, sd and range of the ratio over the 15 plants, against each pass.
- The person's own spread: pass 2 area divided by pass 1 area, per plant; its mean, sd and range.
  A rule is called closer than another only where the difference between them is larger than this
  spread.

Which rule the app uses, or whether the page warns instead, is Aaron's decision with these
results. No pass mark is set in advance.

**Limits of the evidence (as planned).**

- One still, one time of day (10:58 UTC), three trays of six, 15 plants, one person.
- Plants the loose rule missed entirely could not be chosen, so the sample leans to plants with
  some clearly green pixels.
- Crops cover the plant and a 40 px ring of soil. Errors elsewhere on the tray (blue plastic, tag
  paper, empty cells, soil specks far from a plant) are not measured here; each rule's whole-tray
  picture is looked at for those separately.
- The person sees the same blur as the rule; what lies under the blur, and leaves hidden by other
  leaves, are not known to either.
- Scale and plant height are not tested (validation, section 18; height adds about 0.145% of area
  per mm).
- Raw data: `~/scratch/thr-352/` on the controller (crops, `manifest.csv`, `RULES.txt`, pass files,
  `code/imagej_crops.py`). Copied on 2026-11-05 to `experiments/352-green-threshold/`.

#### 24 results (2026-11-05)

**How it went.** Pass 2 was saved on 2026-11-05 by 08:35 UTC (`pass_2_2026.11.05_Results.csv`,
`pass_2_2026.11.05_Results.roi.zip`). Its rows are numbered in file order, so it was done in file
order, not in reverse as R13 asked. One outline in each pass was saved only as its box (ImageJ type
1, pass 1 `t3_p4`, pass 2 `t6_p5`): their areas count, their overlap measures do not (n = 14).
Each saved outline turned into pixels (centre inside the polygon) gives ImageJ's own area within
3 px, so the outlines are read as ImageJ measured them.

**The person's own spread.** Pass 2 area divided by pass 1 area: mean 1.017, sd 0.057, range 0.933 to
1.132 (15 plants). IoU (pixels in both outlines divided by pixels in either) of pass 1 against pass
2: mean 0.915, sd 0.030, range 0.839 to 0.945 (13 plants). This IoU is the ceiling a rule can be
expected to reach against these outlines. The two lowest are the first two plants outlined (`t1_p1`
0.870 and `t1_p2` 0.839), whose pass 2 areas are also the largest change (+13%).

**The rules against pass 1** (mean over 15 plants, range; IoU, missed and extra over 14). Missed:
outline pixels the rule does not count, over the outline. Extra: rule pixels outside the outline,
over the outline.

| Rule | Area ratio | IoU | Missed | Extra |
|---|---|---|---|---|
| A, current rule | 0.309 (0.069 to 0.528) | 0.297 | 70.3% | 0.0% |
| B, zero cutoff, green over red | 0.456 (0.262 to 0.632) | 0.449 | 55.0% | 0.0% |
| C, zero cutoff, not blue | 0.783 (0.624 to 0.916) | 0.767 | 22.8% | 0.6% |
| D, per-tray halfway | 0.929 (0.803 to 1.065) | 0.869 | 10.5% | 3.0% |

Against pass 2: area ratios 0.308, 0.450, 0.771 and 0.916; IoU 0.305, 0.446, 0.765 and 0.863.

**Whole trays on the same still (trays 1 to 7).** Rule D also counted the tag's white paper (its
area 1.85 to 2.38 times rule C's); with pixels within 30 px of white left out, 1.13 to 1.35 times, as
in the crops (1.19). On tray 4 the peak finder found no leaf peak, so rule D had no cutoff there: on
every tray the leaf side of the greenness histogram is a flat shoulder from 0 to +0.1, not a
separate peak (`tray4_vs_tray6_histogram.png`, see Raw data). Tray 6: rule D 2402 mm², the app's
stored area 575 mm².

**Findings.**

1. The current rule counts about a third of the leaf a person outlines (0.31), and less on small
   plants (0.07 on the smallest). The shortfall depends on plant size, so no single factor
   corrects it.
2. Lower cutoffs count more leaf and little soil near the plants: from rule A to rule D the missed
   share falls from 70% to 11% while the extra rises from 0% to 3%. Rule D's IoU (0.87) is near the
   ceiling (0.915).
3. A cutoff that needs the leaf peak is fragile: the peak is weak on every tray and missing on one.

*Figures.* `docs/figures/24/rules-sheet-1.jpg` and `rules-sheet-2.jpg`: per plant, the crop, then
rules A to D (magenta) with the pass 1 outline (white), 2x; made by `compare.py`, scaled to 1/2.
*Raw data.* `experiments/352-green-threshold/`: the crops, both passes and the rulebook in
`data/imagej/`; per-plant numbers in `data/results/24-per_plant.csv` and `24-iou_per_plant.csv`;
`code/compare.py`, `code/rois.py`.

### 24.1 One fixed cutoff on six days (method written 2026-11-05, before the run)

**Label: development check.** Added after the results of section 24 were seen, so the cutoff below
is chosen, not blind. Rule D's per-tray cutoff on the 3 November still was -0.02 to -0.06 (trays
1 to 3, 5 to 7), and on tray 4 no leaf peak was found, so rule D had no cutoff there. The leaf side
of every tray's histogram is a flat shoulder from 0 to +0.1, not a separate peak, so a cutoff that
depends on finding that peak is fragile.

**Rule E.** Greenness > -0.045 (the mean of rule D's cutoffs on the 3 November still) and not blue,
without G > R, with the tag area left out: pixels within 30 px of white paper (all three channels
above 140). The app would leave out cell A1 from the tray placement instead; the white test stands
in for it here.

**Stills.** The six copied production stills of the #352 check, 10:58:53 UTC on 23, 26, 29 and 31
October and 2 and 3 November (captures 3536, 7856, 12180, 15060, 17940, 19380), trays 1 to 7.

**What is worked out.**

1. On the 3 November crops of section 24: rule E against both passes, with the numbers of
   section 24 (area ratio, missed, extra, IoU). Not held out: the cutoff was chosen on this still.
2. Per tray and day, whole tray, tag area left out: rule E's area divided by rule C's. In the crops
   of section 24 rule D gave about 1.19 times rule C. If the leaf edge looks the same every day, the
   ratio stays about the same; a ratio that grows on one day points to soil being counted.
3. Per tray and day: the share of rule E's pixels in pieces under 30 px (about 1.2 mm²), counted as
   specks, and the same for rule C.
4. Tray 7 (six empty soil cells and a green tile, no plants): rule E's area, which should be near 0
   apart from the tile.
5. One picture per day, tray 1 and tray 7, rule E in magenta, for Aaron to inspect for wrong
   pixels.

**Limits (as planned).** No hand outlines on days other than 3 November, so accuracy is measured
only there, on the still the cutoff was chosen from. Items 2 to 5 test consistency and soil
counted as plant, not leaf missed. One still per day, all at 10:58 UTC.

#### 24.1 results (2026-11-05)

1. *Crops (3 November).* Rule E against pass 1: area ratio 0.970 (0.837 to 1.375), missed 9.2%,
   extra 6.1% (one plant 39%), IoU 0.859 (0.707 to 0.902); against pass 2 0.953 and IoU 0.864.
   Not better than rule D, and its spread over plants is wider.
2. *Whole trays, six days* (`data/results/24.1-per_tray_day.csv`). Rule E's area over rule C's, and
   the share of rule E's pixels in pieces under 30 px:

| Day | Rule E / rule C, trays 1 to 7 | Small pieces |
|---|---|---|
| 23 Oct | 1.31 to 2.05 | 3 to 24% |
| 26 Oct | 1.25 to 1.87 | 2 to 14% |
| 29 Oct | 1.39 to 1.90 | 2 to 13% |
| 31 Oct | 1.35 to 1.61 | 1 to 10% |
| 2 Nov | 1.25 to 1.48 | 0.4 to 7% |
| 3 Nov | 1.18 to 1.38 | 1 to 7% |

3. *What the extra is.* In the pictures the plants are clean, even the seedlings of 23 October. The
   extra is a fringe along the soil cells' edges, mostly their right sides, where a pixel mixes
   brown soil and blue plastic, scores near greenness 0 and is not "blue". It is roughly the same
   size every day, about 100 to 300 mm² per tray, so as the plants grow its share falls: about as
   large as the plants on 23 October, about a tenth of them on 3 November.
4. *Tray 7* held plants in its soil cells as well as the green tile, so item 4 (empty cells) could
   not be done as planned.

**Finding.** A fixed low cutoff gives the wrong numbers exactly when plants are small.

*Figure.* `docs/figures/24.1/fixed-low-cutoff-tray1.jpg`: tray 1 on 3 November 10:58 UTC, rule E in
magenta: the plants and the fringe along the cell edges; made by `fixed_cut.py`, 1/2 size.
*Raw data.* `data/results/24.1-per_tray_day.csv`, `code/fixed_cut.py`.

### 24.2 Leaf edges kept only where they join a leaf core (method written 2026-11-05, before the run)

**Label: development check.** Added after the results of 24.1 were seen. Rule E (greenness >
-0.045, not blue, tag area left out) also counted a fringe along the soil cells' edges, where a
pixel mixes brown soil and blue plastic: about 100 to 300 mm² per tray on every day, as large as
the plants on 23 October. Rule A (greenness > 0.1 and G > R) counted almost nothing outside the hand
outlines (extra 0% in section 24). Rule F joins the two: rule A finds where leaves are, rule E
finds how far each leaf reaches.

**Rule F.**

1. Core: rule A's pixels, tag area left out.
2. Reach: rule E's pixels, cut into pieces that touch side or corner (8-connected).
3. A piece of rule E is plant when it holds at least one core pixel; every other piece is left
   out, whatever its size. No size limit, no shape limit.

Nothing in rule F was set from the results: the cutoffs are those of rules A and E, and "at least
one core pixel" is the simplest choice.

**What is worked out.** As 24.1 items 1 to 3 (the 3 November crops against both passes; whole
trays 1 to 7 on the six stills, rule F divided by rule C, and specks), and:

4. Pieces left out that are 150 px (about 6 mm²) or larger, per tray and day: these could be
   plants with no core. Each is looked at in the pictures.
5. One picture per day for trays 1, 3 and 7: rule F in magenta, the pieces of rule E it leaves out
   in cyan, for Aaron to inspect.

**Limits (as planned).** As 24.1. A plant with no pixel above 0.1 and G > R is lost entirely;
item 4 and the pictures are the only check for that.

#### 24.2 results (2026-11-05)

1. *Crops.* Grow from cores against pass 1: area ratio 0.956 (0.837 to 1.226), missed 9.3%, extra
   4.7%, IoU 0.868 (0.791 to 0.908); against pass 2 0.940 and IoU 0.873. As good as rule D, with a
   narrower spread than rule E.
2. *Whole trays, six days.* Grow from cores over rule C: 1.17 to 1.34 on most trays and days (0.94 to
   1.42 over all), close to its 1.24 on plants alone; small pieces almost 0 everywhere. Rule E's
   fringe is left out.
3. *Pieces left out of 150 px or more:* on many trays, the largest 1530 px (about 62 mm²). In the
   picture of 2 November tray 3 they are the fringe (cyan), and one whole plant (row 2, column 2):
   a plant with no pixel above the cores' cutoff is dropped whole.
4. *Momentary or lasting?* (Aaron's question.) The 31 photos of 2 November 10:43:53 to 11:13:53 UTC
   (one a minute, exposure 4365 µs, gain 1.0 in all; tray 3 with the 10:58 outline; plants found on
   the 10:58 photo as the zero cutoff, not blue pieces of 150 px or more joined within 15 px; 19
   found): 18 plants have a core in all 31 photos (smallest core 60 px). Plant 3, the lost one, has
   none at 10:58 and 10:59 only; in the others its core is 1 to 121 px (under 10 px in 6), and its
   greenest pixel 0.099 to 0.175. With a core it reads 54 to 65 mm², without one 0.

**Findings.** Grow from cores keeps the fringe out and matches the outlines as well as rule D. It
loses a small pale plant in some photos: noise over time, as long as it is rare (Aaron,
2026-11-05: one dropped photo in thousands is expected noise; bias is the failure).

*Figures.* `docs/figures/24.2/grow-from-cores-tray3.jpg`: 2 November 10:58 UTC tray 3, magenta kept,
cyan pieces left out (drawn 2 px wider); `tray3-plants-numbered.jpg`: the 19 plants as numbered in
item 4. Made by `core_grow.py` and `sequence.py`, 1/2 size.
*Raw data.* `data/results/24.2-*.csv`; the 31 photos stay in experiment 18's folder on `ac-testing`.

### 24.3 Grow from cores as a time series, and its cost per photo (method written 2026-11-05, before the time series)

**Label: development check.** The goal for plant area is a reliable value over time, measured
without a break (Aaron, 2026-11-05): a plant missing from one photo in many is noise, and only a
bias (a plant lost often, area added steadily, a value low by the same amount every day) is a
failure. A rule is also only useful if it keeps the rig's pace of one photo a minute (Aaron,
2026-11-05).

**Names.** From here on the rules have names (letters as an index):

| Letter | Name | Plant where |
|---|---|---|
| A | Current rule | greenness > 0.1 and G > R |
| B | Zero cutoff, green over red | greenness > 0 and G > R |
| C | Zero cutoff, not blue | greenness > 0 and not blue |
| D | Per-tray halfway | greenness above halfway between the tray's soil and leaf peaks, not blue |
| E | Fixed low cutoff | greenness > -0.045, not blue, tag area left out |
| F | Grow from cores | pieces of the fixed low cutoff that hold at least one pixel of the current rule (24.2) |

**Observation behind this test (24.2, 2026-11-05).** On the 31 photos of 2 November 10:43:53 to
11:13:53 UTC (one a minute, exposure 4365 µs and gain 1.0 in all), tray 3: 18 of its 19 plants
kept a core in all 31; the smallest, palest plant (row 2, column 2) had no core in 2 photos
(10:58 and 10:59) and a core of 1 to 121 px in the others. With a core it read 54 to 65 mm²
under grow from cores; without one, 0.

**Cost per photo (measured before this entry was written).** Controller (Raspberry Pi 5, 4 GB, the
same processor as both rigs), one full 64 MP photo (2026-11-02 10:58:53), each rule in its own
process, the median of 3 runs: JPEG decoding 0.6 s; current rule 1.24 s; fixed low cutoff 1.55 s;
grow from cores 2.08 s (OpenCV's connected pieces, already used by the app). Peak memory: 649 MB
(current rule, the decoded photo included) and 973 MB (grow from cores) for the whole photo at
once. Grow from cores adds about 0.8 s and 320 MB per photo: about 3 s in all with decoding,
against one photo a minute.

**Photos.** Experiment 18, every photo from 12:00 to 13:59 UTC on 26 October, 29 October and
2 November (120 each, 360 in all; no shuffle was recorded in these hours, and the lights are
steady), trays 1 to 7, read-only copies. The 4 photos the app marks as a visit are left out. Each
tray's outline is that stored in rig.db for each photo. Plants are found once per tray and window,
on the window's first photo, as the zero cutoff, not blue pieces of 150 px or more joined within
15 px; the tray's shift over the window is reported.

**What is worked out.**

1. Per plant and window: the share of photos in which grow from cores loses it (0 px).
2. Per tray and window: the photo-to-photo spread (sd as a percentage of the mean) of the current
   rule and of grow from cores, and the same after a median over 15 photos.
3. Per tray: the mean of each rule per window, so growth from day to day, and grow from cores
   divided by the current rule per window (whether the current rule's shortfall changes as the
   plants grow).
4. The time taken per photo in this run.

**Limits (as planned).** As 24.1 and 24.2: no hand outlines on these days, so these numbers test
steadiness and bias between the rules, not accuracy. Three windows, all in the afternoon.

#### 24.3 results (2026-11-05)

**Run.** 356 photos (4 visits left out), trays 1 to 7 (2491 tray readings), the tray's largest shift
over a window 17.4 px. Three processes at once ran the controller out of memory (about 835 MB each;
the kernel stopped one process and two small desktop services); that share was run again alone.
Alone, a photo of 7 trays took about 1.5 s, decoding included (2.4 s with three sharing the
processor). The script's own current rule reproduced the app's stored area on every tray.

**Plant regions** found on each window's first photo: 114, 109 and 118 (fewer than the plants:
neighbours joined, or plants under 150 px missed), so loss rates are per region.

| Window | Never lost | Lost in under 5% | 5 to 50% | 50% or more |
|---|---|---|---|---|
| 26 Oct | 80 | 19 | 10 | 5 |
| 29 Oct | 65 | 17 | 22 | 5 |
| 2 Nov | 94 | 8 | 13 | 3 |

All 24 regions lost in 20% or more of a window's photos are real plants. Most look dull blue-green,
and some lose only part of their leaves. The cause first named here (the "not blue" condition) was
wrong: 24.4 shows these leaves almost never have blue above green; they are dull, with few pixels
above greenness 0, so they lack a core in many photos.

**Photo-to-photo spread** (sd as % of mean, per tray and window): current rule 1.8 to 37.0%, after a
median over 15 photos 0.6 to 33.4%; grow from cores 1.5 to 21.6%, after the median 0.9 to 15.7%.

**Growth, and the current rule's shortfall.** Grow from cores over the current rule, per window:
26 October 4.5 to 11.6 (trays 1 to 6), 29 October 4.7 to 10.7, 2 November 3.0 to 4.8. The current
rule's shortfall is largest on young plants, so it also understates early growth. Tray 7 (0.34,
0.95, 1.16) differs: the current rule counts its green tile.

*Figure.* `docs/figures/24.3/lost-regions.jpg`: every region lost in 20% or more, on its window's
first photo, magenta grow from cores, 2x; made by `ts_lost_sheet.py`, scaled to 1/2.
*Raw data.* `data/results/24.3-part0.csv` to `part2.csv` (per photo and tray, with per-region pixel
counts); `code/ts.py`, `ts_summary.py`, `bench.py`.

### 24.4 Green squares on blue mats (method written 2026-11-05, before the squares were moved)

**Label: development check.** Grow from cores (24.3) loses plants whose leaves look blue-grey: 24
plant regions were lost in 20% or more of a window's photos, every one a real plant, most of them
dull blue-green (`lost_regions.png`, see Raw data). The likely cause is the "not blue" condition,
added to keep the tray plastic out. Researchers sometimes lay a blue mat on the soil round a plant
(against algae and to slow drying), which would put blue next to every leaf edge. Before the blue
condition is narrowed, two things are measured with targets of known area.

**Questions.**

1. Does a blue mat under a green square change the area a rule reads for it?
2. Do the colours of tray plastic, mat and blue-grey leaf overlap, or can a narrower blue condition
   keep the first two out and the leaf in?

**Setup, by Aaron in the production chamber, experiment 18.** The green test squares (section
18.5, sizes from their calliper readings) are moved into tray 7, on soil, then left for 30 minutes
(one photo a minute, no extra photos). Then a blue mat is slid under each square without moving
it, and left. One mat lies on its own. Recorded: the time of each step (Aaron), which square lies
where, and one mat's thickness by callipers (a square on a mat is raised by it, about 0.145% of
area per mm).

**What is worked out.**

1. Per square, for the current rule and grow from cores: the mean area over the photos before and
   after the mats, its spread, and the change. The squares are not moved in between, so the change
   is the mats' (with the height corrected).
2. Colour of the plastic, the lone mat and the lost blue-grey leaves (24.3): greenness and how far
   blue exceeds green and red, as histograms on one picture, to see whether a line separates them.

**Limits (as planned).** Flat printed squares, not leaves: their colour is not leaf colour, so
question 1 tests the mat's effect at an edge, not on leaf colour. One tray, one position per
square, one session.

#### 24.4 results (2026-11-05)

**What was done, and how it differed from the plan.** Aaron moved the twelve green squares into
tray 7 at 12:00 local time (11:00 UTC) and slid blue mats under them at about 12:45 (11:45 UTC);
the mats measure about 1.5 mm thick (callipers). The rig marked people at the table at 11:00 to
11:05 and 11:42 UTC. Differences from the method:

- The squares sat on their grey backing sheets on the pots, not on soil, so "before" is grey
  backing and "after" is blue mat.
- To lay the mats, the squares were peeled off the backing (they were held with double-sided 3M
  tape) and set loose on top of the mats. So each square was moved and turned a little between the
  two halves (by 6 to 66 px, about 1 to 13 mm; one match at 157 px is between two 10 mm squares),
  and may not lie quite flat. The scale changes by about 0.5% across a tray, so the move matters
  far less than the effects below.
- No mat lay on its own. Mat colour was taken from pixels blue in the 12:00 photo but not blue
  (widened 7 px) in the 11:30 photo, away from the squares.
- The mats raise the squares by 1.5 mm minus the backing's thickness (not measured); the "after"
  areas are divided by 1.0022 for 1.5 mm.

**Photos.** Before: 11:06 to 11:41 UTC, 36 photos. After: 11:47 to 12:17 UTC, 30 photos. Exposure
4209 to 4469 µs, gain 1.0. Each square was found as a bright green piece of at least 1500 px and
measured in its box widened by 25 px; areas use tray 7's stored mm² per px. 791 readings of 792.

*An error found and corrected during the analysis.* The tag area was first left out as all pixels
within 30 px of any bright pixel (all three channels above 140). The squares are bright mint (median
R G B 171 225 194), so their edges were taken for tag paper and up to half of each small square was
cut away from the two rules with that step. The tag test was narrowed to large colourless white
pieces (all channels above 140, channels within 25 of each other, pieces of at least 5000 px). The
results below use the narrowed test. The plant results of 24.1 to 24.3 are not affected: soil and
leaves are never that bright.

**Area read divided by calliper area** (the mean over each square's photos; mean and range over the
squares of each size; four squares of 10 and 20 mm, two of 40 and 55 mm):

| Rule | Size | On grey backing | On blue mat | Change |
|---|---|---|---|---|
| Current rule | 10 mm | 0.983 (0.932 to 1.060) | 0.850 (0.803 to 0.949) | -13.5% |
| | 20 mm | 1.025 (0.981 to 1.069) | 0.989 (0.939 to 1.026) | -3.5% |
| | 40 mm | 0.986 (0.979 to 0.993) | 0.966 (0.961 to 0.971) | -2.0% |
| | 55 mm | 1.009 (1.000 to 1.018) | 1.003 (0.997 to 1.009) | -0.6% |
| Zero cutoff, not blue | 10 mm | 1.201 (1.182 to 1.220) | 0.961 (0.940 to 0.980) | -20.0% |
| | 20 mm | 1.107 (1.085 to 1.129) | 0.990 (0.961 to 1.019) | -10.6% |
| | 40 mm | 1.032 (1.028 to 1.036) | 0.974 (0.972 to 0.976) | -5.7% |
| | 55 mm | 1.038 (1.030 to 1.046) | 1.008 (1.004 to 1.012) | -2.9% |
| Grow from cores | 10 mm | 1.259 (1.233 to 1.281) | 0.963 (0.944 to 0.981) | -23.5% |
| | 20 mm | 1.134 (1.111 to 1.156) | 0.990 (0.961 to 1.019) | -12.7% |
| | 40 mm | 1.047 (1.045 to 1.049) | 0.982 (0.972 to 0.992) | -6.2% |
| | 55 mm | 1.049 (1.040 to 1.057) | 1.021 (1.004 to 1.038) | -2.7% |

Photo-to-photo spread of a square's area (sd as % of its mean, median over the twelve): current
rule 0.66% before and 0.63% after; zero cutoff, not blue 0.39% and 0.29%; grow from cores 0.51% and
0.30%.

**Colour.** (B - G) / (R + G + B), how far blue exceeds green, percentiles 1, 50 and 99:

| Pixels | n | p1 | p50 | p99 |
|---|---|---|---|---|
| Tray plastic (11:30) | 15662 | +0.025 | +0.160 | +0.385 |
| Blue mat (12:00) | 11050 | +0.067 | +0.209 | +0.318 |
| Green squares | 20071 | -0.067 | -0.052 | -0.038 |
| Leaves of the plants lost in 24.3 (greenness > 0, G > R) | 3353 | -0.133 | -0.052 | -0.011 |
| Leaves of all other plants in 24.3 | 193795 | -0.169 | -0.081 | -0.020 |

**Findings.**

1. *The background sets the edge.* On the grey backing, the two low-cutoff rules add a ring round
   each square: 1.259 - 1 of 98.84 mm² over a 39.7 mm perimeter for grow from cores on 10 mm
   squares is 0.65 mm, and 0.049 of 3021 mm² over 220 mm on 55 mm squares is 0.67 mm, the same
   width. On the blue mat the ring is gone, and the low-cutoff rules read within 4% on every size.
   The current rule reads within 3% on grey and loses about 13% of a 10 mm square on the mat.
2. *So a mat laid during an experiment puts a step in the area*, of every rule tried, largest on
   small objects: 13 to 24% on a 10 mm square, 1 to 3% on 55 mm. Researchers lay mats when they need
   them, as part of their protocols (Aaron, 2026-11-05), so the step cannot be avoided, only kept
   small and marked.
3. *Blue never passes for leaf, or leaf for blue.* Plastic and mat always have blue above green;
   squares and leaves practically never do (0.2% of the lost plants' leaf pixels). A mat can be told
   from soil and leaf by colour.
4. *The "not blue" condition is not what loses plants in 24.3* (that was the expectation in the
   24.4 method). The lost plants have few pixels above greenness 0 with G > R at all (3353 across
   24 regions, about 140 each), so they lack a core in many photos: they are dull, not blue.

**Limits of the evidence.** Flat printed squares, not leaves, on grey backing, not soil: what a mat
does at a leaf's edge against soil is not measured here. The squares were moved between the halves.
One tray, one session of 66 photos.

*Figure.* `docs/figures/24.4/tray7-before-after.jpg`: tray 7 at 10:50 (before the squares), 11:20
(on the grey backing) and 11:46 UTC (on the mats), picked from the production photos, cropped to
the tray outline and scaled to 1/3.

*Raw data.* `docs/figures/24.4/summary.txt` (the tables above, from the scripts' output). Scripts
`mats.py`, `mats_summary.py` and `leaf_colour.py` and the per-photo readings in
`experiments/352-green-threshold/` (`code/`, `data/results/24.4-per_square_photo.csv`); the photos
stay in experiment 18's folder on `ac-testing`.

### 24.5 SAM 2.1 small on the outlined plants (method written 2026-11-05, before the run)

**Label: development check.** The supervisor reports accurate plant areas with SAM 2.1 small on
photos from a phone at close range (17.14). In 19.1 the rig's photos were given to SAM 2.1 small
as tiles of about two trays, scaled down about 3 times, before any hand outline existed. Here
each of the 15 plants of section 24 is given to SAM alone, at the photo's full detail, and its
mask is compared with Aaron's two passes of outlines: the best case for SAM on these photos.

**Model.** SAM 2.1 small (Hiera small) as ONNX, `onnx-community/sam2.1-hiera-small-ONNX`, the files
of 19.1 (vision encoder and prompt encoder with mask decoder, full precision; also the 8-bit
vision encoder, for time only), ONNX Runtime on the controller's processor (Raspberry Pi 5,
4 threads). Preprocessing as in 19.1 (`experiments/round3-segmentation/sam21_plants.py`): RGB
resized to 1024 x 1024, ImageNet mean and standard deviation.

**Input and prompts, fixed before the run.**

- Input: each plant's crop of section 24 (the plant's box plus 40 px; `t6_p1b` 220 x 220 px),
  resized to 1024 x 1024.
- Box prompt: the box of grow from cores' piece nearest the crop centre, widened by 25% per side
  (at least 12 px), as 19.1.
- Point prompt: the current rule's pixel in that piece nearest the box centre; if it has none, the
  piece's pixel nearest the centre.
- Of the decoder's three masks, the one with the highest predicted IoU, as 19.1. Its 256 x 256
  output is enlarged to the crop's size and cut at 0.

Nothing is taken from the hand outlines.

**What is worked out.** Per plant, against each pass: area ratio, missed, extra and IoU, as in
section 24; the means and spread over the 15 plants, next to grow from cores and the ceiling
(pass 1 against pass 2, IoU 0.915). Time per plant: encoder and decoder, full precision and 8-bit
encoder.

**Limits (as planned).** 15 plants on one photo; one prompt design; the crops were cut round
plants a colour rule had found, so a plant no colour rule sees is not tested.

#### 24.5 results (2026-11-05)

**Run.** As planned, with two practical changes: the crops were enlarged to 1024 x 1024 with
cubic interpolation (19.1 shrank tiles, with area averaging), and ONNX Runtime's memory pool was
turned off, after two runs were stopped by the kernel for lack of memory (about 2.5 GB with the
pool on; about 1 GB peak with it off). One prompt per plant; the box and point came from grow from
cores and the current rule as planned.

**Against Aaron's outlines** (mean over the plants, range in brackets; IoU over 14 plants, one
outline per pass saved only as a box):

| | IoU, pass 1 | IoU, pass 2 | Area ratio, pass 1 | Missed | Extra |
|---|---|---|---|---|---|
| Ceiling (pass 1 against pass 2) | 0.915 | | 1.02 | | |
| Grow from cores (same piece as the prompt) | 0.872 (0.791 to 0.908) | 0.878 | 0.963 (0.837 to 1.226) | | |
| SAM 2.1 small | 0.773 (0.261 to 0.884) | 0.776 | 1.077 (0.837 to 1.995) | 12.1% | 21.6% (0.1 to 137%) |

On 10 of the 15 plants SAM's IoU is 0.85 to 0.88, near grow from cores. On the other five it takes
in soil next to the plant (a clump, a dark patch or shadow), and on `t6_p1b` reads 1.99 times the
outline (IoU 0.26). On no plant is it clearly better than grow from cores. Its own predicted IoU
(0.75 to 0.93) does not pick out the bad masks.

**Time per plant** (controller, 4 threads): vision encoder 9.7 s (9.1 to 10.9, 15 plants); 8-bit
encoder 6.5 to 7.6 s (5 plants); decoder 0.2 s. With about 130 plants on trays 1 to 7, one photo
would take 15 to 20 minutes on all four cores.

**Findings.**

1. On the rig's photos, given each plant alone at full detail, SAM 2.1 small is less accurate and
   far less consistent than grow from cores. Its failures are spills onto soil, which a colour
   rule does not make.
2. The supervisor's accurate results come from close-range phone photos (17.14). At about 0.2 mm
   per pixel, with leaf edges blurred over 3 to 4 px, SAM sees no more than a colour rule does.
3. At 7 to 10 s a plant it cannot run on every photo; compiling the encoder for the Hailo-8 (not
   supported as shipped) would cut the time but not the spills.

**Limits of the evidence.** 15 plants on one photo, one prompt design (a box and one point);
other prompts or SAM's automatic mode were not tried. The crops were chosen round plants a colour
rule found.

*Figure.* `docs/figures/24.5/sam-vs-grow.jpg`: per plant, left the crop with SAM's box (yellow)
and point (cyan), middle SAM 2.1 small, right grow from cores (magenta), white Aaron's pass 1
outline; made by `sam_crops.py`, scaled to 1/2 of a 2x sheet, so at the photo's own scale.
*Raw data.* `docs/figures/24.5/per_plant.csv`; the script `experiments/352-green-threshold/code/sam_crops.py`;
the model files are those of 19.1.

### 24.6 JPEG setting and grow from cores, on the same frames (method written 2026-11-05, before the run)

**Label: development check.** The #355 session saved three uncompressed frames from the
development rig and the same frames as JPEG at seven settings (metrology log 26 and 26.1, branch
`355-jpeg-quality`): today's setting (quality 75, colour at half resolution, 4:2:0) read plant area
1.4% low under the current rule, mostly from the half-resolution colour. Grow from cores works at
the leaf edge and with a lower cutoff, so the setting could matter more for it.

**Frames.** `npec-rig-01:~/jpegq-355/run-20261105T122904Z/`, read-only copies: `frame0` to `frame2`
(12:29:06, :10 and :15 UTC on 2026-11-05, auto exposure 3689 to 3793 µs, gain 1.0), each as the
uncompressed array (`.npy`, R G B) and as JPEG B (75, 4:2:0, today), C (85, 4:2:0), D (95, 4:2:0),
E (95, 4:4:4), F (75, 4:4:4), G (85, 4:4:4) and H (90, 4:4:4), read with Pillow. The 9 tray
outlines of `trays.json` (trays 76 to 81, 85 to 87), the same for every frame.

**What is worked out.** Per tray, frame and setting, for the current rule and grow from cores (tag
area left out as large colourless white pieces, as 24.4): area divided by the area on the
uncompressed frame, and the IoU of the two masks. Mean and range over the 27 tray-frames per
setting. The scale cancels in the ratio.

**Limits (as planned).** Nine trays of the development rig, its own soil and plants; three frames
seconds apart; the uncompressed frame is the reference, so effects that happen before encoding
(the lens, the sensor's colour pattern) are not seen.

#### 24.6 results (2026-11-05)

Each JPEG version's area over the uncompressed frame's, mean (range) over 27 tray-frames:

| Setting | Current rule | IoU | Grow from cores | IoU |
|---|---|---|---|---|
| B 75, 4:2:0 (today) | 0.987 (0.957 to 1.000) | 0.944 | 1.001 (0.958 to 1.011) | 0.912 |
| C 85, 4:2:0 | 0.990 (0.970 to 1.001) | 0.953 | 1.015 (0.968 to 1.121) | 0.916 |
| D 95, 4:2:0 | 0.993 (0.977 to 1.000) | 0.964 | 1.006 (0.961 to 1.065) | 0.935 |
| F 75, 4:4:4 | 0.995 (0.977 to 1.002) | 0.958 | 0.994 (0.955 to 1.022) | 0.927 |
| G 85, 4:4:4 | 0.996 (0.989 to 1.000) | 0.967 | 1.000 (0.964 to 1.056) | 0.940 |
| H 90, 4:4:4 | 0.996 (0.989 to 0.999) | 0.971 | 1.002 (0.986 to 1.047) | 0.943 |
| E 95, 4:4:4 | 0.997 (0.991 to 1.004) | 0.975 | 1.004 (0.981 to 1.132) | 0.949 |

**Findings.**

1. The current rule repeats metrology log 26: today's setting reads 1.3% low, and full colour
   removes most of it (85, 4:4:4: 0.4% low).
2. Grow from cores shows no bias at any setting, but single trays jump by up to 13%, at settings
   that should be better. The jumps are trays 87, 77 and 86. On tray 87 a whole cell of pale
   soil is counted in one version of a frame and not another: the development rig's soil is pale,
   and parts of it are greening, so its greenness sits at the fixed -0.045 cutoff, and a thin bridge
   of pixels joins it to a leaf core or not. The fixed cutoff, set on production's dark soil, does
   not carry over. (24.7 shows that on the greenish trays grow from cores counts whole soil cells
   in every version, so its ratio near 1 compares a wrong area with itself.)

*Figure.* `docs/figures/24.6/tray87-grow-diff.jpg`: tray 87, frame 0: magenta in both, cyan only at
95 4:4:4, yellow only uncompressed; 1/2 size, made with `jpegq.py`.
*Raw data.* `data/results/24.6-grow_vs_uncompressed.csv`, `code/jpegq.py`; the frames stay on
`npec-rig-01` (`~/jpegq-355/run-20261105T122904Z/`).

### 24.7 Grow from cores with the low cutoff set from the tray's soil (method written 2026-11-05, before the run)

**Label: development check.** Soil changes colour: algae turns it green over weeks, and pots on
the development rig already show it (Aaron, 2026-11-05). In 24.6, on the development rig's pale
soil, grow from cores' fixed low cutoff (-0.045) sat at the soil's own greenness, and whole cells
of soil joined a plant in some versions of a frame and not others (tray 87, up to +13%). A fixed
low cutoff fits one soil. Rule G below moves it with the soil and says when soil and leaf can no
longer be told apart. Aimed at "good enough for today" (Aaron, 2026-11-05), not a final rule.

**Rule G, grow from soil-relative cores.** Per tray and photo:

1. *Tag area out:* the tray's detected AprilTag (the app's tray-tag detector, `tags.py`, run on the
   tray's box), its corner square enlarged 1.6 times about its centre to take in the white paper;
   and, as a backup, pieces of colourless white of at least 5000 px widened 30 px (24.4).
2. *Soil peak:* the greenness histogram of the tray's pixels inside its outline, not blue, tag
   area out, in steps of 0.01 from -0.5 to 0.5, smoothed (Gaussian, sd 2 steps); the soil peak is
   its highest bin below +0.05.
3. *Low cutoff:* soil peak + 0.115 (0.115 is the gap that gives -0.045 on production's soil peak
   of about -0.16; a choice from one soil, not a measurement across soils).
4. *Cores and growing:* as grow from cores: pieces of (greenness > low cutoff, not blue) holding
   at least one pixel of greenness > 0.1 with G > R.
5. *Warning* "soil looks green" when the low cutoff is above 0.05, so within 0.05 of the cores'
   cutoff (a choice).

**Checks.**

1. *Production, 24.3 windows* (26 and 29 October, 2 November, 12:00 to 13:59 UTC), every 4th photo
   (about 90), trays 1 to 7: the soil peak and low cutoff per tray and window, rule G's area
   against grow from cores, and how often the warning shows. Expected: cutoffs near -0.045 and
   areas within a few percent of grow from cores.
2. *Development, the #355 frames* (24.6), 9 trays, 3 frames, all 7 JPEG settings and the
   uncompressed frame: soil peak and cutoff per tray; rule G's area per setting against the
   uncompressed frame (the 13% jumps of tray 87 should go), and the warning.
3. *Aaron's 15 outlines* (section 24): area ratio and IoU, against grow from cores.

**Limits (as planned).** Two soils (production's dark soil, development's pale soil); the 0.115
gap and the warning level are choices; no photos of heavily greened soil with a known answer.

#### 24.7 results (2026-11-05)

1. *Production* (89 photos, 623 tray readings): the tray tag was found in every reading; no
   warnings. The soil peak moves from day to day on the same tray (tray 4: -0.125 on 26 October,
   -0.175 on 29 October; likely watering), so rule G's cutoff ranged from -0.07 to +0.01. Where the
   soil was lighter, rule G read 13 to 26% below grow from cores (trays 2, 3, 4 and 7 on some days,
   0.74 to 0.87); elsewhere within about 4%.
2. *Development* (9 trays, 3 frames): soil peaks -0.095 to +0.005. On the five trays with greenish
   soil (80, 77, 76, 81, 78) grow from cores counted whole soil cells as plant; rule G counted only
   the seedlings (4 to 23% of grow from cores' area). On the four trays with large potato plants
   the two agree (0.91 to 0.96). Against the uncompressed frame, rule G stays within 0.986 to 1.007
   at every setting (IoU 0.96 to 0.98). The warning showed on 7 of 9 trays, including two potato
   trays whose areas look right (cutoff 0.06).
3. *Aaron's outlines:* rule G 0.901 (0.657 to 0.989), IoU 0.857 and 0.850; grow from cores 0.963 and
   0.872. Tray 1's soil was lighter that day (cutoff -0.01), and its plants lost edges.

**Findings.** Moving the cutoff with the soil prevents soil being counted on pale or greening
soil, but on production it makes plant area follow soil moisture, a wobble of up to about 25% at
the leaf edges. The 0.115 gap is wider than production needs: there grow from cores never took
in soil with the soil peak 0.07 below its cutoff.

*Figure.* `docs/figures/24.7/dev-grow-vs-rule-g.jpg`: the 9 development trays, frame 0
uncompressed, left of each pair grow from cores, right rule G (magenta), with its cutoff.
*Raw data.* `data/results/24.7-dev.csv`, `24.7-prod.csv`; `code/ruleg.py`, `check_dev.py`,
`check_prod_crops.py`.

### 24.8 Grow with soil floor (method written 2026-11-05, before the run)

**Label: development check.** In 24.7, rule G (cutoff = soil peak + 0.115) kept greenish soil out
on the development rig, but on production its cutoff moved with the soil from day to day (soil
peak -0.185 to -0.105, likely watering), and where the soil was lighter it read 13 to 26% below
grow from cores, trimming leaf edges. On production, grow from cores (-0.045) never took in soil
where the soil peak was as close as 0.07 below that cutoff; on the development rig it did where the
gap was 0.01 to 0.03. Both numbers were seen before this rule was set, so it is chosen, not blind.

**Rule H, grow with soil floor.** As rule G (tag area by corners and white backup, soil peak,
cores, growing, 24.7), with the low cutoff = the higher of -0.045 and (soil peak + 0.07). Warning
"soil looks green" when the cutoff reaches 0.1, the cores' cutoff (changed from 24.7's 0.05,
which warned on trays whose areas looked right).

**Checks.** The three of 24.7, unchanged: production (24.3 windows, every 4th photo, trays 1 to
7), the #355 development frames (9 trays, 3 frames, 7 settings), and Aaron's 15 outlines.
Expected: on production, rule H equal to grow from cores on nearly every tray; on development,
no whole soil cells and no jumps between settings; on the outlines, as grow from cores.

**Limits (as planned).** As 24.7; the 0.07 and the warning level are choices made after seeing
the data of these same checks.

#### 24.8 results (2026-11-05)

1. *Production:* on 20 of 21 tray-days the cutoff stayed at -0.045 and rule H equals grow from cores
   (area ratio 1.000); tray 7 on 29 October (soil peak -0.115 to -0.105) 0.981. No warnings; the tag
   found in every reading.
2. *Development:* no whole soil cells counted on the greenish trays (rule H 5 to 25% of grow from
   cores there), and 1.02 to 1.31 times rule G's area, keeping more of the leaf edges. Against the
   uncompressed frame rule H is within 1% on every tray but one: tray 80, the greenest soil (peak
   -0.015, cutoff 0.055), jumps by up to 30% between settings. No warning showed at the level of
   0.1.
3. *Aaron's outlines:* rule H 0.963 (0.837 to 1.226), IoU 0.872 and 0.878, the same as grow from
   cores (the cutoff was -0.045 on all three trays).

**Findings.** Rule H keeps grow from cores' numbers on production's soil and keeps greening soil
out on the development rig. On the greenest soil (tray 80) its cutoff lies inside the soil's
spread of colours and soil pixels flicker in and out. The warning level of 0.1 is too high to flag
that.

**A warning level proposed from these data (a decision, not a measurement):** "soil looks green"
when the soil peak is -0.04 or higher. That flags the five greenish development trays (-0.035 to
+0.005) and none of production's (-0.185 to -0.105) or the development potato trays (-0.095 to
-0.045).

*Raw data.* `data/results/24.8-dev.csv`, `24.8-prod.csv`; `code/check_dev_h.py`,
`check_prod_crops_h.py`.

## 25. Memory of the Randomize page on the development rig (issue #343, method written 2026-11-04, before the run)

*Development check.* Question: does the Randomize page keep the app within the memory target
set for #348 (Aaron, 2026-11-02): the app's total memory, the main process plus the camera
process, at most 2.5 GiB at its peak, with no swap use, so it fits a 4 GB Pi 5? After #348 the
development rig measured 0.5 GiB between photos and 1.30 to 1.67 GiB at the peak (PR #353).

*What the page does.* Suggest layout reads the newest experiment still: its tags (already found
by the tray reader, so not searched again) and a quarter-size copy (about 2288 x 1736 px, about
12 MB) for the blue tray finder. Check layout takes one full-size still (about 190 MB as an
array, plus the camera process's buffers), then reads it the same way, and draws a 1600 px
overlay when the page asks for it.

*Method.* Rig npec-rig-01, branch 343-randomize-trays at 659309f, experiment "development 002"
running, a scheduled photo once a minute, read for trays after it is taken. The #348 logger
(`experiments/348-app-memory/log.sh`) runs on the rig for at most 30 minutes, writing once a
second the main process's and the camera process's resident memory (RSS) and peaks (HWM) and the
system's available memory. During it, through the page's API: 3 Suggests and 3 Checks, spaced
out, then 1 Suggest and 1 Check started within 5 s after a scheduled photo, while it is being
read, and each Check's overlay fetched. Swap use is read before and after (`free -m`). Result:
the highest main plus camera RSS over the run, and when it happened. One run, no repeats: this
answers whether the page breaks the target, not the spread of the peak.

*Limits.* The rig has 8 GB, not 4 GB, so this measures the app's own use, not how a 4 GB Pi 5
behaves under it. The tags of the newest still are taken as already found; a still not yet read
by the tray reader would add a full-size tag search (about 1.1 GiB, #348) to a Suggest.

### 25.1 Result (2026-11-04)

*Development check*, one run, 13:57:46 to 14:03:40 UTC (345 one-second samples). Raw data and
the actions' times: `experiments/343-randomize/`.

| What | Value |
|---|---|
| Highest main plus camera RSS, sampled | 2,084 MiB (2.04 GiB): main 1,989, camera 95, at 14:03:21, the end of the Check started while the 14:02:45 scheduled photo was read |
| Next highest | 2,066 MiB at 14:01:25 and 2,048 MiB at 14:00:18, each the end of a Check |
| Median main plus camera RSS over the run | 1,012 MiB |
| Lowest available memory | 4,828 MiB of 8,062 |
| Swap used | 3 MiB before and after: none added |
| Scheduled photos | one each minute, none missed |
| Time of one Check, press to answer | about 25 to 30 s |

The peaks are each Check's search of its new photo for tags, made once at full size (about
1.1 GiB, #348): the photo is new, so its tags are not yet known. It runs in the shared full-size
slot, so the Check started during the scheduled photo's reading waited for it rather than adding to
it. Suggest, reading tags already found and a quarter-size copy, made no peak of its own.

*What it shows.* The page stays within the 2.5 GiB target with about 0.45 GiB to spare, and uses no
swap. *What it does not cover.* One run on an 8 GB Pi, so the spread of the peak and the
behaviour of a 4 GB Pi 5 are not measured. A per-second sample can miss a peak shorter than a
second: the main process's own peak (VmHWM) rose from 1,478 to 2,048 MiB in the run, 59 MiB above
its highest sample, so the true peak was at most about 2,143 MiB (2.09 GiB) with the camera's 95,
still within the target.

### 25.2 Idle level, cost of each action, and a Check after the memory review (2026-11-04)

*Development check*, npec-rig-01, experiment "development 002" running (a scheduled photo a
minute, at about second 45, read for trays after it). Same logger as 25.1. Raw data and each
action's times: `experiments/343-randomize/`. Done in two parts: commit 9d281f4 (the code of
25.1 plus memory handed back after a Check's camera frame), then commit 4b97d1f, which searches a
Check's tags on the frame just taken (its grey copy, in the full-size slot, as #348's tag search
does) instead of decoding its saved JPEG again, and hands memory back after Suggest and Check.
That change came from a profile on the controller: decoding a 64MP JPEG at full size added about
607 MB, the largest step of a Check (one run per step, not on a rig).

*Idle level, 9d281f4, 12 minutes, no page use.* Main process between photos 196 to 201 MiB, camera
process about 91. During each scheduled photo's tray reading, main 1,075 to 1,243 MiB for 18 to 20
s, a third of every minute, with or without the page. So the median of 1,012 MiB in 25.1, a run
with page use every 15 to 40 s, is not a raised resting level.

*Each action, main RSS, 9d281f4* (each at second 15, at least 3 minutes apart):

| Action | Rise of main | Main plus camera peak | After it |
|---|---|---|---|
| Suggest (3) | +78 to +89 MiB, under 1 s | 372 to 383 | held until the next tray reading |
| Check (3) | +903 to +908 MiB, 20 s | 1,636 to 1,822 | main held at about 1,020 MiB until the next scheduled photo |
| Overlay (3) | +79 to +80 MiB | 379 to 381 | held until the next tray reading |
| Check started 3 s after a scheduled photo | main 1,203 to 1,209 | 1,299 | |

*Check, 4b97d1f* (3 at second 15, one 2 s after a scheduled photo):

| Check | Main peak | Main plus camera peak | After it |
|---|---|---|---|
| 15:11:15 | 1,345 MiB | 1,436 | main back to about 200 MiB as it ended |
| 15:14:15 | 1,352 | 1,443 | the same |
| 15:17:15 | 1,353 | 1,444 | the same |
| 15:20:47, during a scheduled photo | 1,495 | 1,586 | back within 1 s |

Swap: 3 MiB used before and after both parts, none added. No scheduled photo missed. A Check takes
about 22 s (35 s when it waits for a tray reading).

*What it shows.* Against the 2.5 GiB target of #348, a Check now peaks at 1.44 GiB for main plus
camera (1.59 GiB when it meets a scheduled photo's reading), against 1.64 to 1.82 GiB before, and
the memory is handed back as soon as it ends instead of about 1 GiB being held until the next
scheduled photo. *What it does not show.* The main process alone peaks higher than before (1.35
against 1.11 GiB); the cause is not established (most likely memory freed after the photo is taken
and not yet handed back when the search starts). Each case was run three times at most, on an 8 GB
Pi; the spread and a 4 GB Pi 5 are not measured. Savings in the shared photo code (decoding and
saving with OpenCV, passing the frame by shared memory) are in #355.

## 26. JPEG quality and the measured numbers (issue #355, method written 2026-11-05, before the run)

*Development check.* Question: does the JPEG quality the rig saves its stills at move the numbers
it reports, the tag corners (from which scale and calibration come) and the plant areas from the
green threshold, and by how much against the validation bands (±1.2% to ±1.7% at the 95th
percentile, section 18)? Asked by Aaron, 2026-11-05.

*What the app does now.* `camera.array_to_jpeg` saves every still with Pillow's defaults, because
no quality is passed: quality 75 with 4:2:0 chroma subsampling (colour stored at half the
resolution both ways, brightness at full). This is a library default, not a measured choice.

*Method.* Rig npec-rig-01, main at dc57c51, plants on the table under the experiment "development
002". The app is stopped for a few minutes (Aaron's approval, 2026-11-05), and a script opens the
camera the way the app does (`CameraManager` with the saved exposure, gain, white balance and
lens position, lens driven the app's one way) and takes 3 full-size stills in a row, each kept
as the uncompressed array (`.npy`, about 190 MB). The app is then started again. Each array is
encoded with Pillow at 5 settings, each with a descriptive name:

| Name | Quality | Colour resolution |
|---|---|---|
| A, uncompressed | none | full |
| B, today (75, half colour) | 75 | 4:2:0 |
| C, 85 half colour | 85 | 4:2:0 |
| D, 95 half colour | 95 | 4:2:0 |
| E, 95 full colour | 95 | 4:4:4 |

B is checked to give the same bytes as `array_to_jpeg`. Each JPEG is written to a file and read
back with `images.decode_full`, the app's own decoder. For each still and setting: tags with
`tags.detect_tags`, and plants with the app's segmenter (green threshold 0.1) and
`segmentation.measure_trays`. The trays are found once, from still 1 at setting B with the app's
finder (`find_outlines`, `name_trays`), and the same outlines are used for every still and
setting, so only the pixels change. The calibration is the one the experiment's newest still was
read with. Results, each against A of the same still: the movement of every tag corner (px), the
change in each tag's side length (%, which is what scale is built from), and the change in each
tray's plant area (% and mm²). The file size of each setting. As a yardstick, the same
differences between the 3 uncompressed stills, which is the camera's own change from one photo
to the next.

*Limits.* One rig, one camera, one lighting, one table, 3 stills taken within about a minute: it
measures the effect of the encoding only, not of other light or plant sizes beyond those on the
table. The green threshold 0.1 is the app's segmenter today and is known to miss leaf area
(#352); a different colour rule may respond to JPEG colour differently. Plant height and the
camera's noise between days are not covered.

### 26.1 Result (2026-11-05)

*Run.* The app was stopped at 12:29:04 UTC and running again at 12:29:19 (15 s; no scheduled
photo of "development 002" fell in it). Three stills, 12:29:06, 12:29:10 and 12:29:15 UTC, lens
6.15 (focus locked), auto exposure on as saved (3689, 3793 and 3793 µs, gain 1.0). Calibration
`20261103T115701405213`. The finder outlined 9 trays (tags 76 to 81 and 85 to 87); their plants
range from 1050 to 29,300 mm². Setting B gave the same bytes as `array_to_jpeg`. After the first
results three settings were added, all at full colour, to tell quality and colour resolution
apart (not in the method as written): F 75, G 85 and H 90 full colour.

Summary over the 3 stills, each setting against the uncompressed array of the same still
(27 tray readings each). Corner figures leave out tag 79, see below.

| Setting | File MB | Tag side, largest change | Tray area, mean change | Tray area, largest change | Small plants (< 3000 mm², 4 trays), mean change |
|---|---|---|---|---|---|
| B today (75, half colour) | 5.9 | 0.07% | -1.37% | 4.26% | -2.58% |
| C 85 half colour | 8.5 | 0.12% | -0.97% | 2.99% | -1.80% |
| D 95 half colour | 16.8 | 0.03% | -0.72% | 2.30% | -1.38% |
| F 75 full colour | 7.4 | 0.13% | -0.56% | 2.25% | -0.98% |
| G 85 full colour | 10.7 | 0.11% | -0.36% | 1.08% | -0.61% |
| H 90 full colour | 14.0 | 0.12% | -0.37% | 1.07% | -0.63% |
| E 95 full colour | 21.4 | 0.12% | -0.31% | 0.94% | -0.54% |
| Yardstick: uncompressed stills 1 and 2 against still 0 | | 0.39% | -1.17% | 3.77% | -2.06% |

*Plant area.* Every JPEG setting reads less plant than the uncompressed still, on almost every
tray (the one exception, tray 87, changes by under 0.2%). Today's setting reads 1.4% less on
average and 2.6% less on the small plants, more than the validation bands (±1.2% to ±1.7%). The
loss comes mostly from the colour resolution, not the quality number: at quality 75, full colour
halves it (B -1.37% to F -0.56%), while raising the quality to 95 at half colour does less (D
-0.72%). Above 85 at full colour, little more is gained (G -0.36%, E -0.31%). The figure shows
why on one small plant: at half colour the soil's colour is spread over the leaf's edge, and the
green threshold loses a rim 1 to 2 px wide around each leaf; at full colour the losses and gains
are fewer and nearly balance. A small plant has more edge for its area, so it loses a larger
share.

![Tray 77, still 0: photo (top) and plant mask (bottom) uncompressed (left), today's setting
(middle) and 95 full colour (right). Red: plant pixels the JPEG loses, blue: pixels it gains,
against the uncompressed still.](figures/26/crop-tray77.png)

*The yardstick.* Between two uncompressed stills taken 4 to 9 s apart, the areas change by as
much as today's JPEG loss (mean -1.17%), but the two differ in kind. The change between stills
went one way for one pair (still 1, -1.67%) and less for the other (still 2, -0.68%); it is the
camera's change from one photo to the next (auto exposure was on, section 4), and averages out over
a series of photos. The JPEG loss has the same sign on every still and every tray: it is a
bias, and a time series of one plant keeps it (the goal is area over time, #352).

*Tags.* All corner positions moved by 0.2 px at the median. The largest change in a tag's side
length, which is what scale is made from, is 0.13% (0.26% in area), at every setting: well inside
the bands, so the quality makes no difference for calibration and scale. Tag 79 moved by up to
13 px between settings, and by up to 15 px between two uncompressed stills: it lies in the tray
with the largest plant and is probably partly covered by a leaf, so it is left out of the corner
figures. Tag 452 (a calibration tag) is found in some versions and not in others, at every
setting including today's.

*Not covered.* One table, one light, one rig, 3 stills within 9 s, the green threshold 0.1 only.
How much of the 1.4% shows in the app's numbers also depends on the colour rule chosen in #352.
The added settings F, G and H were chosen after the first results were seen. Raw data on
npec-rig-01 in `~/jpegq-355/run-20261105T122904Z/` (3 arrays of 190 MB, the JPEGs); results and
scripts in `experiments/355-jpeg-quality/`.

*Not decided here.* Changing the quality of the saved photos changes every photo file and its
size (today's 5.9 MB a still is about 8.5 GB a day at one photo a minute; G 85 full colour would
be about 15.4 GB a day). It needs Aaron's decision (#355).

## 27. Cells placed from the tray's outline and tag (issue #364, method written 2026-11-06, before the run)

**Label: development check.** Whether the cells the rig places in each tray (`tray_placement.place_cells`)
lie where the tray's real cell openings (4 x 5) and pots (2 x 2) are, so that the area per cell
(`segmentation.measure_cells`) is counted inside the right cell.

### 27.1 The 2 x 2 tray's cells (Aaron, 2026-11-06)

Measured on one 2 x 2 tray by Aaron. The number of readings of the walls and divisions was not
recorded.

| What | Value | Instrument |
|---|---|---|
| Cell hole, both directions | 106 mm (two cells, several readings each; first given as 107 mm, corrected) | tape measure |
| Outer wall, long edges (east and west, tray in portrait) | 20 mm | tape measure |
| Outer wall, short edges (north and south) | 40 mm | tape measure |
| Division between the cells, along the long side | 58.5 mm | tape measure |
| Division between the cells, across the short side | 32 mm | tape measure |
| Pot rim, the part seen from above | 108.83, 108.86, 108.85, 109.18 mm (mean 108.93, range 0.35) | callipers |
| Outside size | the same as the 4 x 5 tray, 305 x 366 mm (statement by Aaron) | |

- Added up, the walls, holes and divisions give 284 mm across and 350.5 mm along, 21 and 15.5 mm
  short of the outside size: about 10 mm more lip each way than the 4 x 5 tray's (reference/trays.md).
  Not explained.
- **A decision, not a measurement:** the grid is taken to be centred in the tray, as on the 4 x 5.
  Then the cell centres lie 16 + 53 = 69.0 mm east and west and 29.25 + 53 = 82.25 mm north and
  south of the tray's centre, whatever the lip is.
- The rig places the pot rim (108.93 mm), not the hole, as the cell: it is what the camera sees.
- **Naming (Aaron, 2026-11-06):** 2 x 2 tags lie at whatever angle the researcher glued them. A1 is
  the pot at the photo's south-west in the tray's first photo of the experiment; after that A1
  keeps its bearing from the tag, so the names follow the tray when it is turned.
- The 4 x 5 cells are those of reference/trays.md: openings 59.5 mm (callipers), centres 69.7 mm
  apart (derived), A1 in the corner nearest the tag.

### 27.2 Method (written before the run)

1. *Photos.* Development: the newest still of experiment 3 ("development 002"), nine 2 x 2 trays,
   read by the app at 201b79c. Production: the newest still of the running experiment, 4 x 5 trays,
   copied read-only from `ac-testing` with its calibration; its cells placed on the controller with
   the same code. Nothing is written on either rig.
2. *Placement error per tray.* The tray's whole cell grid (as placed) is shifted east-west and
   north-south over -15 to +15 mm in 1 mm steps. At each shift: the fraction of tray-blue pixels
   (`tray_placement.BLUE_HUE`, `BLUE_SAT_MIN`, `BLUE_VALUE_MIN`) inside the cells' squares, and the
   fraction on the walls between them (inside the tray outline, outside every square). The score is
   wall fraction minus cell fraction. The shift with the highest score is the tray's placement
   error, east and north in mm at the calibration's scale. Plants cover cells and walls alike; they
   lower the score but are not expected to move its peak much.
3. *Expected.* Shifts within a few mm. **Pass (a decision, not a measurement):** every tray's shift
   less than half the space between neighbouring cells, so no cell reaches its neighbour's opening:
   5 mm for 4 x 5 (walls 10.2 mm), 14 mm east-west and 27 mm north-south for 2 x 2 (gaps between
   pots 29 and 55.5 mm).
4. *Figure.* Each tray's placed cells drawn on the photo, with the best shift.

**Limits (as planned).** A turn of the grid is not tested, only a shift. One still per rig, so how
the error changes from photo to photo is not measured. A pot or opening covered by leaves adds
nothing to the score. The 2 x 2 walls and divisions were measured on one tray with a tape measure.

### 27.3 Method B, the lit top rim (written 2026-11-06 after the first results of 27.2, before this run)

On production's still the cells hold blue mats (protocol, Aaron 2026-11-05), so the openings are
as blue as the walls and 27.2's score has nothing to find. Method B is 27.2 with one change: only
the lit top rim of the plastic counts as tray-blue, by the tray finder's own rule
(`tray_placement._blue_rim`: blue brighter than 0.65 times the 75th percentile of blue
brightness, then a 3 x 3 opening). Nothing in it is set from 27.2's results. Run on both stills.

### 27.4 Results (2026-11-06)

Stills: development `experiments/2026-11-03_56cba866/stills/2026-11-06/102745_528547` (10:27:45
UTC, nine 2 x 2 trays, cells as read by the app at 201b79c); production
`experiments/2026-10-22_df206967/stills/2026-11-06/102953_636789` (10:29:53 UTC, twelve 4 x 5
trays, its tags from rig.db read-only, cells placed on the controller with calibration twin
20261026T153214381640, the one the app reads its areas with).

1. *Inspection (Aaron, 2026-11-06, by eye on the figures below).* On both rigs the placed cells lie
   well centred on the real pots (2 x 2) and openings (4 x 5), and every cell's name is right: A1
   on the tag's corner of a 4 x 5 tray, the names running as `reference/trays.md` says. This is
   the result of 27, a judgement by eye, not a measurement in mm.
2. *Methods A and B rejected.* Their best shifts were drawn on the first figures as a second set
   of cells moved by that shift. On the 4 x 5 trays the moved cells were off the openings where
   the placed cells were on them (Aaron): the shifts are not the placement error. On production
   they reached the search edge (±15 mm) on 6 of 12 trays with method A and 7 with method B, and
   their scores were low (0.02 to 0.49) against 0.56 to 0.81 on development: where cells hold
   blue mats or sheets, the blue walls do not stand out from the cells. On the 2 x 2 trays both
   methods gave shifts within 6 mm east-west and 4 mm north-south, growing toward the photo's east
   and west edges; with the method shown wrong on 4 x 5 trays, these numbers are not relied on
   either. Their CSVs are kept as the record of what was tried.
3. *Live on the development rig (Aaron, 2026-11-06).* The Gallery shows each tray's area per cell;
   plants are generally well found.

*Figures.* `docs/figures/27.4/dev-cells-placed.jpg` and `prod-cells-placed.jpg`: each tray's
cells as placed (magenta) with their names; made by `experiments/364-cells/code/placement_shift.py
STILL TRAYS OUT rim`, scaled to 1/8 of the photo. The first figures, with the shifted cells drawn
as well, were replaced before this section was finished (cyan, hard to see on the blue trays).
*Raw data.* `experiments/364-cells/data/` (27.2-*-blue.csv and 27.3-*-rim.csv: the rejected
shifts; the cells of both stills as JSON). The stills stay in their experiment folders on the rigs.

**Findings.** Cells placed from the tray outline and tag land on the real pots and openings and are
named right, on one still of each rig, judged by eye. Neither blue-score method measures the
placement error in mm.

**Limits of the evidence.** A judgement by eye on two stills at 1/8 scale, not a distance in mm:
an offset of a few mm cannot be seen at that scale. A turn of the grid and the change from photo
to photo are not tested. The 2 x 2 walls and divisions were measured on one tray with a tape
measure. A measured placement error needs a method that finds the walls under mats and sheets.

## 28. Wall fringe in the cells: empty cells and plant areas (issue #375, 2026-11-07)

**Label: development check.** Whether the few plant pixels the green threshold finds along a cell's
walls make an empty cell read "plant", and how much they add to a real plant's area. The method
below was written after the run, not before it: the work began as an open search for a rule
(Aaron, 2026-11-07), and the plant area check (28.3) was chosen after the rule results were seen.

### 28.1 Data

Read-only copies from both rigs; nothing was written on either. Production experiment 18 (potato,
days 0 to 15, 22 October to 6 November, 29 stills, twelve 4 x 5 trays, 228 cells) and development
experiments 2 and 3 (the same nine 2 x 2 trays, days 0 to 7, 30 October to 6 November, 17 stills,
36 pots). One still near noon local time each day, two more a day on days 3 to 8, and two late
stills on 6 November. Cells were placed again on the controller with the app's own code
(`tray_placement.place_cells`, `segmentation.measure_cells`, green threshold ExG 0.1): on the 528
cells the rig had stored, the corners matched exactly and the plant pixels in 527 (one differed by
3 of 63135 px). 7220 cell pictures in all.

Each cell was labelled "plant" or "empty" by eye from the colour pictures, not from any mask or
rule, with the day its plant was first seen. Production: 120 plant cells (112 of them already
seen on day 0, the grow had started before the first still), 108 empty. Development: 64 plant
rows (32 pots, planted as small plants), 8 empty. **No empty cell held soil**: the empty cells are
bare plastic cells (13), cells with test objects (95: green squares, paper, plastic plants, tag
sheets) and open tray grid (8).

### 28.2 Empty cells, and five rules tried

Any plant pixel makes a cell read "plant" now. Empty cell pictures that read "plant": 34% of bare
cells, 29% of test-object cells, 29% of open grid. A fixed minimum of 100 mm2 per cell (the tray
minimum) brings these to 10%, 13% and 9%, but production seedlings stay under 100 mm2 until about
day 14, so it also drops 100% of them on days 0 to 13.

**The fringe is the blue tray plastic.** Of the green pieces on empty cells, most have more blue
than green (median blue / green 1.23); seedling pieces have less (median 0.75), with no seedling
piece on the tuning trays above 1.0 (`docs/figures/28/pieces-blue-green.png`). Their shapes do not
differ (median long / short axis 1.5 for both).

Five rules were each tuned on production trays 1 to 6 and scored on production trays 7 to 12 and
all of development (production trays 1 to 6 held no empty cell, so false "plant" readings could
not be tuned against). Results on the scoring set, percent of pictures:

| Rule | Bare cells read plant | Open grid read plant | Production seedlings found, days 0 to 2 | Development plants found, days 7 to 13 |
|---|---|---|---|---|
| Now, any plant pixel | 34 | 29 | 83 | 98 |
| 100 mm2 minimum | 10 | 9 | 0 | 97 |
| Drop pieces with blue at least green | 12 | 19 | 83 | 100 |
| A solid piece in the middle half of the cell | 10 | 1.5 | 83 (72 plant, 11 possible) | 88 (73 plant) |
| Blue dropped, then green in the middle is plant, at the wall only "possible" | 12 | 9 | 83 | 100 (86 plant) |
| The other cells in the same still as reference | 12 | 12 | 94 | 2 |
| Green that stays and grows over the cell's earlier stills | 17 | 21 | 83, all only "possible" | 100 (88 plant) |

Most "plant" readings left on empty cells under the better rules are real green things (49 of 57
for the blue rule: green squares, paper, a neighbour's leaves). 17% of production seedlings on
days 0 to 2 have no pixel in the mask at all, which no rule on the mask can find. The wall fringe
stays at the same wall from still to still, so persistence does not separate it, and it does not
repeat in the same pixels of a cell, so a cell's own fringe map does not either.
`docs/figures/28/empty-cell-fringe.png`: an empty production cell on day 2, the fringe (magenta) on the
blue plastic at the wall.

### 28.3 What the fringe adds to a real plant's area

For every picture of a plant cell after its plant was first seen (3792), the area of the pieces
inside the cell opening with blue at least green, against all its green pieces
(`experiments/375-cell-floor/code/blue_share.py`):

| Rig, days | Pictures | Median plant area (mm2) | Pictures with any blue piece | Blue area, 90th percentile (mm2) |
|---|---|---|---|---|
| Production, 0 to 2 | 247 | 2.1 | 0.8% | 0.00 |
| Production, 3 to 6 | 1368 | 4.9 | 0.8% | 0.00 |
| Production, 7 to 13 | 1279 | 10.6 | 0.7% | 0.00 |
| Production, 14 and 15 (blue mats) | 358 | 54.5 | 11% | 0.04 |
| Development, 0 to 13 | 540 | 302 to 465 | 15 to 19% | 0.08 to 0.11 |

9 pictures have more than 5% of their area blue, all of one production cell (tray 2, B3, days 2
to 6), whose seedling the mask hardly found (under 1 mm2).

**Findings.** The fringe makes about a third of empty cells read "plant", but adds at most about
0.1 mm2 (90th percentile) to a cell that holds a plant. Since researchers report plants, not empty
cells, no rule is added (Aaron, 2026-11-07). If one is needed later, dropping pieces with blue at
least green is the simplest: one condition, no size, and unchanged by brightness.

**Limits of the evidence.** No cell held soil without a plant, so an empty soil cell is not
tested. A blue piece joined to a leaf is merged with it and not counted in 28.3. One grow per rig,
with a drop in exposure on production day 4 (about 5200 to 4400 us) and dimmer stills on
6 November. The labels are one reading by eye, none marked unclear. The scoring set holds few
production seedlings (18 pictures on days 0 to 2).

*Raw data.* `experiments/375-cell-floor/` (`code/`: the dataset, rule and scoring scripts;
`data/`: labels, the picture index and per-piece table compressed, each rule's verdicts, the
table of 28.3). The 3.2 GB of cell pictures and contact sheets stayed in `~/scratch`, which is not
kept; `code/process.py` builds them again from the stills, which stay in their experiment folders
on the rigs.

## 29. Light ramps: which photos to leave out (issue #382, 2026-11-07)

**Label: development check.** Which photos to leave out because of the light, now that the light
norm of 17.8 has failed on a running experiment. Sections 29.1 and 29.2 were an open comparison of
rules; their method was written after the run, not before it. Section 29.3 is written before its
run.

**Principles (Aaron, 2026-11-07).** The rig does not judge lamps or light drift; the chamber has
its own systems for that. Light matters only where it makes photos unreliable, which is while the
light ramps up or down and while it is off. No fixed thresholds: a limit comes from the
experiment's own data or from the camera, since ramps may last from 0 minutes to hours. Leaving out
a few dozen photos a day costs little; a rule that fails on the next experiment costs more.

### 29.1 Why the norm failed

Production experiment 18 flagged every lit photo as "light off norm" from 5 November 19:29 UTC
(1,244 daytime photos by 7 November). The lamps did not change. A read-only check of 284 photos
(issue #382, comment of 2026-11-06) divided the linear green of two surfaces nothing covers, the
white table strip and the back wall, by the exposure E (exposure_us x analogue_gain). If the light
is constant this ratio is constant whatever the auto-exposure does. From 22 October to 6 November E
fell 22% (5248 to 4105) while the ratio stayed within 0.97 to 1.02 on the strip and 1.00 to 1.05 on
the wall; the evening dimming gave 0.62, so the ratio does see real light changes. The camera meters
the whole scene: trays moved and white tag sheets added (25 to 26 October, -12.5%), and slower
changes, shortened the exposure with the lamps unchanged.

### 29.2 Rules compared

**Data.** Production experiment 18, 22 October to 7 November (22,965 photos, one a minute; light
program: a 30 minute ramp down from 00:00 UTC, dark until 08:00, a 30 minute ramp up; an hour
earlier before the clock change of 25 October). Development experiment 3, 3 to 7 November (5,459
photos, the same program). Photos were copied read-only to the controller (production, 4,982
photos: all within 75 minutes of a dark photo and every 5th otherwise) or read on the development
rig itself at low priority (all 3,690 lit photos).

**Reference.** A photo is a *ramp photo* when it is lit (E under 200,000), within 40 minutes of a
dark photo, and its whole-frame light (mean linear green / E) is more than 10% off the median of the
same ratio over the 12 hours around it. Within 12 hours the scene barely changes, so this follows
the light. The 40 minutes and 10% are for scoring only and are in no rule. Lit photos more than 40
minutes from a dark one and more than 10% off are *daytime dips*; the two on development that were
looked at were a person with a laptop and a phone held in front of the camera.

**Corner tags.** The corner tags' white cells were tried as a light reference (figure 29.2). On
production they are at the clipping point (green 237 to 248 of 255, 45 to 78% of pixels at 250 or
more before 26 October), so their ratio followed the scene: white +13%, black cells -11%, while the
strip stayed within 2.5%. On development they are not clipped and stayed within 1.5%, but its scene
and exposure did not change. On both rigs the tags fell with the light during the 00:00 ramp,
exactly as the whole frame did.

![Light readings in daytime photos on both rigs, and the 5 November dimming](figures/29/29.2-corner-tags.png)

*Figure 29.2. Top: production, daytime photos, each reading divided by E and set to 1.00 on
22 October; the strip and wall stay flat, the tag white and black follow the exposure (black
line). Middle: development, tag white flat, tag black too dark to read. Bottom: the 5 November
dimming, tag white and whole frame fall together on both rigs. Made by
`experiments/382-light-ramps/code/plot.py`, copied 2026-11-07 from
`~/scratch/382-light-norm/corner_tag_check.png`.*

**Results.** Daytime photos are counted on all lit photos more than 40 minutes from a dark one.

| Rule | How it decides | Production: ramp photos missed (of 783), below light 0.70 | Production: daytime photos flagged | Development: ramp photos missed (of 179) | Development: daytime photos flagged |
|---|---|---|---|---|---|
| Current (17.8) | E off a first-day norm | 197, 22 | 1,244 of 14,455 | 7, 0 | 2 of 3,414 |
| A | tag white / E under 0.85 of day 1 | 127, 0 | 0 | 14, 0 | 0 |
| B5 | E rising or falling in 5 photos in a row | 18, 6 | 0 | 0 | 0 |
| C35 | within 35 minutes of a dark photo | 6, 0 | 0 | 0 | 0 |
| N | E strictly between the photo before and after | 31, 17 | 55 | 0 | 8 |
| **N-pad** | N, plus one photo either side | **7, 1** | **135 (9 a day median, 25 most)** | **0** | **21 (6 a day, 9 most)** |
| N-any | E differs from either neighbour | 3, 1 | 465 (25 a day, 91 most) | 0 | 196 |

A, B5 and C35 carry fixed values (0.85, 5 photos, 35 minutes) and were dropped (Aaron,
2026-11-07). B5 missed the start of the 29 October ramp because the auto-exposure stepped back once
(19,554 then 21,036 us). N-pad was chosen for ramps. Its one deep miss is 3 November 08:18 (light
0.62), where the exposure held at 7,015 for three photos mid-ramp; its other six misses are at
08:30 to 08:41 with normal exposure and look like people at the table.

**Lights off** still needs a rule: N-pad does not flag a flat run of dark photos. The current rule
uses E of 200,000 or more, a fixed value (17.7). The camera does not report the level its
auto-exposure stops at: the sensor reports up to 122,582,952 us and gain 64, the tuning file
(`arducam_64mp.json`, "normal" mode) up to 66,666 us and gain 8, and on both rigs the auto-exposure
stopped in the dark at 66,465 us and analogue gain 4.0. So a saved maximum would not find the dark
photos. Instead each photo now records the camera's own auto-exposure state (libcamera `AeState`:
idle, searching or converged), to be checked in 29.3.

**Limits of the evidence.** One light program, the same on both rigs, with every ramp ending in
darkness; a dimming that stops at a lower level was not seen. Photos one a minute: a ramp shorter
than the gap between photos cannot be seen by N-pad. The reference light level is itself a rule
(12-hour median, 10%), checked by eye only on development's two daytime dips. Production daytime
photos were measured one in five.

*Raw data.* `experiments/382-light-ramps/` (`code/`, `data/`, `README.md`).

### 29.3 Does the camera's auto-exposure state mark the dark and the ramps? (method written 2026-11-07, before the run)

**Question.** Does `AeState`, saved with each photo, read "searching" for photos taken in the dark
and during ramps, and "converged" for photos in steady light? A photo is taken by switching the
camera to its full-size mode, so the state may describe the frame just after that switch, not the
light.

**Method.** Branch `382-light-norm` on the development rig (`npec-rig-01`) with the hardware label,
experiment 3 running, one photo a minute, from the update on 8 November 11:08 UTC to 9 November
09:00 UTC: about 13 hours of daytime, the 00:00 ramp down, the dark and the 08:00 to 08:30 ramp up
(09:00 to 09:30 local time), and 30 minutes after it. (First written as at least 4 hours of
daytime either side; shortened before the run, since the afternoon of 8 November gives the steady
daytime photos, Aaron, 2026-11-08.) Afterwards, read-only from `rig.db`
and the photos' JSON records: per photo E, `ae_state`, digital gain and `Lux`. Each photo is put in
one group by its E series alone: dark (E at the highest value the night reached, held), ramp (flagged
by N-pad) or steady daytime (the rest).

**What would show it works.** Every dark photo "searching"; every ramp photo flagged by N-pad
"searching" or not, either way N-pad covers it; steady daytime photos "converged", apart from a few
next to a visit or a single exposure step. **What would show it fails.** Daytime photos
mostly "searching" (the mode switch), or dark photos "converged" (the auto-exposure at its limit
counting itself settled). If it fails, lights off stays at E of 200,000, labelled a decision.

**Result (2026-11-09).** 1,312 photos of experiment 3 from 8 November 11:08 to 9 November
09:00 UTC (`experiments/382-light-ramps/data/night_result.txt`, from `code/night.py`):

| Group (from the E series alone) | Photos | Converged | Searching |
|---|---|---|---|
| Dark: E at the night's highest, 265,860, held | 450 | 0 | 450 |
| Ramp: flagged by N-pad (00:00 down, 08:00 up, and daytime steps) | 62 | 58 | 4 |
| Steady daytime | 800 | 800 | 0 |

The state marks the dark and nothing else: every dark photo searching, every steady daytime photo
converged, so the switch to the full-size mode does not leave it searching. During the ramps the
auto-exposure keeps up minute to minute and reads converged from the second minute on; only the
photos next to darkness read searching (00:28 to 00:30 and 08:01 UTC, E 182,762 to 265,444). So the state alone
does not find ramps, and N-pad is needed for them, as planned. The rule built from this:
"lights off" when the state is searching, "light changing" by N-pad, nothing else (#382).

On the branch's next update the app worked experiment 3's 8,405 photos out again on its first
photo: 2,713 lights off, 373 light changing, none of the old names; the Gallery shows them
(`~/development-snapshots/382/`).

**Limits of the evidence.** One night, one light program, one camera (the development rig's
Arducam 64MP, libcamera 0.7.2); production runs the same libcamera and was not checked. A dimming
that stops above darkness, or a dark period with some light, was not seen: whether the
auto-exposure then still reads searching is not known. Photos saved before version 24 have no
state and are judged by E of 200,000 (17.7).

### 29.4 Auto exposure off: what state does the camera report? (method written 2026-11-26, before the run; run the same day)

**Label: development check.** Issue #507.

**Question.** Section 29.3 found that the rig can tell the lights are off only from the camera's
auto-exposure state (`ae_state`, libcamera `AeState`). With Auto exposure off, exposure and gain are
set by hand. Does the camera then report "idle" (libcamera AeState 0, exposure and gain both
manual) for every photo, lit or dark? If so, the state carries no information about the light and
the rig cannot tell lights on from lights off.

**Method.** Development rig `npec-rig-01`, branch `507-lights-not-checked`, the `hardware` label
held, no experiment running. Auto exposure off, exposure and gain left at the values the page
shows. Three photos by `POST /capture` with the chamber lights on, then three with the lights off,
each set taken back to back (the question is the state the camera reports with Auto exposure off,
which does not depend on the gap between photos; method changed 2026-11-26 from "one minute apart",
before the run). The lights stay off for the three dark photos. A person switches the chamber lights off for the three dark photos and
back on afterwards. For each of the 6 photos, read `ae_state`, E (exposure_us x analogue gain) and
`Lux` from `rig.db` (read only) and from the capture's JSON record.

**What would show it works** (that is, that the state is uninformative with Auto exposure off, as
expected): "idle" in all 6 photos. **What would show it fails:** any "searching" or "converged", or a
missing state. The rig would then be able to use the state with Auto exposure off, and the
"Lights not checked" warning (29.6) would need another look.

**Result (2026-11-26, 13:03 to 13:04 UTC).** "idle" (AeState 0) in all 6 photos, lit and dark. The
expected outcome held: with Auto exposure off the state carries no information about the light.

| Photo | Taken (UTC) | Lights | ae_state | Exposure (us) | Gain | Lux |
|---|---|---|---|---|---|---|
| `130310_875658` | 13:03:10 | off | idle | 32583 | 7.88 | 0.74 |
| `130313_891827` | 13:03:13 | off | idle | 32583 | 7.88 | 0.72 |
| `130317_379841` | 13:03:17 | off | idle | 32583 | 7.88 | 0.73 |
| `130418_227849` | 13:04:18 | on | idle | 32583 | 7.88 | 1023.7 |
| `130421_110849` | 13:04:21 | on | idle | 32583 | 7.88 | 1023.7 |
| `130424_448815` | 13:04:24 | on | idle | 32583 | 7.88 | 1023.7 |

E (exposure x gain) was about 256,650 (us x gain) in all 6, the same fixed value, so nothing in the saved
state or E separates the lit photos from the dark ones. Lux, a separate reading by the camera,
does (0.7 against 1023.7).

**How the run differed from the method above.** (1) The chamber lights were already off when the
run started, so the 3 dark photos were taken first and the 3 lit ones after the lights were
switched on; the order does not matter for the question. (2) The values in the table are from the
JSON record that `POST /capture` returned for each photo; `rig.db` was not read. (3) Experiment 4
on the development rig was stopped, not running, at the time. (4) Exposure and gain were left at
what the camera had chosen in the dark (32.6 ms, gain 7.9), so the 3 lit photos are saturated
(Lux 1023.7 in all 3); this does not affect the state being read.

**Limits of the evidence.** One camera (the development rig's Arducam 64MP, libcamera 0.7.2).
Production was not checked. Six photos, one session. It shows what the camera reports, not what
every future camera or libcamera version reports; a photo with no `AeState` is still judged by its
exposure alone (29.2).

### 29.5 The first photo after a fresh camera start (method written 2026-11-26, before the run; run the same day)

**Label: development check.** Issue #507.

**Question.** After the camera is opened afresh, its auto exposure starts from default values and
may read "searching" for the first frames. Does the first photo then read "searching" with the
lights on, so that it would be wrongly left out as "lights off"?

**Background.** The scheduler takes the first photo within about 0 s to one interval (60 s in the experiments so far) of a
fresh open, depending on the slot. The check forces the short gap, the worst case, by taking a
photo straight after the restart.

**Method.** Development rig `npec-rig-01`, branch `507-lights-not-checked`, the `hardware` label
held, lights on, Auto exposure on, no experiment running. Five times: restart the `npec-rig`
service, wait until `/api/health` reports the camera open, take one photo by `POST /capture` at
once, and record the time from app start to that photo. Read `ae_state` of each photo from `rig.db`
(read only) and the capture's JSON record.

**What would show it works.** "converged" in all 5 first photos. The point is then closed with the
result recorded. **What would show it fails.** Any "searching". A fix is then agreed with Aaron
before any code: either the camera waits for "converged" before the photo, or the photo is judged by
its neighbours.

**Result (2026-11-26, 13:04 to 13:05 UTC).** "converged" (AeState 2) in all 5 first photos. None
read "searching", so no fix is needed and the point is closed (issue #507 question 2 does not
arise).

| Restart | Photo taken (UTC) | ae_state | Seconds from app start | Exposure (us) | Gain | Lux |
|---|---|---|---|---|---|---|
| 1 | 13:04:47 | converged | 3.8 | 3481 | 1.0 | 10929 |
| 2 | 13:04:59 | converged | 3.8 | 3481 | 1.0 | 10930 |
| 3 | 13:05:11 | converged | 3.8 | 3481 | 1.0 | 10929 |
| 4 | 13:05:23 | converged | 3.8 | 3481 | 1.0 | 10931 |
| 5 | 13:05:35 | converged | 3.8 | 3481 | 1.0 | 10923 |

Each photo was taken 3.8 s after the app started (the `app_up_s` of its record), the shortest gap
the check could force, so this is the worst case for the first photo.

**How the run differed from the method above.** (1) The app has no `/api/health` route that
reports the camera open. The camera counted as open when `GET /controls` answered 200, and the
photo was taken straight after that. (2) Values are from the capture's JSON record; `rig.db` was
not read. (3) Experiment 4 on the development rig was stopped, so no scheduled photo competed with
the check.

**Limits of the evidence.** Service restarts of the app only. A restart of the camera process
after a fault, and a reopen before a lens command, are not covered. One camera, libcamera 0.7.2;
production was not checked. Five photos, one session, one scene (lights on).

### 29.6 Photos taken with Auto exposure off: a decision (2026-11-26, not a measurement)

This entry is a decision by Aaron for issue #507, not a measurement. A photo taken with Auto
exposure off keeps its plant areas counted. It carries the warning "Lights not checked: auto
exposure was off" in the Gallery. The reason is that with Auto exposure off the rig has no way to
tell lit from dark (29.4 measured it: idle in all 6 photos), and leaving every such photo out would discard an
experiment's data that may be fine. The warning leaves the judgement to the person reading the
photo. Researchers are told in the operator guide ("When the rig cannot tell the lights are off").

## 30. Which pot is A1 on a 2 x 2 tray, across days (issue #385, 2026-11-07)

**Label: development check.** Whether a 2 x 2 tray's pots keep the same names in every photo of an
experiment. Building the data of section 28, the development pot names seemed to swap between some
days. The check was an open look at existing stills, so its method was written after the run.

### 30.1 Data and method

The 17 development stills of section 28.1 (experiments 2 and 3, nine 2 x 2 trays, tray tags 76 to
81 and 85 to 87, 30 October to 6 November). The stills are on the development rig; read-only copies
were checked on the controller (`~/scratch/375-cell-floor/raw/dev/`, not kept). The plants on
trays 79, 81, 85 and 87 grew much larger than is usual in the chamber (Aaron, 2026-11-07).

Each pot was identified without its name: between tray moves by matching pot pictures from photo
to photo, and across moves by marks on the tray itself (an empty pot hole on trays 86 and 87, a
sand spill on tray 81, a notch on tray 79's rim, leaf shapes on tray 80). Every outline lay
portrait in every photo, so a tray could only have turned by 0 or 180 degrees. For each tray and
day, the pot carrying each name was compared with the pot carrying it on the first day.

### 30.2 Result

Tag heading on the photo, degrees clockwise from north, at each move of the trays:

| Tray | Experiment 2 | 3 Nov 15:00 UTC | 4 Nov 15:00 UTC | Names |
|---|---|---|---|---|
| 76 | 358 | 179 | 181 | right |
| 77 | 272 | 272 | 270 | right |
| 78 | 357 | 178 | 174 | right |
| 79 | 271 | 93 | 272 | right |
| 80 | 268 | 88 | 270 | right |
| 81 | 50 | 230 | 327 | **wrong from 4 Nov 15:00** |
| 85 | 301 | 301 | 300 | right |
| 86 | 314 | 136 | 319 | right |
| 87 | 314 | 317 | 317 | right |

**One tray of nine had its names swapped**: tray 81, from 4 November 15:00 UTC to the end of the
data on 6 November (3 of 7 days). The sand spill shows the tray turned 180 degrees on 3 November,
its tag with it, and turned back on 4 November. On 4 November the tag turned only 97 degrees and its
centre moved about 16 mm on the tray: the tag lay loose. From then on each pot carried the name of
its neighbour in the same row (A1 and A2 swapped, B1 and B2 swapped), in the rig's own stored
readings as well, with no warning. Tray 79's tag also slid, about 100 mm, and came back turned
exactly 180 degrees, so its names stayed right by chance. For trays 76, 77, 78 and 85 no mark on
the tray confirmed the turns; their names rest on the tag heading changing by about 0 or 180
degrees.

![Tray 81 and tray 86, one still a day, each pot's name in magenta](figures/30/pot-names-trays-81-86.jpg)

*Tray 81 (top) and tray 86 (bottom), 30 October to 6 November, development rig. Magenta: the name
the rig gives each pot. Below it, white: the same pot as on the first day; red: a different pot.
Tray 81 is wrong from the eighth still (4 November 15:00 UTC).*

The swap was not caused by rounding near a boundary, by tag detection or by the choice of first
photo. It was caused by the tag moving on its tray.

### 30.3 What follows

Researchers are told not to move tags and will move, turn and cover them anyway. The rig does not
try to recover the right names; it marks the tray's cell names as possibly swapped from the photo
where its tag moved, for the rest of the experiment, and the researcher sorts it out (Aaron,
2026-11-07). A tag turned exactly 180 degrees in place cannot be seen from the photo; a tag lying
off the tray's centre still shows it by where the centre lies from the tag
(`tray_placement.tag_on_tray`). The cut-off for "moved" is to be measured from the tags' spread
between photos when nothing moved, not chosen.

The Randomize page now reads which way a 2 x 2 tray faces from the same cell A1 as the cell names
(`randomization.photo_layout`), instead of its own reference angle kept at the first Suggest. Its
"as first" and "turned" can no longer disagree with the cell names on the same tray.

**Limits.** Nine trays over seven days on one rig, with unusually large plants; tag movement on
trays with smaller plants may be rarer. Experiment 2's photos had no stored A1, so the names the
rig's rule would have given there are not known.

## 31. Corner tags moved inside the table edge (issue #349, written 2026-11-09)

The corner tags (IDs 450 to 499) hung over the table's outer edge on mounts bolted to the T-slot
rail, where trays collided with them. On the development rig they now lie inside the edge.
Production (`ac-testing`) keeps the edge mounts until its Round 2 experiment ends and Aaron
approves the move. Area numbers do not use the corner tags: scale comes only from the calibration
sheets (section 3). The corner tags give the table frame (the table locations), the health check
(tripwire) and the level readout.

### 31.1 The move (record, not a measurement)

- **When and where.** Development rig `npec-rig-01`, 2026-11-03 at about 09:22 UTC (10:22 Dutch
  time), by Aaron.
- **Tags.** 451, 452, 455 and 456, the same tags as before. Their centres in the first calibration
  after the move (`20261103T115701405213`, 11:57 UTC), in full-size photo pixels: 456 at (1092,
  1091), NW; 451 at (8068, 1120), NE; 452 at (8014, 5559), SE; 455 at (1107, 5554), SW.
- **Position.** East and west as on production (`hardware/Installation.md`: NE and SE 200 mm from
  the east edge, NW and SW 370 mm from the west edge); north and south just inside the edge, clear
  of the trays. Not measured further: the software takes the tags' places from the photo, not from
  millimetres (Aaron, 2026-11-10). The heights did not change (Aaron). The holders are white
  (live photo, 2026-11-09), so they can not merge into a blue tray outline or count as plant. Tag
  500 is no longer used (PLAN.md, tag table).
- **Validation after the move.** Session `20261103T115835297753` on that calibration, 3 rounds
  counted (11:58 to 12:19 UTC). Per slot, the 95th percentile of the area error is 1.03% to 2.78%,
  the median -1.75% to +1.03%. The last development validation before the move
  (`20261023T115610391971`, calibration `20261021T140121832677`) gave 1.76% to 3.78%. The two are
  not compared slot by slot, and need not be: the post-move validation is consistent by the app's
  own rule (its rounds agree), and no kept photo was read with the pre-move calibration (31.4).
- **Development photos from 09:22 to 11:57 UTC.** Read with the calibration of 2026-10-21, its
  scale and its corner baseline. A health check against that baseline means nothing after the move,
  and the table locations in that window come from the old table frame. No health check result is
  stored per photo, so these photos have none.

### 31.2 A corner tag covered at calibration (development check, 2026-11-09)

**What.** Whether a calibration whose full-size photo misses a corner tag says so. Before #397 it
was saved with no warning, and the table locations then fell back to photo halves without a word.
Since #397 (merged 2026-11-09) it is saved and its result names the tag and its corner.
**Superseded in part, 2026-11-29 (section 31.5):** since #572 such a calibration is refused and is
not saved. The text below records the check of 2026-11-09 as it was run, and is not changed.

**How.** Development rig on the #397 branch (ec51efd), experiment 3 running. Aaron covered the SE
corner tag (452), laid two calibration sheets on the bare table between the trays (no sheets were
on the trays, so experiment 3's areas were not touched), and ran calibration with "Set as current
baseline" off. One run.

**Result.**

- Without the override, the readiness check stopped the run: 3 of 4 corner tags on the preview,
  "Run calibration anyway?", as before #397.
- With the override, calibration `20261109T141142742759` was saved with corner tags 451, 455 and
  456. The page showed "Corner tag 452 cannot be seen in the SE corner of the table. Check that it
  is not missing or covered." (Aaron). The tag was named from the previous calibration's tags,
  since the override takes no preview.
- The current calibration (`20261103T115701405213`) was not replaced.

**Covers.** The override path on the real rig, with the tags in the new position. **Does not
cover.** A tag seen on the preview but covered on the full-size photo (unit tests only), and a tag
covered later, in experiment photos (the health check's job).

### 31.3 How close a tray may come to a corner tag (dropped 2026-11-10, not run)

The method of 2026-11-09 (trays pushed toward the tags 1 cm at a time until a tag is lost) was
dropped before it was run (Aaron, 2026-11-10). A tray that hides a corner tag can not give a wrong
number without a warning: at calibration the run is refused and names the hidden tag (31.5; 31.2 for the rule before #572); during an
experiment only the health check uses the photo's corner tags, and it reads FAIL naming the tag,
then OK once it is uncovered (section 14.5). Areas and table locations come from the calibration,
not from each photo's corner tags. The rule is therefore "keep trays off the corner tags", with no
distance.

### 31.4 After the move: health check, and what was not tested (development check, 2026-11-10)

**Health check.** Development rig, untouched table, all 4 corner tags uncovered, experiment 3
running. Pressed by Aaron at 13:45:47 UTC (still `2026-11-10/134547_644647`) against calibration
`20261103T115701405213`: **OK**. One run. The verdict is not stored on the rig; Aaron read it off the
page.

**Not tested, and why** (Aaron, 2026-11-10):

- **Level readout with a shim.** The readout code did not change, it uses only the tags' sizes, not
  their places in the photo, and the tags' heights did not change. Today's OK health check compares
  the 4 sizes with the calibration's.
- **The north/south line between table locations.** It moves only if the north and south tags moved
  inward by different amounts. In the post-move calibration the north tags lie at y = 1091 and 1120
  px and the south tags at 5554 and 5559 px, so the line lies midway between the two tray rows.
- **Validation before against after the move.** Experiment 3, the only experiment kept on
  development, was created at 12:20 UTC on 3 November, after the new calibration (11:57) and its
  validation (ended 12:19). No experiment photo from 09:22 to 11:57 UTC is kept (experiment 2 was
  purged on 2026-11-09). So whether the move disturbed the camera affects no kept data.
- **Tape distances of the tags.** Not needed (31.1).

**Covers.** The development rig with its tags inside the table edge. **Does not cover.** Production,
whose move is #404, after its potato experiment ends.

### 31.5 A calibration without all 4 corner tags is refused (decision, 2026-11-29, #572)

**What.** A record of a decision. No measurement was taken, so the section carries no *development
check*, *validation* or *reference comparison* label (`GLOSSARY.md`).

**Decision (Aaron, 2026-11-29).** A calibration is made on a clear table: it sets up what must not
change for the length of one or more experiments, and a corner tag hidden at that moment is a setup
mistake, as an unfocused camera would be. A calibration whose photo does not show all 4 corner
tags is therefore refused, with no way to run it anyway. A corner tag covered later, during an
experiment, is a different case and stops nothing: the health check reports it (section 14.5).

**Why the earlier rule (31.2) was dropped.** A calibration saved with 3 corner tags cannot give the
table frame, which needs exactly 4. The table locations of every photo taken on it then fell back
to photo halves, and nothing on a page said so. Areas are not affected, as they come only from the
calibration sheets (section 3). The warning of 31.2 was shown once, in the reply to the run, and
was not kept with the calibration.

**The rule, as built (PR #590, `1c4064d`).**

- The 4 corner tags are checked on the preview before the full-size photo is taken. The focus
  override skips the focus check only.
- The full-size photo is checked again. Fewer than 4 different corner tag IDs: the calibration is
  not saved, the current one stays current, and the message names the hidden tag and its corner.
  Different IDs are counted, so a spare print of one tag does not stand in for a covered one.
- A calibration already saved with fewer than 4 corner tags stays in the history and can still be
  read, but it can not be made active.

**What was checked (2026-11-29, read only).** The active calibration on production
(`d6-daylight`, created 2026-11-25 13:29 UTC) has corner tags 450, 451, 452 and 455. The active
calibration on development (created 2026-11-13 08:02 UTC) has 451, 452, 455 and 456. The only
calibration known to hold 3 corner tags is the one saved in the check of 31.2
(`20261109T141142742759`, development), which is not active. So the rule locks no rig out of its
current calibration. The tag IDs were read from each rig's `/calibration/current`.

**Tests.** Unit tests with tags placed by hand: tag 455 covered on the full-size photo (refused,
nothing saved, the corner named); 3 corner tags with the focus override (refused, no way through);
a spare print of tag 452 with tag 455 covered (refused as 3 of 4); a saved 3-tag calibration (Make
active refused) and a 4-tag one (allowed). The pages were looked at in a local render with a
synthetic camera, before and after, kept on the controller in `~/development-snapshots/572/` and
not in the repo (no result is shown in them).

**Covers.** The refusal rule and the Make active rule, in code and unit tests, and the two active
calibrations above. **Does not cover.** It was not tried on a rig. A duplicate print of a corner
tag that lies next to all 4 real tags still passes the count, and the later detection is the one
kept (`build_corner_baseline`); this was so before #572. Whether a covered corner tag on the full
photo that the preview saw is common in practice has not been counted.

## 32. How much a tag that stayed put reads differently between photos (issue #385, method written 2026-11-09, before the run)

**Label: development check.** Section 30.3: the rig is to mark a 2 x 2 tray's cell names as
possibly swapped once its tag has moved on the tray. A tag that never moved still reads a little
differently in each photo, from the corner finding and from the tray outline found in each photo.
This measures that spread, so that the cut-off for "moved" can be set above it. The cut-off itself
is not chosen here; the result goes to Aaron first.

### 32.1 Method

- **Data.** The 17 development stills of section 30.1 (experiments 2 and 3, nine 2 x 2 trays), with
  the rig's own stored readings: each tray's outline (`tray_reading.outline_px`) and each photo's
  stored tag detections. Read-only copies on the controller; nothing is read from or written to
  the rig.
- **Quantity.** For each tray and photo, `tray_placement.tag_on_tray`: where the tray's centre lies
  from the tag, in mm, along the tag's own right and up (the scale of the photo's calibration at
  the tag), and the tray's long side, in degrees from the tag's top (0 to 180). These stay the same
  when the tray is moved or turned with its tag, and change when the tag turns or slides on it.
- **Reference.** Each tray's first photo in each experiment, as the rig would use it.
- **Which photos count as "stayed put".** The photos where section 30.2 found that tray's names
  right and its tag in its first place on the tray. Tray 81 from 4 November 15:00 UTC and tray 79
  while its tag had slid are counted separately, as real moves.
- **Result reported.** For each tray: the largest difference from its reference over the photos
  that stayed put, in angle (degrees) and in position (mm, the distance between the two centre
  points), and the same over all trays together. Beside them, the same differences for the real
  moves.

**Limits, known before the run.** 17 stills, between 2 and 6 for each stretch between tray moves.
The plants on trays 79, 81, 85 and 87 are larger than usual and can hide the tray's edge, which
moves the outline. The outlines are found at quarter size.

### 32.2 Result (2026-11-09)

152 tray readings over the 17 stills (`~/scratch/385-tag-moved/drift.csv`, script
`~/scratch/385-tag-moved/code/drift.py`, neither kept). Leaving out each tray's first photo in each
experiment and tray 81 from 4 November 15:00 UTC, 128 readings are of tags that stayed put. Tray
79's slide (section 30.2) fell between the two experiments, so neither experiment's comparison
holds it.

| | Change in the long side's angle | Change in where the centre lies |
|---|---|---|
| Tags that stayed put, 128 readings | 0.0 to 2.0 degrees | 0.1 to 22.1 mm |
| The same, between photos with no tray move | 0.0 to 1.6 degrees | up to about 5 mm |
| Tray 81, tag moved, 6 readings | 83.2 to 83.5 degrees | 14.6 to 15.3 mm |

**The angle separates a moved tag from one that stayed put; the position does not.** The tray
outline found in each photo shifts by up to about 5 mm between days with nothing moved (tray 76),
and by 3 to 22 mm after the trays were moved (tray 78: 22.1 mm; tray 87: 10 mm), more than tray
81's real slide. So the rig detects a moved tag from the angle only (Aaron, 2026-11-09). The cost:
a tag turned to within about 2 degrees of exactly 180 degrees on its tray is not detected, whether
or not it also slid a few millimetres.

**Limits.** 17 stills on one rig, one real move. Larger plants than usual on four of the trays.
The largest angle change of a tag that stayed put, 2.0 degrees, was seen on trays 78 and 80, both
after tray moves.

### 32.3 The cut-off, a decision (2026-11-09)

A 2 x 2 tray's tag counts as turned on its tray when the tray's long side, seen from the tag,
differs by more than **10 degrees** from the photo that set the tray's A1 (`tray_readings.
TAG_TURNED_DEG`). A decision, not a measurement (Aaron, 2026-11-09): 5 times the largest change of
a tag that stayed put (2.0 degrees, 32.2) and about 8 times smaller than tray 81's (83 degrees). To
be checked again as more experiments are read. From the first photo with the tag turned, the
tray's readings carry "names may be swapped since <time> UTC" for the rest of the experiment, in
the Gallery and as `names_unsure_since` in the export's cell-readings.csv, whichever order the
photos were read in. The cell areas themselves are kept and still count.

### 32.4 On development (2026-11-09)

The check ran on development (`385-tag-moved`, 7481d0b) during experiment 3, without Reprocess,
so only photos read from 14:54 UTC on were checked. Against the photo that set each tray's A1
(6 November 10:27 UTC for all nine trays: the first photo read after #374 put cells on the rig),
eight trays' tags changed by 0.2 to 1.5 degrees. **Tray 86's changed by 25.1 degrees, and Aaron
confirmed the tag had moved**: it read 43.6 to 44.3 degrees from 6 November to 9 November 10:00
UTC, was not seen from 11:00 to 12:00 UTC while trays were handled for the Randomize trial, and
read 19 to 20 degrees from 12:11 UTC. The picture shows it moved from the tray's middle to its
edge.

![Tray 86 before and after its tag moved](figures/32/tray86-before-after.jpg)

*Tray 86 on development, 9 November 2026, 10:00 UTC (left) and 13:00 UTC (right). The tag moved
from the middle of the tray to its edge and turned; the tray was also turned round (the empty pot
hole moved from bottom right to top left).*

The label read "names may be swapped since 2026-11-09 14:54 UTC", the first photo checked, not
the move itself: older photos are checked only when read again (Reprocess). **A move before the
photo that sets A1 is not caught**: tray 81's tag turned on 4 November, before its A1 was set on
6 November from the turned tag, and its tag changed by only 4.4 degrees since.

## 33. A trained pixel classifier for plant area, against hand outlines on both rigs (issue #402, method written 2026-11-09, before any mask is drafted or any model trained)

**Label: development check.** Whether a model trained on outlined pixels separates plant from
soil better and more steadily than the colour rules of section 24, on photos from both rigs.
The known answer is a person's outline on the rig's own photo, so this is not a reference
comparison: the person sees the same blur as the rig.

**Why.** Every rule so far (the current rule, rules G and H of 24.7 and 24.8) is one greenness
number with a cutoff set by hand. Section 24 showed the cutoff that suits one soil trims leaf
edges or takes in soil on another, and moves with watering and greening. A pixel classifier
decides each pixel from many measured values at once (colour in several forms, the same values
averaged over the pixels around it, edge strength, texture) and learns from examples which
combinations are plant. No cutoff is set by hand (Aaron, 2026-11-09).

**Photos.** One photo per day from each rig, copied read-only: production experiment 18 (Potato
Plants v001, from 2026-10-22) and development experiment 3 (development 002, from 2026-11-03,
pale soil, 2 x 2 trays). The development plants are included because they differ (Aaron,
2026-11-09). Each day's photo is the lit photo nearest 11:00 UTC that is not left out of the
experiment's numbers. The photo list, its JPEG setting and its trays are in the manifest (see Raw
data).

**Cells.** About 30 cells per rig, chosen by a script across plant size, soil greenness (the soil
peak of 24.7), blue mats and a few empty cells, from cells placed by the app
(`tray_placement.place_cells`, stored from 2026-11-06, placed again by the same function for
earlier photos). Each crop is the cell's opening or pot rim with a 40 px margin, at native pixels,
lossless.

**Drafts and corrections.** For each crop a draft mask by rule H (24.8) over every plant pixel in
the crop, the neighbours' leaves included, since the model learns from pixels. Drafts are made on
the development rig (CLAUDE.md, #400) and given to Aaron as ImageJ outline files. Aaron first
marks which drafts are wrong from picture sheets; only those are corrected in ImageJ. The drafts
and the corrections are kept apart. How much the corrections change the drafts is itself a
measure of rule H on these cells.

*A known lean.* A corrected draft leans towards rule H: a person may accept an edge that looks
close enough. The 15 outlines of section 24 were drawn from nothing and are kept as the
independent check.

**Split, fixed before training.** Per rig, days in date order; every third day (the 3rd, 6th,
9th, ...) is a test day, the others train the model. Production's 3 November photo is a test day
in any case (the 15 outlines of section 24 were cut from that day). No test cell is used in
training, no setting is chosen on test cells, and settings chosen on training days are written
here before the test is run.

**Model.** A random forest (scikit-learn), trained on pixels sampled evenly from plant and
not-plant in the training crops. Per pixel: R, G, B, greenness, hue, saturation, lightness and
the CIE L*a*b* values, each smoothed at a few scales (about 1 to 8 px), with edge strength and
texture measures at the same scales (the standard set of the ilastik program). A small neural
network is tried only if the forest falls short on the measures below.

**Measures, each also for rule H and the current rule on the same cells.**
1. Agreement with the corrected masks on test days, per rig: IoU (pixels in both, divided by
   pixels in either) and area ratio, per cell, mean and range. The ceiling is the person's own
   repeat of 24: IoU 0.915.
2. Agreement with the 15 outlines of section 24.
3. Trained on one rig, tested on the other.
4. Cell area from one photo to the next on undisturbed pairs (the method of 16.9), on one day per
   rig: a steadier rule shows smaller changes.
5. Pictures of greening soil, blue mats and seedlings.
6. Time and memory per photo on a Pi 5, against the budget of one photo a minute.

**Raw data.** Photos and drafts on `npec-rig-01` under `~/clf-402/`; the manifest, the draft zip
and Aaron's corrections under `experiments/round3-classifier/` when the results are written up.

**Limits, known before the run.** One photo per day, about 30 cells per rig, one person's
outlines. Both rigs use the same camera model and lighting type; the model is not shown to hold
for another rig or camera.

**Amendment, 2026-11-09, after the first cell selection and before any outline is checked or any
model trained.** The first selection, run as written above, picked cells that are not plant cells.
On production, trays 7 to 12 hold no plants on any day (empty trays, black pots, tag sheets, a
target, green paper squares), so 7 of 30 picks were empty blue trays or paper. From 2026-11-06
every production plant cell lies on a blue mat, so the bluest cells do not pick out mats, and
development has no mats. The selection is changed to: cells from plant trays only (production
trays 1 to 6, development trays with pots); mats from production photos of 2026-11-06 on; no mat
group on development; empty cells from empty pots in plant trays; one green paper square on
production kept on purpose as a not-plant example. Everything else above is unchanged. The first
selection is kept (`~/clf-402/drafts-20261109T153525Z/` on `npec-rig-01`) and not used.

*Calibration.* Cells are placed with the calibration the app used for each photo (production
`20261026T153214381640`); with it, cells placed again match the stored cells to 0.0 px.

*Yellow leaves (Aaron, 2026-11-10, before any correction is outlined).* Yellow leaves, and the
yellow parts of partly yellow leaves, are outlined as not plant. The question whether they count
is with the supervisor (#106). If they are to count, the affected cells (B14, B21, B24, B26, B28)
are outlined again and the model trained again.

### 33.1 The check of the drafts: how far grow from leaf cores is from a person's judgement (2026-11-10)

**Label: development check.** "Grow from leaf cores" is the method of 24.8 (called rule H there):
clearly green pixels (greenness above 0.1 and G above R) are the cores; a lower cutoff is set from
the tray's own soil colour (soil peak + 0.07, never below -0.045); each core grows into touching
pixels above the lower cutoff; blue pixels and the tray tag are left out. The app's current method
is called the "fixed green cutoff" (greenness above 0.1 and G above R).

**What was done.** Aaron checked all 60 drafts on picture sheets on 2026-11-10 (notes in
`experiments/round3-classifier/data/check_2026-11-10_aaron.csv`), corrected 39 in Fiji, accepted 21
as drawn (B13 among them: accepted as is after its correction was found not saved) and marked A28 as
no plant. Corrections in `data/corrected-20261110T1109Z/` (first attempts named `*_MISTAKE` are
superseded and not used). Each correction was read back with the ImageJ fill rule
(`code/mask_rois.py`) and compared with its draft; before and after pictures were checked by Aaron.

**Result, 56 cells** (A01, A02, A17 and A28 apart, below). Area ratio = corrected area / draft area.

| | Production (26) | Development (30) | All (56) |
|---|---|---|---|
| Cells changed | 11 | 24 | 35 |
| Median area ratio | 1.000 | 1.000 | 1.000 |
| Mean size of the change, either way | 1.9% | 4.5% | 3.3% |
| Range of area ratio | 0.81 to 1.12 | 0.41 to 1.16 | 0.41 to 1.16 |

Pooled over the 56 cells the corrected masks hold 3.9% less plant than the drafts (ratio 0.961),
mostly algae and green soil removed. The largest changes: green soil and algae (B15 0.41, A12 0.81;
B06 1.16, leaf added beside green soil), every production cell on a blue mat too tight (A25 1.12,
A30 1.07, A27 1.05, A29 1.03, A26 1.01), and B05 0.85, B27 1.09, B08 0.94. A01, A02 and A17: tiny
seedlings the draft missed entirely (truth 237, 233 and 1376 px). A28: a green printed target
square, outlined well by the draft (2416 px) but not a plant.

**Reading.** On clean soil without mats, grow from leaf cores is within a few percent of the
person's judgement, often exactly. Its errors follow conditions, not chance: green soil and algae,
blue mats, tiny seedlings, green objects. The 21 accepted cells count as no difference, so these
figures favour grow from leaf cores (the lean stated in section 33).

**Decided (Aaron, 2026-11-10).**
- Green objects (printed squares, labels) are left to the researchers: they can subtract a constant
  for them, which is understandable next to the photos and the data.
- Algae is a known problem the researchers deal with.
- Tiny seedlings are missed, but they carry little data.
- **Known limitation, not solved:** where a blue mat is laid, grow from leaf cores draws leaf edges
  on the mat tighter than on soil, by 1% to 12% of the cell's area on the five production mat cells
  checked. A plant's area therefore steps down on the photo where a mat is laid, with no change in
  the plant. How to deal with it is open (#358).

**Limits.** One person's judgement on drafts (not outlines from nothing); 60 cells from one photo a
day; five mat cells, all production, all from 2026-11-06 to 11-09; the step at the moment a mat is
laid was not itself measured here.

### 33.2 The random forest stopped: too slow for one photo a minute (2026-11-10)

**Label: development check.** Time only; no forest was scored on any test cell.

**Requirement (Aaron, 2026-11-10).** Researchers look for fast changes of plant area as a proxy for
leaf position. These are hidden at 15 to 30 minute intervals, so every photo (one a minute) must be
read. The app reads photos in the background with no queue, so a method must finish a photo within
the minute on the Pi 5, with room to spare.

**Measured.** Leave-one-day-out cross-validation, model settings of section 33 (140 per-pixel
features: colour, Gaussian-smoothed at sigma 0.7 to 8 px, edge and texture measures):

| Fold | Machine | Settings | Fit | Predict |
|---|---|---|---|---|
| development 2026-11-03, 6 cells | Pi 5 (development rig), 3 cores | 12 | 987 s | 1014 s |
| development 2026-11-04, 7 cells | Pi 5, 3 cores | 12 | 1127 s | 1172 s |
| development 2026-11-03, 6 cells | Apple M2 (Aaron's laptop), 6 workers | 24 (class balance added) | 449 s | 311 s |
| production 2026-11-09, 2 cells | Apple M2, 6 workers | 24 | 468 s | 24 s |

The M2 and the Pi gave the same results to within 0.0011 IoU per setting (float rounding). Prediction
on the M2 is about 0.5 s per production cell per setting; a production photo holds about 240 cells,
so about 2 minutes on the M2 and roughly 10 minutes on the Pi for one forest. Most of the time is
computing the 140 features for every pixel.

**Decided (Aaron, 2026-11-10).** The forest is stopped; the cross-validation was not completed and no
settings were chosen. Grow from leaf cores (5 to 8 s per photo on the Pi, 33.1) goes into the app
beside the fixed green cutoff. A small neural network on the Hailo, trained with the help of a large
model on an x86 machine with an RTX GPU, is the next attempt (its own issue, Round 4). The reference
set of 60 cells is kept for it: `experiments/round3-classifier/data/` (see its README).

**Raw data.** Cross-validation folders on `npec-rig-01:~/clf-402/train-20261110T115045Z/` and on the
laptop in `~/npec-clf-402/work/` (not kept); scripts in `experiments/round3-classifier/code/`.

*Figures (33.1).* Left of each pair the draft by grow from leaf cores (magenta), right the mask after
Aaron's check (red), on the crop. `docs/figures/33.1/mat-cells-before-after.jpg`: A19, A21, A24 and
the blue mat cells A25 to A27, where the draft's leaf edges were too tight.
`docs/figures/33.1/algae-and-soil-before-after.jpg`: B12 to B18, with the algae soil of B15 removed.
Scaled down from the check sheets.

## 34. Tuning grow from leaf cores against the reference set (issue #363, method written 2026-11-10, before any setting is tried)

**Label: development check.** Which settings of grow from leaf cores (33.1; rule H of 24.8) bring
its masks closest to the reference set of section 33, before it goes into the app beside the fixed
green cutoff. The known answer is Aaron's checked masks, so this is not a reference comparison.

**Reference.** The 60 truth masks of `experiments/round3-classifier/data/truth/` (38 corrected by
Aaron, 21 accepted drafts, A28 empty) and the train or test split fixed in section 33 (production 17
train and 13 test, development 24 train and 6 test). The 15 outlines of section 24, drawn from nothing,
are the independent check. Yellow is not plant.

**Why tuning is needed and where it can mislead.** The method is computed per tray (its soil level
comes from the whole tray), so it is run on the 26 full photos of the set again (copied read-only)
and scored on the cells. The 21 accepted drafts were made with the present settings, so the present
settings score perfectly on them: any setting that differs is penalised there. The scores are
therefore reported on all training cells and on the corrected training cells alone, and a change is
taken only if it also does not lower the score on the accepted ones by more than it gains.

**Settings tried** (training cells only; each varied around the present value, alone first, then the
best few together):
- core: greenness above 0.06 to 0.14 (now 0.1), with and without G > R;
- lower cutoff: soil level plus 0.03 to 0.12 (now 0.07), floor -0.08 to 0 (now -0.045);
- blue: pixels left out when blue exceeds red and green by a margin of 0 to 30 (now 0), to see
  whether the too-tight edges on blue mats (33.1) come from leaf edge pixels being called blue;
- edge: the grown mask widened by 0 or 1 px into pixels above the lower cutoff;
- small holes: holes narrower than 2 px filled or not (the outline rule of 24: soil gaps under 2 px
  wide are plant);
- smoothing of the colour before greenness: none, or Gaussian sigma 0.7 px.

**Score.** Per cell: IoU with the truth, and area ratio (method / truth). Reported per rig and per
group (size, green soil, blue mat, empty). Chosen: the setting with the best mean IoU over the
training cells of both rigs, unless another is within 0.005 and closer to an area ratio of 1 on the
mat cells; a decision, not a measured threshold. Time per photo is measured for the chosen setting;
it must stay within the app's one photo a minute.

**Test, once.** The chosen and the present settings, on the test cells and on the 15 outlines,
written up with the rest. No setting is changed after the test.

**Raw data.** Photos staged on `npec-rig-01`; scripts and results in
`experiments/round3-grow-tuning/`.

### 34.1 Training results and the chosen setting (2026-11-10 and 11, before the test)

**Harness.** The 26 photos were copied again (production read-only). With the present settings the
tuning code gives every one of the 42 training cells' drafts pixel for pixel (0 pixels different),
so the harness reproduces the method behind the reference set.

**One setting at a time** (45 settings, 42 training cells; IoU over the whole crop; present setting:
mean IoU 0.898 on all training cells, 0.857 on the 28 corrected, 1.000 on the 14 accepted drafts;
pooled area ratio on the 5 blue mat cells 0.961):

| Change from the present setting | IoU all | IoU corrected | IoU accepted | Mat area ratio |
|---|---|---|---|---|
| core 0.07 (0.06 the same) | 0.934 | 0.908 | 1.000 | 0.961 |
| core 0.08 or 0.09 | 0.916 | 0.882 | 1.000 | 0.961 |
| core 0.08 without G > R | 0.920 | 0.890 | 0.993 | 0.961 |
| fill gaps of 1 px | 0.895 | 0.855 | 0.995 | 0.964 |
| floor -0.05 or -0.04 | 0.894 | 0.857 to 0.859 | 0.983 to 0.988 | 0.961 to 0.962 |
| blue margin 5 | 0.894 | 0.851 | 0.999 | 1.039 |
| gap 0.08 | 0.890 | 0.852 | 0.985 | 0.961 |
| edge widened 1 px | 0.888 | 0.843 | 0.999 | 1.097 |
| smoothing sigma 0.7 | 0.864 | 0.848 | 0.903 | 0.937 |
| core 0.11 to 0.14 | 0.85 to 0.87 | about 0.855 | 0.83 to 0.92 | 0.950 |
| gap 0.03 or 0.12 | 0.799 or 0.827 | 0.735 or 0.792 | 0.958 or 0.913 | 0.961 |

288 combinations of the better values found nothing better than core 0.07 alone.

**What the core cutoff does.** The gain from core 0.07 comes entirely from two tiny seedlings, A02
(233 px) and A17 (1376 px), which have no pixel above greenness 0.1, so no core and no plant: their
IoU goes from 0 to 0.76 and 0.77. No other training cell changes by more than 0.005 IoU; green soil
0.927 present, 0.926 at core 0.07 (no algae taken in as cores); blue mats 0.943 both. Mean IoU
counts a 233 px seedling the same as a 129,000 px plant, so the mean overstates what this changes in
area.

**Blue mats.** No setting tried loosens the tight leaf edges on mats usefully (a blue margin
overshoots them, 1.039). The step where a mat is laid (33.1) stays a known limitation.

**The written rule and the choice.** Applied literally, the choice rule of section 34 picks core
0.06 with 1 px gaps filled, because its mat area ratio (0.965) is 0.004 closer to 1 than core 0.07
alone (0.961), on 5 cells. That difference is within chance, and gap filling is slightly worse in
every other group (about +0.5% area). **Chosen instead (Aaron, 2026-11-11): core 0.07 alone**, every
other setting as before (G > R for cores, gap 0.07, floor -0.045, blue margin 0, no edge widening,
no gap filling, no smoothing). This overrides the written rule, for the reason given, and is
recorded before the test.

**Time.** On the Pi 5 (production photo, 12 trays): decode 0.51 to 0.56 s; trays 2.64 to 2.74 s
present, 2.86 to 2.91 s at the chosen setting (tuning code, not the app's faster copy).

**Raw data.** `experiments/round3-grow-tuning/` (scripts, per-cell scores, group tables);
photos and tray cache on `npec-rig-01:~/grow-363/run-20261110T150629Z/`.

### 34.2 The test, run once (2026-11-11)

**Label: development check.** The present setting (core 0.1) and the chosen one (core 0.07, 34.1),
with the fixed green cutoff beside them, on the test cells of section 33 and on the 15 outlines of
section 24. Run once; nothing was changed afterwards.

*Correction.* The test split holds 18 cells, not 19: production 13, development 5 (B14, B15, B16,
B25, B26). Sections 33 and 34 say development 24 train and 6 test; the manifest, which follows the
split rule, has 25 and 5.

**Harness.** On all 18 test cells the present setting gives the draft pixel for pixel.

**Test cells** (IoU over the whole crop, mean; area ratio method / truth, pooled):

| Cells | n | Present | Chosen (core 0.07) | Fixed green cutoff |
|---|---|---|---|---|
| All with plant | 17 | 0.960 / 1.140 | 0.958 / 1.140 | 0.308 / 0.714 |
| Production | 12 | 0.997 / 1.001 | 0.994 / 1.002 | 0.137 / 0.208 |
| Development | 5 | 0.872 / 1.149 | 0.872 / 1.149 | 0.718 / 0.746 |
| Corrected by Aaron | 8 | 0.915 / 1.149 | 0.915 / 1.149 | 0.442 / 0.741 |
| Accepted drafts | 9 | 1.000 / 1.000 | 0.997 / 1.001 | 0.189 / 0.286 |
| Green soil | 2 | 0.707 / 2.374 | 0.691 / 2.376 | 0.467 / 0.784 |

A28 (green printed square, no plant): 1.70% of the crop read as plant by both settings, 1.54% by the
fixed cutoff. The only cell the chosen setting changes is A03 (green soil, 632 to 652 px). B15
(algae) reads 2.41 times its truth with both settings (IoU 0.413) and drives the development ratio;
without it the development cells are within about 5%. The fixed green cutoff finds 1% to 38% of the
plant on production cells (A19: 5 px of 639). No blue mat, seedling or empty cell fell on a test day,
so the test does not show the seedling gain of 34.1. The corrected rows are the fair comparison;
present scores 1.000 on the accepted drafts by construction.

**The 15 outlines of section 24** (production still 2026-11-03 10:58:53, capture 19380, copied
read-only; method per tray on the full photo; outlines filled the ImageJ way; every method pixel in
the crop counted, as in section 24; these outlines count only the centre plant and count yellow, unlike
the 60-cell set):

| Against | Grow from leaf cores (present = chosen) | Fixed green cutoff | Section 24.8 |
|---|---|---|---|
| Pass 1 | IoU 0.874 (0.791 to 0.908), area 0.963 pooled | 0.309, 0.344 | 0.872, 0.963 |
| Pass 2 | IoU 0.879 (0.826 to 0.921), area 0.954 | 0.308, 0.341 | 0.878 |
| The person's own repeat | IoU 0.917 (0.839 to 0.946) | | 0.915 |

Present and chosen give the same mask on all 15. Small differences from 24.8 come from running per
tray on the full photo with the tray outline and tag (24.8 grew inside the crop).

**Reading.** On cells drawn independently of it, grow from leaf cores reaches IoU 0.87 to 0.88,
against 0.917 for the person repeating themselves; the fixed green cutoff reaches 0.31. Core 0.07
costs nothing on the test and finds tiny seedlings the present setting misses (34.1). It goes into
the app.

**Limits.** 18 test cells, 2 of them green soil, none on a mat; 15 independent outlines from one
photo; one person.

**Raw data.** `experiments/round3-grow-tuning/data/test/` (per cell and per outline), scripts
`code/test363.py`, `code/test363_summary.py`.

## 35. Plant area against a Helios scan, Potato Plants v001 (issue #411, method written 2026-11-11, revised 2026-11-13, before the scan)

**Label: reference comparison.** The plants of "Potato Plants v001" (production experiment 18) that
are scanned in Helios, compared with the rig's area for the same plants. Every check of plant area
so far compares the rig with a person's outline on the rig's own photo (sections 24, 33, 34), so it
shares the rig's blur and viewpoint. Helios is an instrument independent of the rig: another
camera, from another viewpoint, with its own segmenter. No result is expected in advance and no pass
or fail limit is set.

**Helios is not truth (revised 2026-11-13).** Helios cuts out the plant with its own colour
segmenter, much like the rig's, on a different sensor and in a pipeline of its own. The lab reports
that this pipeline struggles with some deep greens and may miss a good part of the plant (Aaron,
2026-11-12, from the lab; not measured here). A Helios area is therefore a second instrument's
reading, not a known answer, as the photogrammetry mesh was in section 15.5e. A difference between
Helios and the rig shows that they disagree, not which one is wrong.

**What a Helios export holds.** It depends on the processing pipeline run on the scan, and a fuller
export is awaited from the lab. The example export (a benchmark plant, Helios tray 2632,
2026-08-10, in `~/scratch/helios_output/`, not in the repo) holds:
- a point cloud (`S3D_DotModel.pcd`, 45,985 points, x y z only, no colour), of the whole tray:
  tray rim, pot, plate and plant; units appear to be mm (tray about 370 x 307, plate about 193
  square);
- two top-view photos (`RGB2`, original and fish-eye corrected, 4112 x 3006 px), taken 65 minutes
  before the point cloud;
- no area number. The area seen from above of the points above the plate is 4,098 mm2 counted on a
  1 mm grid and 7,352 mm2 on a 2 mm grid (development check, one file): the point cloud is too
  sparse for an area without a choice that changes it by almost half.

The lab also holds several GB of images taken parallel to the tray top per scan. Whether a traits
file with an area exists, and whether those images come with each camera's position, is asked in
#106 (2026-11-12). The point cloud gives the plant's height directly (the example plant stands
about 150 to 160 mm above its plate).

**The known answer: hand outlines on both cameras (decided, Aaron, 2026-11-13).** For about 10 scanned plants (a decision, set by the time an outline takes), a person
outlines each plant in ImageJ, the way of section 24 (yellow counted as not plant, as in 33), on two
photos:
- the rig photo paired with it (below);
- the Helios top photo of the same plant, fish-eye corrected, at a scale taken from a length in the
  scan whose size is known (to be chosen when the export is in).

Then:
- outline against segmenter, on the same photo, gives each segmenter's error on its own camera:
  grow from leaf cores and the fixed green cutoff on the rig photo, Helios's own area (if it gives
  one) on the Helios photo;
- outline against outline, across the two cameras, gives the difference due to the camera and
  viewpoint alone, plant height included, with no segmenter in it.

**Order.** The outlines need nothing at the scan itself; they are drawn on the saved photos:
1. the scan; the rig records when each tray's tag leaves;
2. when the export is in, the plants are chosen and two crops made per plant, one from the paired
   rig photo and one from the Helios top photo;
3. the person outlines each crop in ImageJ from nothing, not by correcting a drafted mask, before
   seeing any mask, area or ratio from the rig or Helios, so nothing pulls the outline toward an
   answer;
4. the comparison is run only after the outlines are saved.

**Swapping images and pipelines (suggested by the lab, 2026-11-12, optional).** The rig's segmenter
run on the Helios top photos, and the Helios pipeline run on rig photos, if the lab can. With the
two cameras and two segmenters this separates camera from segmenter, but against each other only.
The outlines above give the same split against a known answer, so the swap is done only if the lab
offers it, and reported apart.

**Which plant is which.** The rig places each tray from its tag and names its cells from the tag in
cell A1 (sections 27, 30). Helios uses its own tray numbers (as 2632). Recorded at the scan: the
Helios tray number for each rig tray tag (who records it, asked in #106). A tray whose cell names
are marked as maybe swapped (#385) before the scan is matched by the photos and flagged.

**Which rig photo.** Helios scans whole trays, so a tray's tag leaves the chamber with its plants;
the rig records the time the tag stops being seen (Aaron, 2026-11-12). No time is written by hand
and no clock conversion is needed. The paired photo is the last photo before the tag stops being
seen that is lit and not excluded (lights off, light changing, visit; sections 17.9, 29): a person
reaching in makes a visit, so it is the photo before that visit. Per tray, the time from the paired
photo to the scan is reported, since leaves move within minutes and may droop in transport.

**The rig's own spread.** Beside the paired photo, the rig's areas over the lit, not excluded photos
of the 30 minutes before it (a decision, not a measurement: about 30 photos, short for plant
growth) give how far one photo of a plant varies from the next. A difference smaller than that
spread cannot be told from it.

**Which rig areas.** Per cell, from the paired photo, with the app's code at main: grow from leaf
cores at core 0.07 (section 34.1), and the fixed green cutoff beside it. If production has not been
reprocessed with grow from leaf cores (#410), they are worked out offline from read-only copies of
the photos and `rig.db`; nothing is written into production. Each cell's status from the app is
carried with it (leaves over other cells, missing), and a blue mat or green soil in the cell is
noted by eye from the photo, since the app does not mark those per cell. Cells with leaves over
other cells are reported apart.

**Plant height.** The rig reads an area larger by about 0.145% per mm the plant stands above the
tray top (Facts in `CLAUDE.md`; measured to 75 mm only, 0.157% per mm on average there). A potato
canopy well above the tray top reads larger by an amount not measured at that height. No correction
is applied. *No point cloud came, and none can for these plants: see 35.1.* As planned: the
height of each plant above its tray top is read from the point cloud, and the
outline against outline difference is shown against it, so the effect is seen in the data.

**Result reported.** One table per plant (rig tray tag, cell, Helios tray number): rig outline,
Helios outline, grow from leaf cores, fixed green cutoff, Helios area if given, each as a ratio to
the outline on its own photo; the ratio of the two outlines; height; cell flags; time from photo to
scan. Then the median and range of each ratio. Pictures: for a few plants, both photos with the
outline and the masks (magenta), in `docs/figures/35/`.

**Limits, known before the scan.** About 10 plants, one experiment, one rig (production), one
person outlining; leaves hidden under other leaves, which neither top view sees; leaves hanging into
neighbouring cells; plants handled between the paired photo and the scan; the Helios photo's scale
rests on one known length. The outlines are a person's judgement on each photo, so they carry that
photo's blur.

**Raw data.** To come: the Helios export, the tray number record, the paired capture IDs, the
outlines, scripts and per-plant results in `experiments/round3-helios/`.

### 35.1 The export that arrived, the tray matching, the scale and the paired photos (26 to 27 November 2026)

**Label: development check.** Everything in this subsection sets the comparison up. No plant area
is worked out here, and none is shown, because the outlines of step 3 are not yet drawn
(*Order*, above): an outline drawn after seeing an area is pulled toward it.

**What arrived.** `wout_potato_RGB2_4.7z` from the lab, 26 November 2026, 700 MB, 14 scans: 7
trays (Helios numbers 2688 to 2694) on each of two dates, 6 and 12 November 2026. Each scan is two
PNG images, `_Original` and `_FishEyeCorrected`, 4112 x 3006 px, 8-bit RGB, of the whole tray seen
from above. Both show the tray rim, all 20 cells, the tray tag and the plants.

**What it does not hold, against what section 35 expected.**

| Expected | In this export |
|---|---|
| A point cloud, giving each plant's height | None, and none will come. Helios's height scan runs parallel to the soil, and these plants stand too low over the tray to be scanned meaningfully (Aaron, from the lab, 2026-11-29). **Plant height is not available from Helios for plants of this size**, so the height effect of section 35, *Plant height*, cannot be shown against measured heights. This is a limit of the instrument on short plants, not a missing file: asking the lab for a fuller export will not supply it |
| An area number from the Helios pipeline | None |
| A traits file | None |
| A capture time in the file | None. The PNG holds no time and no scale: the only `pHYs` chunk says 3779 px/m, which is the 96 dpi a writer puts in by default and means nothing here. The time is in the file name alone |

So the "Helios area" column of section 35's result table has no source unless the lab sends a
fuller export. The comparison that can be made from this export is outline against outline, across
the two cameras, and each rig segmenter against the outline on the rig photo.

**Which tray is which: measured, not recorded by hand.** Section 35 expected a person to write down
the Helios tray number against each rig tray tag at the scan. Nobody did. It was not needed: each
Helios image contains that tray's own AprilTag, and the tag was read in all 14 of the
fish-eye-corrected images, exactly one tag in each, with the same result on both dates.

| Helios tray | 2688 | 2689 | 2690 | 2691 | 2692 | 2693 | 2694 |
|---|---|---|---|---|---|---|---|
| Rig tray tag | 1 | 2 | 3 | 4 | 5 | 6 | 7 |

Read with the tray-tag detector settings of section 15.3e. Seven of the experiment's twelve trays
were scanned; tags 8 to 12 were not.

**The cell names agree between the two cameras.** The rig names a tray's cells from the tag in cell
A1 (sections 27, 30). On a Helios image the same grid is placed from the same tag:
`experiments/round3-helios/helios_grid.py` puts cell A1 on the tag and steps 1.742 tag sides to
each neighbour, the spacing measured from a rig photo by `cellframe.py` (1.742 x 39.95 = 69.6 mm,
against the 69.7 mm derived in `reference/trays.md`). Of the four ways the grid could sit on the
tag, only one puts all 20 cells inside the Helios frame, so the placement is not a choice. Checked
by eye on tray tag 1, 12 November: the pattern of plant sizes across the 20 cells is the same in
both cameras, with the same cells standing out as the largest and the smallest. Figures 35.1-a and
35.1-b.

![The 4 x 5 cell grid drawn on the Helios photo of tray tag 1](figures/35.1/helios-cell-grid-tray1.jpg)

*Figure 35.1-a. Helios scan of tray 2688 (rig tray tag 1), 12 November 2026, fish-eye corrected. The
red boxes are the cell grid placed from the tag alone by `helios_grid.py`, one cell spacing wide; the
labels are the cell names. A1 holds the tag and no plant. Compare the pattern of plant sizes with
figure 35.1-b: the same cells stand out, C1 the largest, D1 and C2 among the smallest.*

![The same tray in the rig photo, with the app's own cell outlines](figures/35.1/rig-cell-grid-tray1.jpg)

*Figure 35.1-b. The same tray in the paired rig photo (capture 32300, 12 November 2026 10:16:53 UTC),
cropped. The red outlines and labels are the app's own `cell_reading` rows, not placed by anything in
this comparison. The tray stands at 90 degrees to the Helios view; the cell names match cell for cell.*

![Three plants, each in the rig photo beside the Helios photo](figures/35.1/crop-pairs-three-plants.jpg)

*Figure 35.1-c. Three of the ten crop pairs, rig on the left and Helios on the right, each pair the
same plant: tray tag 1 cell C3, tag 5 cell C3, tag 3 cell B2. Shown at a common size here; the crops
themselves are not resampled. The label stick and the leaf arrangement identify each plant in both
cameras. No mask or area is drawn.*

**The scale of a Helios photo: the tray tag, 39.95 mm.** Section 35 left this to be chosen when the
export was in. The tag is the only length in these images whose size is measured: 39.95 mm across
the black square, quiet zone excluded, NEIKO callipers, Aaron, 2026-10-20 (section 15.5l; how many
tags and readings is not recorded there). Across the 14 corrected images the tag reads 380.14 to
382.91 px on a side, a spread of 0.7%, giving **9.52 to 9.58 px/mm**. The spread is the whole range
over seven trays and two dates, so the Helios camera's distance to the tray is repeatable to better
than one percent.

**What the tag's scale does not cover.** The tag face does not lie in the plane of the leaves. It
sits about 2 mm below the soil surface, and the blue mats are about 1 mm thick (Aaron, 2026-11-27).
The leaves stand above the soil by an amount this export cannot give. A ruler further from the
camera than the thing measured makes that thing read large, so **a Helios area scaled from the tag
reads large by an amount not yet known**, growing with plant height. No correction is applied. The
depth of the tag face below the tray rim is being measured with callipers (Aaron, from 2026-11-30);
with it, and the tray rim's own known length in the same image, the sensitivity per millimetre can
be measured rather than modelled. Until then it is an open limit, and it is the largest geometric
term left in the Helios side of the comparison.

**The file names are Dutch local time, not UTC (measured).** The scan time appears only in the file
name, and whether it was UTC was not known. It is not. The rig records when each tray's tag stops
being seen, which brackets the time the tray was out of the chamber:

| Date | Trays out of the chamber (rig, UTC) | Scan times in the file names |
|---|---|---|
| 6 November | 09:30 to 10:21 | 10:49:49 to 11:11:26 |
| 12 November | 10:02 to 10:35, and 10:19 to 10:46 | 11:29:11 to 11:40:10 |

Read as UTC, every scan would have happened after its tray was back in the chamber, which is
impossible. Read as UTC+1, which is Dutch local time on both dates (summer time ended on 25
October), every one of the 14 scans falls inside its own tray's absence. The reading is therefore
UTC+1, with no case left over. **The pairing below does not rest on this**: it uses the tag's
disappearance, as section 35, *Which rig photo* requires. The conversion is recorded because the
file names are the only record of the scan order.

**The paired rig photos.** `pair.py`, following section 35, *Which rig photo*: the last lit, not
excluded photo before the tray's tag stops being seen. Photos were taken every 60 s. Three rig
photos cover all 14 scans.

| Date | Trays (rig tag) | Paired capture | Taken (UTC) | Tag gone from | Tray back | Photo to scan |
|---|---|---|---|---|---|---|
| 6 Nov | 1 to 7 | 23610 | 09:27:53 | 09:32 | 10:21 | 21 to 44 min |
| 12 Nov | 2, 5, 6 | 32285 | 10:01:53 | 10:05 | 10:35 | 27 to 30 min |
| 12 Nov | 1, 3, 4, 7 | 32300 | 10:16:53 | 10:20 | 10:46 | 17 to 23 min |

All three are from experiment 18, calibration `20261022T072523939958`, lens 6.05, gain 1.0. An
earlier pass put the paired photo an hour and a half too early: at 07:00 to 07:59 the lights are
off, no tag is seen in any photo, and that reads as the tray having left. Excluded photos are
dropped before the tag's disappearance is looked for, not after.

**The ten plants, chosen before any outline or area was seen.** The rule, written down first: the
12 November scan, because its plants are larger and its photo-to-scan gap is shorter; cell C3 of
each of the seven trays, and cell B2 of trays 1, 2 and 3. Ten plants. C3 and B2 are interior cells,
away from the tray edge, so a leaf is less likely to leave its cell. The app flags none of the ten
as having leaves over another cell. The choice used no area, no mask and no plant size.
*Correction, 2026-11-28 (section 35.2):* it also did not check that the cell held a plant, and
tray tag 7 has held known-area test squares rather than plants since 5 November (section 24.4).
Its cell C3 is a square, so nine of the ten are plants.

**The crops.** `make_crops.py` writes two crops per plant, one from each camera, each covering 1.40
cell spacings (about 97 mm) centred on the cell: Helios about 930 px square at 9.52 to 9.58 px/mm,
rig about 483 px square. The rig crop is at the photo's own resolution and the Helios crop at its
own; neither is resampled, so each outline carries its own photo's blur, as section 35 intends. The
Helios image resolves about twice as finely as the rig's across a cell. `crops/manifest.json` holds,
per plant: the rig tray tag, the cell, the Helios tray number, both source files, the rig capture
id, the Helios scale in px/mm and where it comes from, and the rig photo's own mm² per pixel for
that cell, taken from the app's own reading so that the outline and the app's segmenters are
measured on the same scale. No mask and no area is in it. Figure 35.1-c.

**The crops are not turned to a common orientation, on purpose.** The two cameras see a tray a
quarter turn apart: the difference between the cell grid's direction in one camera and the other
is 269.6 to 269.7 degrees for trays 1 and 2 and 88.7 to 89.8 degrees for trays 3 to 7, so within
1.3 degrees of a quarter turn in every case (`view_angles.py`). Trays 1 and 2 differ from the rest
because a tray stands in its slot at 0 or 180 degrees, while Helios is loaded the same way every
time. Turning a crop to match would resample it, which blurs the very leaf edge the outline
follows, so the crops are left as the cameras took them. **Figures turn the Helios panel by a whole
quarter turn, which is lossless, so the two can be compared by eye.** Checking the crops by eye is
harder for it (Aaron, 2026-11-29); no measurement is affected, because an area does not change
when the picture is turned.

**The crops are blinded.** The two crops of one plant would be obvious from their file names, and
an outline drawn just after the same plant was outlined on the other camera is pulled toward the
first. So the 20 crops are renamed `plant01` to `plant20` in a shuffled order (`blind.py`, seed
411), with the two crops of one plant at least five places apart, and the mapping is held in
`crops/blind_key.csv`, not opened until the outlines are saved. The cameras still look different
and the person will know which is which; what is hidden is which crops are a pair. The rulebook
given with them is that of section 24, with one change: yellow is counted as not plant, following
section 33 (Aaron, 2026-11-10), and the white label stick is never plant. The zoom is set from the
crop's width, 400% for the Helios crops and 800% for the rig crops, so a plant fills the same
amount of screen either way (about 0.026 mm per screen pixel) and the person's judgement of an
edge is made at the same apparent size on both cameras. Areas are taken in pixels, with no scale
set in ImageJ, and turned into mm² afterwards from `crops/manifest.json`. Section 24's second pass
is asked for but not required (Aaron, 2026-11-27): without it the person's own spread between
sittings is unmeasured here, and a difference between the two cameras cannot be told from it.

**Covers / does not cover.** Seven of twelve trays, one experiment, one rig. The matching, the cell
names, the scale and the pairing are settled; nothing about plant area is. The scale rests on one
calliper reading of one tag whose number of repeats was not recorded, and on the assumption that
every tray's tag is from the same print run. Plant height is absent from this export, so the
height term of section 35 cannot be shown against measured heights.

**Raw data.** The export and the recovered `ac-testing` disk image are named in
`experiments/round3-helios/README.md`; the scripts, `pairs.json` and `crops/manifest.json` are in
that folder. The 20 crop images are on the scratch viewer under `411-helios/crops/`.


### 35.2 Result: the two cameras, and the rig's two segmenters, against a person's outlines (28 November 2026)

**Label: reference comparison.** Step 4 of section 35, run after the outlines were saved. Twenty
outlines by Aaron in ImageJ on 28 November 2026, one pass, by the rulebook of section 24 with
yellow left out (section 33). Areas in pixels with no scale set in ImageJ, turned into mm²
afterwards: the Helios crops by their tray tag (39.95 mm), the rig crops by the app's own mm² per
pixel for that cell. Raw outlines, the macro and the per-plant table are in
`experiments/round3-helios/`.

**One of the ten was not a plant, and that was a mistake in choosing the plants.** Tray tag 7 has
not been a plant tray since 5 November 2026, when the twelve green test squares of section 18.5
were moved into it and laid on blue mats (section 24.4). Its cell C3 holds one of them. The rule
that chose the ten plants (section 35.1) picked cell C3 of every tray by position alone and never
checked that the cell held a plant, so a known-area square went into the set and two of Aaron's
twenty outlines were spent on it. The plant count is nine, not ten. A choice rule must look at
what is in the cell. Figure 35.2-b.

*The pairing itself is right.* The square appears in cell C3 of tray 7 in **both** cameras
(figure 35.2-b), so the rig crop and the Helios crop are the same cell. Checked again over all
seven trays, and not by eye: the fraction of green pixels in each of a tray's 19 named cells,
measured in each camera, correlates between the cameras at 0.952 to 0.985 under the grid the
comparison used, while the three other ways the grid could sit on the tag give -0.383 to +0.365
(`diagnose.py`). Exactly one of the four puts all 20 cells inside the Helios
frame in every tray, and in every tray it is the one the correlation picks.

**The flat square of known area, tray 7 cell C3.** By its size it is one of the four 20 mm
squares, which measure 397.40, 397.74, 398.80 and 399.27 mm² by callipers (section 18.5); which of
the four sits in this cell was not read off here, so the known area is taken as about 398 mm². It
lies on a blue mat, which raises it about 1.5 mm (section 24.4), so it is a little above the mat
surface and well below the leaves.

| | Area | Against the known 398 mm² |
|---|---|---|
| Rig, hand outline | 422.8 mm² | +6.2% |
| Helios, hand outline | 417.7 mm² | +4.9% |
| Rig, grow from leaf cores | 403.9 mm² | +1.5% |
| Rig, fixed green cutoff | 430.2 mm² | +8.1% |

Both hand outlines read the square about 5 to 6% large. A hand outline traced through the middle
of a blurred edge reads a small object large by about the blur width over its size, which on a
20 mm square at these resolutions is of that order, so this does not separate an outlining bias
from a scale error. It does bound both: neither camera's scale is wrong by more than a few
percent.

Grow from leaf cores at +1.5% on this one photo agrees with section 24.4, which measured the same
squares on their mats over 30 photos and found the 20 mm squares at 0.990 of their known area
(0.961 to 1.019). That is the stronger measurement of the two; this one is a single photo and is
reported because it comes from the same photographs as the plants.

**The two cameras on real plants.** Nine plants, ratio of the Helios hand outline to the rig hand
outline on the same plant.

| | n | Median | Range | SD |
|---|---|---|---|---|
| Helios outline / rig outline, real plants | 9 | 1.050 | 0.930 to 1.124 | 0.071 |
| Helios outline / rig outline, the flat square | 1 | 0.988 | | |

**On a flat object at mat height the two cameras agree to 1.2%. On real plants Helios reads 5.0%
larger.** The 6.2 point difference is what the plants standing above the mat add, and it is in the
direction predicted: the Helios tag, which sets the Helios scale, sits about 2 mm below the soil
surface (Aaron, 2026-11-27), so leaves held above the mat are nearer the Helios camera than its
ruler and read large. This is a measurement of the height effect's size on this comparison, from
two objects at different heights in the same photographs, not a model of it. It does not give a
figure per millimetre, because the plants' heights are not known and cannot be got from Helios at
this plant size: its height scan runs parallel to the soil and these plants stand too low over the
tray (section 35.1). A figure per millimetre needs a height measured some other way.

**The rig's two segmenters against the outline on the rig's own photo.** Nine plants, the square
excluded.

| | n | Median | Range | SD |
|---|---|---|---|---|
| Grow from leaf cores (core 0.07) / outline | 9 | 0.788 | 0.708 to 0.881 | 0.052 |
| Fixed green cutoff / outline | 9 | 0.387 | 0.175 to 0.624 | 0.146 |

**Grow from leaf cores reads about 21% below a person's outline of the same plant, on every one of
the nine; the fixed green cutoff about 61% below.** Neither ever read high. The shortfall is not a
scale error: on the flat square with its sharp edge, grow from leaf cores was within 1.5% of the
known area. What it misses on a plant is plant: thin stalks, leaf edges and the blurred rim of
each leaf.

**Is the shortfall larger than the rig's own noise?** The rig's area for each of these ten cells
over the lit, not excluded photos of the 30 minutes before its paired photo (about 28 to 30 photos
each, `spread.py`):

| | Median | Range |
|---|---|---|
| Grow from leaf cores, photo to photo | 2.26% | 0.31% to 4.17% |
| Fixed green cutoff, photo to photo | 12.71% | 0.49% to 16.59% |

The 21% shortfall is about nine times the photo-to-photo spread of grow from leaf cores, so it is
not noise. The fixed green cutoff is both further out and five times noisier.

**What this changes.** Grow from leaf cores was already known to be the better of the two
(section 34, IoU 0.87 to 0.88 against outlines on the rig's own photos). This is the first check
against a camera that is not the rig, and the first that puts a number on how much plant it
misses rather than how well its shape overlaps. A consistent 21% shortfall is a correction that
could be applied, but it is measured on nine plants of one species at one size on one day, by one
person's outlines, so it is reported and not applied.

**Covers / does not cover.** Nine potato plants, all small (hand-outlined areas 129 to 536 mm²),
from seven trays of one experiment, in one photograph pair per plant, 17 to 30 minutes apart. One
person, one pass, so the person's own spread between sittings is not measured here and no
difference below it can be told apart; section 24 measured that spread on other plants. Leaves
hidden under other leaves are invisible to both cameras. Plant heights are unknown and cannot be
had from Helios at this plant size (35.1), so the height term below is bounded but not resolved
per millimetre. The Helios
scale rests on one calliper reading of one tag. Yellow is counted as not plant throughout, which
is still with the supervisor (#106).

**Raw data.** `experiments/round3-helios/`: `results.csv` (per plant), `spread.json`,
`outlines/imagej_results.csv`, `outlines/rois.zip`, `outlines/outline_plants.ijm`, and
`crops/blind_key.csv`.

![Three plants, hand outline drawn on both cameras](figures/35.2/hand-outlines-both-cameras.jpg)

*Figure 35.2-a. Three of the nine plants, rig on the left and Helios on the right, with the hand
outline in magenta. Tray tag 1 cell C3, tag 5 cell C3, tag 3 cell B2. The outlines are redrawn here
for the picture from the saved regions; the areas used are ImageJ's own. The Helios panel is
turned a whole quarter turn so the two lie the same way up, which changes no pixel and no area
(35.1).*

![Tray tag 7 from both cameras, cell C3 boxed in red in each](figures/35.2/tray7-c3-both-cameras.jpg)

*Figure 35.2-b. Tray tag 7 on 12 November 2026, the whole tray from each camera: the rig on the
left, Helios on the right. The red box is cell C3 in each, placed by the rig's own cell rows on the
left and by the tag-anchored grid on the right. **Both boxes hold the same green square**, which is
how the cell mapping between the cameras was checked by eye for this tray. The tray is full of the
twelve known-area test squares moved into it on 5 November (section 24.4); the few plants left in it
are in the row nearest the tag. The two views are at 90 degrees to each other. This square is not
one of the nine plants and its row in the table above is kept separate.*

![Helios area against rig area, nine plants and the known-area square](figures/35.2/helios-against-rig.png)

*Figure 35.2-c. Left: each plant's hand-outlined area in one camera against the other, with the
line where the two cameras would agree. The two track each other closely over a four-fold range of
size. Right: the same ten points as a ratio, which is what the left panel hides at this scale. The
nine plants sit above the line of equality, at a median of 1.050; the flat square of known area
sits just below it at 0.988. The spread of the plants, 0.930 to 1.124, is wider than the gap
between the two levels, so the 5% is a median over nine plants and not a figure for any one plant.
No trend with plant size is claimed: nine points over this range cannot show one. Drawn by
`plot_areas.py`.*

### 35.3 One segmenter, two cameras: method and declared outputs (written 2026-11-29, before the run)

**Label: reference comparison.** The question, from the researcher who maintains Helios (via Aaron,
2026-11-29): *using the same segmenter, what does each camera find, and how do the areas differ?*
That is a different question from 35.2, which asked how far each camera is from a person's
outline. Here the method is held fixed and only the camera changes.

**Why it can be done at all.** Both of the rig's segmenters are functions of a pixel array alone:
`ExGSegmenter.segment(rgb)` returns a mask, and `grow_from_cores(rgb, inside, ...)` takes one
tray-sized image and the tray outline. Neither needs the rig's calibration to make its mask, which
only enters when pixels are turned into mm². So the rig's own code, unchanged, runs on a Helios
image. A Helios image is one whole tray, which is exactly the unit `grow_from_cores` expects.

**The two cameras are not alike, and that is the point.** Helios comes close to each tray, centres
over it and lights it the same way every time; it gives one instant. The rig photographs twelve
trays at once from a fixed height, under whatever light the chamber has, every 60 s. No result
here says which is right: neither is a known answer (35, *Helios is not truth*).

**Units.** One row per plant cell per camera pair: 7 trays x 19 plant cells x 2 dates (6 and 12
November 2026) = 266 rows, less the exclusions below. Cell A1 holds the tray tag and no plant.

**Three methods, each run on both cameras.**

| Method | What it is |
|---|---|
| Fixed green cutoff | `ExGSegmenter`, the cutoff the app uses |
| Grow from leaf cores, threshold per image | `grow_from_cores` as the rig runs it: it sets its lower cutoff from each image's own soil level |
| Grow from leaf cores, one threshold on both | the same, with `lower_cutoff` forced to one value for both cameras |

The third exists because the second makes a different decision on each camera: Helios's lighting is
not the rig's, so the soil level it finds is not the same. Running both separates "the cameras
differ" from "the method reacted to the lighting differently". Which of the two is the fairer
answer to the researcher's question is not decided here; both are reported.

**Which rig photos.** Helios is one instant and the rig is every minute, so the scan is bracketed:
the last lit, not excluded photo **before** the tray's tag stops being seen, and the first lit, not
excluded photo **after** it is seen again (35.1 gives these times). The plant is carried out,
scanned and carried back between the two, so the difference between them bounds how much the
handling and the 20 to 45 minutes moved the leaves.

**Scale.** Helios: the tray tag, 39.95 mm (35.1). Rig: the app's own mm² per pixel for that cell.
The tag sits about 2 mm below the soil, so a Helios area reads large by an unmeasured amount that
grows with plant height (35.1, 35.2); no correction is applied.

**Declared outputs, per cell per method.**

| Output | What it is |
|---|---|
| Helios area | mm² |
| rig area before | mm² |
| rig area after | mm² |
| Helios / rig before | the camera difference |
| Helios / rig after | the same, the other side of the trip |
| rig after / rig before | what the handling and the wait moved |

**Pooled, per method:** n, median, range and standard deviation of each of those three ratios.

**One fairness check.** On the nine plants that have hand outlines on both cameras (35.2), each
method's area divided by the outline on its own camera. If a method sits closer to the person on
one camera than on the other, part of any camera difference is the method, and this says how much.

**Excluded, and the reason said per row:** cells the app marks (leaves over other cells, soil
hidden, light changing); cells with no plant; and tray tag 7's cells, which hold the known-area
squares of section 24.4. Tray 7's squares are reported apart, as flat targets of known area, not as
plants.

**Pictures.** Three, decided before the run (Aaron, 2026-11-29):

- **A.** Helios / rig against plant size, one panel per method. Does the difference depend on size,
  and does the method change the answer?
- **B.** Per plant, a line from the rig's before area to its after area with the Helios area marked
  on it. A Helios value inside that line means the cameras agree within what the trip did.
- **C.** A tray map: each tray's 4 x 5 cells coloured on a diverging scale with the neutral at "the
  cameras equal". Helios sees every tray the same way, so a pattern by position is the rig's.

**Declared not to be outputs.** Which camera is right. Any plant height. Any correction applied
anywhere. Any pass mark: none is set in advance, as in 35.

**Raw data.** `experiments/round3-helios/camera_compare.py`, `camera_compare.csv` (one row per cell
per method), and the figures in `docs/figures/35.3/`.

#### 35.3 results: the rig's segmenter does not transfer to a Helios picture (2026-11-29)

**The declared outputs are not reported, and this says why.** The run was made as 35.3 sets out:
the rig's two segmenters, unchanged, over all 14 Helios pictures and over the rig photo before and
after each scan, 2,394 rows. The ratios, medians and ranges declared there are **not** given,
because the masks they would be worked out from are plainly wrong. Figure 35.3-a.

**The rig side is right, which is how we know the fault is on the other side.** Run against the
app's own stored readings for the same photos and cells, this runner reproduces them: the fixed
green cutoff on 495 of 495 cells, worst case 0.01%; grow from leaf cores on 509 of 523, median
0.0000%. The 14 that differ are every cell of one tray in one photo (tray tag 1, capture 32330),
where the app's own soil level landed at +0.045 instead of the usual -0.145 and its cutoff at
+0.115 -- the behaviour section 39 describes. So the rig column of this comparison is the app's own
numbers.

*A trap worth recording.* The app takes a photo's scale from the **rebuilt twin** of its
calibration, not the calibration named on the photo (`calibration_store.twin_of`, #286). Reading
the named one instead makes every rig area about 2.8% large, uniformly, which looks exactly like a
real finding. Experiment 18's photos name `20261022T072523939958`; their scale comes from
`20261026T153214381640`.

**What the rig's segmenters do on a Helios picture.**

| Method | On a Helios picture |
|---|---|
| Fixed green cutoff | marks the **whole blue mat** as plant: about ten times too many pixels per tray once the two scales are allowed for. One piece that size is then given wholly to one cell, so that cell reads thousands of mm² and its neighbours read nothing (113 of 266 cells read exactly 0) |
| Grow from leaf cores, either variant | marks **almost nothing**: most plants are missed outright, about a third of the pixels the rig finds for the same plants |

**Why, measured on the nine hand-outlined plants (35.2).** The outlines say exactly which pixels
are leaf, so the excess green of leaf and of mat can be read off rather than guessed:

| Camera | leaf, median of 9 | mat, median of 9 | leaves greener than their own mat |
|---|---|---|---|
| The rig | +0.081 (+0.057 to +0.123) | -0.111 (-0.125 to -0.094) | **9 of 9** |
| Helios | +0.119 (+0.102 to +0.147) | +0.140 (+0.122 to +0.163) | **1 of 9** |

**On a Helios picture the mat is greener than the leaves.** The rig's cutoff of 0.1 sits inside
the rig's own gap of 0.19 between leaf and mat. In a Helios picture there is no gap to sit in, so
**no cutoff exists** that separates them: set it low and the mat is counted, set it high and
nothing is. Re-tuning it to 0.36, the value that keeps the same distance above Helios's own mat
that 0.1 keeps above the rig's, marks nothing at all (figure 35.3-a, right).

**White balance does not rescue it (Aaron, 2026-11-29).** Putting a Helios picture on the rig's
colour response, the rig as the set point, was tried: one gain and one offset per channel fitted
through two objects that are physically the same in both pictures and clipped in neither, the tray
tag's black pattern and the blue mat. It fails twice over.

- The fit is ill-posed. Helios's mat holds almost no red (4.8) where the rig's holds 51.2, while
  the two tag blacks are nearly equal (52.5 and 62.7), so the red channel is fitted through two
  points 48 apart that run the wrong way. The tag's white plate, held back from the fit as a check,
  comes out at (100.8, 458.2, 384.1) against the rig's (254.4, 250.5, 254.7).
- It makes the separation worse, not better. After the fit the leaves fall to -0.27 to -0.91
  excess green, further below the mat: **0 of 9** the right way round, against 1 of 9 before.

The rig's white plate reads 254 or more on some trays, so it is clipped and cannot be fitted
through either. The two cameras' responses are not related by a per-channel gain and offset.

**What this means.** Excess green measures green against red plus blue, and Helios's lighting
renders the mat as a saturated cyan that scores high on exactly that. This is a property of the two
instruments, not a tuning constant: **the rig's plant finding cannot be run on Helios pictures, with
or without a white balance.** The question "the same segmenter on both cameras" cannot be answered
from these images in that direction.

**What does answer the question.** Section 35.2, the part with no segmenter in it: a person's
outline on each camera's own picture of the same plant. The two cameras agree to 1.2% on a flat
object of known area and differ by 5.0% on real plants, the gap being plant height.

**Next, and the reason this stays open (Aaron, 2026-11-29).** The mirror of this run: **the Helios
researcher's own method on the rig's photos.** It needs nothing from the rig but the images, it
runs on the camera his method was tuned for being the one it was not tuned for -- the same test as
this one, the other way round -- and together the two halves separate the camera from the method.
Issue #589.

**Covers / does not cover.** Seven trays, two dates, one chamber, one Helios pipeline's output
images. Nothing here says which camera is better, and nothing says Helios's own method is wrong:
only that the rig's does not transfer to its pictures. The leaf and mat colours are medians over
nine hand-outlined plants of one species at one size.

**Raw data.** `experiments/round3-helios/camera_compare.py`, `camera_compare.csv` (2,394 rows,
kept although the ratios are not reported), `white_balance.py`, `exg_probe.py`, `exg_after_wb.py`,
`mask_look.py`, `fig_transfer.py`, `bracket.json`.

![Our green cutoff on our camera, on Helios, and re-tuned for Helios](figures/35.3/segmenter-does-not-transfer.jpg)

*Figure 35.3-a. One tray on 12 November 2026, plant found by the rig's fixed green cutoff shown in
magenta. **Left:** the rig's own photo, turned a quarter turn so it lies the same way as the others;
every plant is marked and no mat is. **Middle:** the Helios picture of the same tray, same code,
same cutoff: the whole mat is marked and the plants are lost inside it. **Right:** the same Helios
picture with the cutoff raised to 0.36, which keeps the same distance above Helios's own mat that
0.1 keeps above the rig's: nothing at all is marked. There is no value in between that works,
because the mat is greener than the leaves in this camera.*

## 36. Blue mats laid round real plants: the step in plant area (issue #358, method written 2026-11-13, before any area was read)

**Label: development check.** Section 24.4 found that a blue mat under a flat green square changes
every rule's area at the square's edge: 13 to 24% on a 10 mm square, 1 to 3% on a 55 mm one. Those
squares were mint, not leaf colour, and sat on grey backing, not soil, so the size of the step on a
real plant is not known. Researchers lay mats when their protocol needs them (Aaron, 2026-11-05), so
the step cannot be avoided, only kept small and marked. This section measures it on potato plants
on soil.

**Questions.**

1. When a mat is laid round a plant, how much does that plant's area change, by the fixed green
   cutoff and by grow from leaf cores (core 0.07, as in the app since #363)?
2. Does the change depend on the plant's size? (Left open, see below.)
3. Does a mat change the tray's soil level, from which grow from leaf cores sets its lower cutoff
   for every plant on the tray, and so the areas of plants without a mat?
4. Do mat, soil and leaf stay apart by colour on these photos, so the rig could find a mat later?

**The event, already in the photos.** Researchers laid mats on every plant tray of production
experiment 18 (Potato Plants v001) on 2026-11-06: the first mat at 09:10 local, the last by 10:19
local (Aaron, 2026-11-13), that is 08:10 to 09:19 UTC. No session is needed: the rig's own photos,
one a minute, hold the step. All plants were of similar size that day (Aaron), so question 2 cannot
be answered from this event and is left open. The mats were laid by pulling each plant through a
slit and pinning the mat, so the leaves were handled: this is the protocol event as researchers do
it, not a mat slid under a plant that was not touched.

*When each tray got its mats* (development check, 2026-11-13, before any area was read). Per photo
and tray, the share of blue pixels inside the tray's saved outline (bare soil about 0.1 to 0.2, a
matted tray about 0.9) and of glove green, on the gallery's screen copies
(`experiments/358-blue-mats/code/timeline.py`, figure `docs/figures/36/timeline.png`):

| Tray | Mats laid (UTC) | Bare with lights fully on (UTC) |
|---|---|---|
| 2 | 08:11 to 08:19 | none: lights off until 08:02, coming on until 08:30 |
| 1 | 08:28 to 08:32 | none |
| 3 | 08:34 to 08:40 | 08:30 to 08:33 |
| 6 | 08:42 to 08:47 | 08:30 to 08:41 |
| 4 | 08:48 to 08:54 | 08:30 to 08:47 |
| 5 | 08:59 to 09:02 | 08:30 to 08:58 |

The rig marked a person at the table from 08:33 to 09:14 UTC. From 09:30 to 10:16 UTC the plant
trays' tags were not read (exposure 3118 and then 2390 µs, against 4105 to 4365 µs before and
after), and at 10:16 to 10:20 UTC the trays were moved to new table locations.

**Photos used.**

- *Before:* each tray's bare photos from 08:30 UTC to its first mat, leaving out photos with a
  glove over the tray. Trays 1 and 2 have none and are reported only after.
- *After, near:* 09:14 to 09:28 UTC (about 15 photos), all trays matted, nobody at the table.
- *After, later:* 10:21 to 10:50 UTC (30 photos), after the trays were moved, as a check that the
  near window is not a passing state.
- *Controls:* while one tray is matted, the trays still bare are its controls; their change over
  the same minutes carries growth, leaf movement and the person at the table.

**What is worked out, per cell of trays 3, 4, 5 and 6.**

1. *Area.* By the fixed green cutoff and by grow from leaf cores, read the way the app reads them:
   production's own cell readings once the Reprocess of experiment 18 (#410) has given every photo
   of that day its cells, or the app's code run on copied stills if it has not. Mean area before and
   after, the change in percent, and the photo-to-photo spread (sd as % of the mean) on each side.
2. *The mat's own step.* Each cell's change minus the mean change of the still-bare trays' cells
   over the same minutes, where such trays exist (trays 3, 6 and 4; tray 5 was the last). A change
   smaller than twice the cell's photo-to-photo spread is reported as not found, not as zero.
3. *Height.* The mat lies under the leaves; a leaf resting on it is raised by its thickness, about
   0.2% of area for 1.5 mm. No correction is made; the amount is stated.
4. *Soil level.* The tray's soil level (greenness histogram peak, as the app finds it) and the lower
   cutoff it gives, before and after.
5. *Colour.* (B - G) / (R + G + B) percentiles 1, 50 and 99 for mat, soil and leaf pixels of the
   same photos, as in 24.4.
6. *Pictures.* Each tray before and after, with each rule's outline in magenta.

**Limits (as planned).** One morning, four trays with a clean before, plants of one size; the
before windows are short for tray 3 (about 4 photos). The plants were handled while the mats went
down, so the step holds the handling as well as the mat. Says nothing about a mat laid later in a
plant's growth, a mat that is moved, or mats of another colour.

*Figures.* `docs/figures/36/timeline.png`: when each plant tray got its mats, from the blue share per
photo. `docs/figures/36/tray5-before-after.jpg`: tray 5 at 08:57 and 09:20 UTC, from the gallery's
screen copies, cropped to the tray's saved outline.

### 36.1 How much leaf the blue rule takes from the edge on a mat (method written 2026-11-16, before the run)

**Label: development check.** On the mat, the pixels just outside the grow from leaf cores outline
are green enough to count (greenness +0.02 to +0.05 against a cutoff of -0.045) and are left out
only because blue is a little above green (tray 5, B1 and B5, `code/edge_colour.py`). On soil the
outline follows the leaf edge (Aaron, 2026-11-16, looking at the close-ups); on the mat it runs
inside the leaf. This measures how much of the drop those pixels make up.

**Method.** The app's `grow_trays`, unchanged but for the blue margin (a pixel is blue when its
blue exceeds its red and its green by more than the margin; the app uses 0), on the six copied
stills of 36 (trays 3, 4, 5, 6; their before still, 09:20 and 10:30 UTC). Variants: blue margin 0
(the app), 5, 10, 20, and no blue rule. Per tray and variant: plant pixels, and the change from the
tray's before still (read at margin 0). Pictures of 5.B1 and 5.B5 for each margin, so a person can
say at which margin the outline follows the leaf on the mat and does not spread onto it.

**Limits (as planned).** One still per window, four trays; the before still is one photo, so a
change within about 3% (the photo-to-photo spread) is not a difference. Not a choice of a new
margin: that needs the reference set of section 33 and the tray plastic.

### 36.2 Results of 36 and 36.1 (2026-11-16)

**Label: development check.** Areas are production's own cell readings after the Reprocess of
experiment 18 (#410), which reached these photos on 2026-11-16; read only through the API. The
masks drawn for the pictures and for 36.1 were made again on the controller from six copied stills
with the app's `grow_trays`; on all 12 tray photos they match production's saved pixel counts
exactly (the fixed cutoff within 3 px on one).

**How it differed from the method.**

- *Controls.* No tray stays bare from another tray's before window to 09:14 UTC, when every tray
  is matted, so bare trays cannot serve as same-minutes controls. Instead the drift of a cell where
  nothing was done was measured: bare cells within their before windows, matted cells from the near
  to the later after window.
- *Before windows per cell.* The mats went down cell by cell. Judged per cell (blue share of each
  cell, `code/cell_timeline.py`), two cells of tray 3 (C1, D1) were matted at 08:32, one of tray 6
  (D5) at 08:37 and one of tray 5 (A5) at 08:58, inside their tray's before window. The table below
  uses each cell's own window: from 08:30 to 2 minutes before its own mat, leaving out photos with a
  glove in the cell.
- Trays 1 and 2 are not used: they were matted while the lights came on.

**Change in each cell's area, 09:14 to 09:27 UTC against its own before window** (median over the
19 plant cells of each tray; pooled is the tray's summed area):

| Tray | Before photos per cell | Grow from leaf cores | Pooled | Photo spread before | Fixed green cutoff | Its photo spread before |
|---|---|---|---|---|---|---|
| 3 | 1 to 5 | -15.4% (-46.7 to +2.7) | -14.8% | 3.6% | +27.4% | 15.7% |
| 6 | 6 to 13 | -34.1% (-74.1 to -16.8) | -32.8% | 4.6% | +9.4% | 9.4% |
| 4 | 14 to 19 | -24.0% (-43.6 to -7.8) | -22.7% | 2.2% | +31.8% | 12.0% |
| 5 | 24 to 27 | -20.7% (-45.9 to +3.5) | -22.3% | 3.2% | +39.7% | 14.0% |

Photo spread is the median over a tray's cells of the sd of a cell's area across its before photos,
as % of its mean (from the tray-wide windows of `code/steps.py`). The plants were 97 to 154 mm²
(median per tray, grow from leaf cores, on soil).

- *Grow from leaf cores* falls by 15% to 34%, five to ten times its photo spread. In the later
  window (10:21 to 10:50 UTC, after the trays were moved) the fall is 8% to 22%. Matted cells
  gained 0.095% a minute between the two windows, bare cells 0.068% a minute before the mats;
  whether that is growth or leaves settling after the handling is not separated.
- *The fixed green cutoff* rises by 9% to 40%. Its photo spread on soil is 9% to 16%, and its bare
  cells drifted -0.58% a minute after the lights came on, so it cannot measure a step of this size
  here. On the mat its outline covers more of each leaf (`zoom-tray5.jpg`).
- *Soil level.* The tray's soil level was -0.125 to -0.165 before and -0.135 to -0.155 after; the
  lower cutoff it gives stayed at its floor, -0.045, on every photo. The mat does not move the cutoff,
  so it cannot change the areas of plants without a mat on the same tray (question 3).

**Why the edge is lost** (`edge-tray5.jpg`, 5.B1 and 5.B5). Aaron, looking at the close-ups
(2026-11-16): on soil the magenta outline traces the leaf edge very well; on the mat it runs inside
the leaf and misses a significant part of it at the edge. The pixels just outside the outline:

| Background | Distance outside | Median R G B | Greenness | Left out as |
|---|---|---|---|---|
| Soil, 08:57 | 1 px | 95 69 57 | -0.059 | not green enough (100%) |
| Mat, 09:20 | 1 px | 58 71 75 | +0.046 | blue (98%) |
| Mat, 09:20 | 2 px | 57 72 80 | +0.019 | blue (99%) |

(5.B1; 5.B5 is the same.) On the mat these pixels are green enough to count (cutoff -0.045); their
blue is a little above their green, and the "not blue" condition alone leaves them out. They are
leaf edge with mat colour mixed in, by the pixel straddling the edge and the lens's blur. On soil
the mix is never blue.

**36.1, blue margin.** Plant pixels per tray, change from the tray's before still at margin 0:

| Tray | On soil, margin 20 | Mat 09:20, margin 0 (the app) | Margin 5 | Margin 10 | Margin 20 | No blue rule |
|---|---|---|---|---|---|---|
| 5 | +0.3% | -23.1% | -15.7% | -8.7% | +1.9% | +8.0% |
| 4 | +2.3% | -23.6% | -16.5% | -10.2% | -0.4% | +6.0% |
| 6 | +0.8% | -35.2% | -28.4% | -22.2% | -12.3% | -8.2% |
| 3 | +20.4% | -9.7% | -1.5% | +6.1% | +16.7% | +17.7% |

Aaron, looking at 5.B1 and 5.B5 for each margin (`margin-tray5-B1.jpg`): on the mat, margins 10 and
20 follow the leaf edge best; no blue rule is very bad (it spreads onto the mat).

- *Trays 4 and 5:* the lost edge is the whole fall: at margin 20 the area on the mat is within 2%
  of the area on soil.
- *Tray 6:* cells A2 to A5 still read 21% to 47% low at margin 20, while most of its other cells
  come back within about 10% (`cells-tray6-m0-m20.jpg`). Less leaf shows after the mat. Aaron: the
  leaves were definitely disturbed by the installation of the mats.
- *Tray 3:* on soil, margin 20 adds area only in C1 and D1, which were already matted at 08:32
  (`cells-tray3-m0-m20.jpg`). Without them, its 17 other cells read a median of 11% more on the mat
  than on soil at margin 20. Why is not known: its only before photos are 08:30 to 08:33, the first
  minutes after the lights came fully on; margin 20 may count some mat; or the handling may have
  spread its leaves.

**Colour** (question 4; (B - G) / (R + G + B), percentiles 1, 50, 99; every plant cell of the four
trays on the six stills, `code/masks.py`): leaf (grow from leaf cores mask) -0.177, -0.079, 0.000;
mat +0.012, +0.235, +0.346; soil -0.061, -0.027, +0.268 (its upper tail is tray 3's C1 and D1,
matted at 08:32, taken as soil). Mat and leaf do not overlap, so the rig can find a mat by colour.

**Findings.**

1. Laying blue mats lowered plant area by grow from leaf cores by about a fifth (21% to 24% on the
   two trays with clean evidence), with no change in the plants. Nothing on the page says why: harm
   1 of CLAUDE.md.
2. The cause is the "not blue" condition, which cuts the leaf's edge pixels on a mat. A margin of
   10 to 20 keeps them (Aaron's judgement on the pictures). Not yet a choice of margin: that needs
   the reference set and the tray plastic (#424).
3. The handling of the plants when the mats go down changes what the camera sees, by up to 47% in
   single cells of one tray. That part is real for the camera and no rule removes it.
4. Mat and leaf separate by colour, so the event can be found and marked (#424).

**Limits of the evidence.** One morning; four trays with a clean before, one with only 1 to 5
before photos; plants of one size (97 to 154 mm²), so question 2 stays open; the margins were tried
on one still per window; tray 3 unexplained. The mats were laid as researchers lay them, so the
step holds the handling as well as the colour.

*Figures* (`docs/figures/36/`): `zoom-tray5.jpg`, tray 5 B1 and B5 on soil (08:57) and on the mat
(09:20), grow from leaf cores in magenta, fixed cutoff in red, 3 times enlarged; `edge-tray5.jpg`,
the same with the 6 px band outside the outline marked by why it is left out (red blue, white not
green enough); `margin-tray5-B1.jpg`, B1 at each blue margin; `cells-tray6-m0-m20.jpg` and
`cells-tray3-m0-m20.jpg`, the cells that change most, margin 0 magenta, margin 20 red.

*Raw data.* `experiments/358-blue-mats/data/` (`per_cell_own_window.csv`, `per_cell.csv`,
`per_cell_photo.csv`, `soil.csv`, `cell_timeline.csv`, `timeline.csv`, the summaries); scripts in
`experiments/358-blue-mats/code/`. The photos stay in experiment 18's folder on `ac-testing`.

## 37. Production: grow from leaf cores for every photo of experiment 18 (issue #410, method written 2026-11-13, before the run)

**Label: development check.** Production (`ac-testing`) is moved from main d1742e7 to main 75f20e4
(#409, #414, #415) and its running experiment 18 ("Potato Plants v001", photos from 22 Oct 08:41
UTC) is reprocessed, so every read photo carries plant area by grow from leaf cores (section 34)
beside the fixed green cutoff, per tray and per cell. It is an operation, not a measurement of
plants: what is measured is how long it takes, whether it disturbs the running experiment, and
whether the numbers that should not change stay the same. The rehearsal on development (#410,
2026-11-12 to 13: 13,015 photos in 13 h, about 3.6 s per photo, 0 failed, new photos read 30 s after
being taken) set the plan.

**State before (read-only, 2026-11-13 06:58 UTC).** Production on d1742e7, clean tree, rig.db
version 25 (75f20e4 is also version 25: no migration, and going back to d1742e7 needs no database
restore). Experiment 18 running: 31,580 photos, 21,663 read for trays, 9,917 with no trays found
(the lights-off photos), 1,596 with grow from leaf cores (read since d1742e7), 6,641 with cell
readings (since 6 Nov). Free: 696 GB disk, 10.5 GB memory.

**When.** At the start of the chamber's lights-off period (00:28 to 08:01 UTC on every recent night),
on the night of 13 to 14 November, approved by Aaron. Start no earlier than 00:30 UTC, no later than
02:00 UTC; lights off is confirmed first from the last 2 photos (exclusion "lights off"). Lights-off
photos are not measured, so the restart costs no measured photo.

**Steps.**
1. rig.db is copied with sqlite's backup through a read-only connection into
   `/var/lib/npec-rig/backups/before-promote-75f20e4-<UTC time>/rig.db`, checked with
   `pragma quick_check`, and copied to the controller (`~/prod-backups/`). This copy is also the
   "before" for the checks.
2. `git merge --ff-only 75f20e4`; the server is stopped with SIGTERM about 30 s after a photo
   (photos at second :53), and relaunched once its process has gone (CLAUDE.md recipe).
3. Checks: health 200, the About page shows 75f20e4, the next photo is taken on time and read.
4. Reprocess of experiment 18 through the API, watched about every hour.

**Measured while it runs.** Photos done, total and failed, and photos per minute; after lights on
(08:01 UTC), the delay from taking each new photo to its tray reading (`tray_read.read_at` minus
`capture.taken_at`; rehearsal about 30 s; worrying above 5 minutes); the app's memory and free
memory; free disk; tracebacks in the server log.

**Checks after it finishes** (read-only, against the copy of step 1):
- photos of experiment 18 read for trays, and how many carry grow from leaf cores (any without are
  listed with their tray status);
- the fixed green cutoff's tray areas (`tray_reading.area_mm2`) equal the copy's for every photo and
  tray that existed before: differences above 0.01 mm2 are counted and examples listed;
- photos before 6 Nov now have cell readings (count);
- 3 photos (22 Oct, 1 Nov, 12 Nov) through the Gallery's tray API: both methods present;
- a readings-only export of experiment 18: its time, and the columns
  `plant_area_grow_from_leaf_cores_mm2` and `plant_area_fixed_green_cutoff_mm2`.

**What it does not cover.** Whether grow from leaf cores is right on these photos (section 34 and
33.1); photos not read for trays (lights off) get no area by either method.

### 37.1 What was done, and how it differed from the method (2026-11-14 to 17)

All times UTC; Dutch time is one hour later.

- **No promotion and no restart.** At 00:31 on 14 Nov production was not on d1742e7 as planned: it had been
  promoted to main a6632d6 on 13 Nov at 10:00 (#416, approved by Aaron). a6632d6 holds 75f20e4 plus
  the Experiments page speed fix (#420: dwell and scheduler code only, no migration, Reprocess code
  unchanged). So steps 2 and 3 were not needed; the session stopped and asked. Aaron approved starting
  Reprocess on a6632d6 as it ran, with no restart (server PID 2834027, up since 13 Nov 09:59).
- **Lights off confirmed** at 00:31 (photos at 00:29:53 and 00:30:53 carry "lights off").
- **Backup** at 00:31:44: `/var/lib/npec-rig/backups/before-reprocess-410-a6632d6-20261114T003144Z/rig.db`
  (1.26 GB, sqlite backup through a read-only connection in 37.5 s, `quick_check` ok, version 25), copied
  to the controller at `~/prod-backups/before-reprocess-410-a6632d6-20261114T003144Z/rig.db`.
- **Reprocess started at 06:38:55 on 14 Nov**, not at about 00:35: the approval came then. So only its
  first 1 h 22 min ran in the dark of the first night.

### 37.2 Results (development check)

**Time.** 33,001 photos (every photo of experiment 18 up to the start) from 06:38:55 on 14 Nov to
06:41:30 on 17 Nov: **72 h 3 min, 7.9 s per photo on average**. The rate depended on the photo and the
hour (10-minute samples): photos with trays 4.5 to 6 a minute with the lights on and 7.5 to 10 a minute
in the dark; lights-off photos (no trays) about 13 to 15 a minute. Photos from early November were the
slowest (they gain cells and the plants are larger). The rehearsal on development (3.6 s per photo,
13,015 photos with fewer cells) was half as long per photo; the 31-hour estimate of #410 was therefore
too short.

**New photos while it ran.** 4,322 photos were taken, no interval over 70 s, none missed. Read for trays:
2,969 photos with the lights on, delay from taking to reading median 28.4 s, 95th percentile 32.0 s,
largest 48.5 s; 1,352 lights-off photos, median 10.4 s, largest 17.1 s. None over 5 minutes (the limit
set before the run). One photo was not read (below).

**Memory and disk** (10-minute samples, `data/progress.tsv`). App 0.42 to 1.58 GB; at least 10.0 GB of
16 GB available throughout. Free disk went from 687 to 665 GB, which includes 3 days of new photos; the
mask folder is 3.2 GB in all.

**Failures: 26 photos**, from the server log (`data/reprocess_failures.txt`):
- 24 photos taken while the lights went off or came on (00:28 or 08:00 after the 25 Oct clock change,
  23:28 or 07:00 before it, and 3 more on 26 and 27 Oct during longer changes). Plant areas could not be
  worked out again, so Reprocess kept the saved ones (`ReadingWorse`, the safeguard of #409). Their fixed
  green cutoff areas are unchanged; they have no grow from leaf cores area.
- 2 photos where Reprocess gave up waiting 10 s for the database ("database is locked") while it saved:
  photo 28262 (9 Nov 14:59) had already saved its trays and cells with both methods and is complete;
  photo 30763 (11 Nov 08:39) kept its earlier reading (fixed green cutoff areas and cells, no grow from
  leaf cores).

**Database locks.** Reprocess's writes also held up the app's other writes: the scheduler's "last tick"
could not be saved 4 times (no effect), and one new photo, 37400 (15 Nov 23:16:54, lights on), has the
status "read failed" and no tray areas. The photo itself is kept and can be read again (#431).

**Checks against the backup** (`code/final_checks.py`, output `data/final_checks_2026-11-17.txt`):
- **Fixed green cutoff unchanged:** for all 22,652 photos read before the backup, every photo's tray
  areas (264,131 with an area) equal the backup's; largest difference 0.0 mm2, no photo with a different
  number of trays. (The check compares each photo's sorted list of tray areas; it was first run with the
  backup against itself and gave no difference.)
- **Grow from leaf cores:** 25,528 of the 25,621 read photos carry it on every tray. Of the other 93:
  37 lack it on one tray only, and each such tray is "tag only" (a tag seen with no tray), which has no
  fixed green cutoff area either; 54 are lights-off photos with no grow from leaf cores at all (the 24
  failures above and 30 more that Reprocess passed without an error; why these 30 have no grow from
  leaf cores area was not looked into); 1 is photo 30763 above; 1 is photo 30983 (11 Nov 12:19,
  exposure 36,532 us at gain 2.0, a dark photo) with no area by either method, before and after.
- **Cells:** read photos before 6 Nov with cell readings went from 0 to 14,681 of 14,711; the 30 without
  are lights-off photos. Of the experiment's 5,409,338 plant cells, 5,409,110 have a grow from leaf
  cores area.
- **Gallery** (`GET /api/captures/trays/<path>`), photos of 22 Oct, 1 Nov and 12 Nov at 12:00: each lists
  `area_methods` "Grow from leaf cores" and "Fixed green cutoff", and its trays and cells carry both.
- **Export: failed, and stopped the app.** The readings-only export of experiment 18 (export 12, part 0
  estimated 120 MB) was started at 06:50:20 on 17 Nov. Part 0 is built whole in memory before any byte
  is sent; after 983 s with nothing received, the kernel's out-of-memory killer stopped the app at
  13.0 GB (`dmesg`). The camera stopped with it: the last photo was 07:05:58. Aaron approved a relaunch
  on a6632d6 (07:08:29, PID 3272801); the next photo was taken at 07:08:40 and read 8 s later. Two
  photos were missed, both in the dark. The export columns were therefore not checked. #430 holds the
  cause and fixes; until then experiment 18's data is not exported on production.

**What it shows.** Grow from leaf cores now stands beside the fixed green cutoff on every read photo of
experiment 18 that can be measured, from 22 Oct on, and the fixed green cutoff's numbers did not change.
Reprocess on production can run for days beside a running experiment without missing or delaying a
photo beyond 49 s, but its database writes can block other writes for more than 10 s.

**Limits of the evidence.** One run on one rig. Times depend on what else the Pi did (the Experiments
page, other sessions' reads). The areas themselves are not checked here: their accuracy is sections 33
and 34. The export of the data could not be checked (#430).

**Raw data.** `experiments/410-production-reprocess/` (`code/`: the status, progress logger and check
scripts; `data/`: `progress.tsv`, `final_checks_2026-11-17.txt`, `reprocess_failures.txt`). Server logs on
`ac-testing`: `/tmp/npec-rig-server-20261113T095920Z.log` (to the crash) and
`/tmp/npec-rig-server-20261117T070829Z.log` (after the relaunch).

## 38. Plant area per cell over the whole Round 2 run, against the photo-to-photo change (issue #394, method written 2026-11-17, before any cell curve was looked at)

**Label: development check.** Section 16.9 measured how much a cell's area changes from one photo
to the next (a median of 3 to 4 mm², 6 to 9 Nov, fixed green cutoff only) but had cells for the
last 3 days only. Growth shows over hours and days. This section asks, for each potato plant
(cell) on its own: does its growth show above the change from photo to photo, over the whole run?
It is the question behind every plant-area test (a treatment effect has to be found in this
noise).

**When this was written.** On 2026-11-17, after the Reprocess of experiment 18 (#410, log 37) gave
every read photo of the run its cells by both rules. Already seen before writing: the counts of
photos with cells (25,566, 22 Oct 08:41 to 17 Nov 00:28 UTC) and the cell table's columns. No cell
area of the run before 6 Nov had been looked at.

**Change from the issue's plan.** The issue planned to work the cells out again on the controller
from one photo per lit hour, because production had no cells before 6 Nov. Since #410 it has them
for every photo, so production's stored cells are used, all of them (Aaron, 2026-11-17). The
check that the controller's numbers match production's is then not needed and is dropped.

**Data.** A slim read-only copy of production's `rig.db`: experiment 18's photos, reads,
exclusions, app starts and camera events, its tray readings, and the cells of trays 1 to 7
(`experiments/round2-cells/extract.py`). It is read in its own process on production, not through
the app (so the export memory problem of #430 does not apply), and nothing is written there. The
copy's time is given with the results. Photo 37400, which #431 left unread, is simply not in it.

**Both rules.** Each cell's area by the fixed green cutoff (`area_mm2`) and by grow from leaf cores
(`grown_area_mm2`), reported side by side under those names.

**Usable photo for a cell.** Rules 1 to 9 of 16.9 for each photo (read, no exclusion `lights off`,
`light changing` or `visit`, outside the shuffle windows, not the 17.12 duplicates); the tray
`placed`, with none of the warnings `no tag`, `tag seen, tray not found in the photo` or `two tags
in one tray outline`; the cell holds a plant. A cell's area of 0 is the app's "missing" (no plant
counted) and is kept as 0 in the medians, so an hour whose median is 0 is shown as missing. Photos
with `over_other_cells` for that rule are kept and marked. Trays 1 to 6 over the whole run; tray 7
until 5 Nov 11:00 UTC, when the green squares were laid on it (24.4).

**What is worked out.**

1. *Photo-to-photo change*, per rule: 16.9's undisturbed cell pairs, now over the whole run, by
   cell size, with the same size bands as 16.9 (median, 95th percentile, root mean square of the
   change in mm²). Pairs across an app restart before 2 Nov 16:19 UTC are left out from the 16.9
   sidecar list; from then on from `app_start`.
2. *Hourly median*, per cell and rule: for each UTC hour, the median of the usable photos, with
   their count and their spread (median absolute deviation, mm²).
3. *Hour to hour*: the change between a cell's hourly medians of two following hours with no
   shuffle between them, in the same slot, by size as in 1. Set beside 1, it answers the issue's
   open point: whether one photo per hour would do, or the median of each hour is needed.
4. *Day to day growth*, per cell and rule: for each chamber day (Dutch local time), the median of
   its hourly medians; growth is the change from the previous day. Set beside the hour-to-hour
   change at that size (3), as a ratio, per cell and day. No ratio is set as the line between
   "shows" and "does not show"; the table gives the spread of the ratios by day and by size.
5. *Pictures.* Per tray, one small chart per cell: every usable photo (faint dots), the hourly
   medians (line), both rules, against time. Marked on every chart: the shuffles (shuffle record),
   the mats laid on 6 Nov 08:10 to 09:19 UTC (36), and any change of photo quality read from the
   photos' own records.
6. *Cell names* (#391). A tag moved across the middle of its tray swaps the cell names with no
   warning. The charts are looked at by eye for its sign: at one shuffle, two or more cells of a
   tray stepping to each other's areas. Reported, not tested.

**Limits (as planned).** One run, potato only, one segmenter per rule and neither tuned for
sprouts. No true area is known for any plant. Leaf movement counts as noise and leaves covering a
neighbour's cell are only marked. The mat step of 6 Nov (36) lies inside the run for every plant.
The early sprouts read near the empty-tray floor of about 1 to 4 mm² (17.4). The cell names rest
on the tags staying in cell A1, which is not checked (#391).

### 38.1 Results (2026-11-17)

**Data and scripts.** The slim read-only copy of production's `rig.db`, made 2026-11-17 from 07:57:27
to 07:58:57 UTC: experiment 18, 37,398 photos from 22 Oct 08:41 UTC on. The run goes on after it:
the researcher is still harvesting and data is still being gathered (Aaron, 2026-11-17), so these
are results to that time. Scripts in `experiments/round2-cells/` (`extract.py`, `cells.py`,
`charts.py`); the tables in `experiments/round2-cells/data/`. The copy and the hourly table stay in
`~/scratch/394-round2-cells/`, not kept; both are made again by the scripts.

**Check against 16.9.** In 16.9's window (6 Nov 12:28 to 9 Nov 10:40 UTC), with the fixed green
cutoff, the new script finds 301,948 undisturbed cell pairs on trays 1 to 6, median change 3.63
mm². 16.9 found 352,279 on trays 1 to 7, a median of 2.7 to 4.2 mm² per tray; six sevenths of its
count is 301,953.

**Differences from the method.**
1. `tray_reading.slot` is empty since the re-read of 2 November, so the slot is the nearest slot of
   the calibration's layout to the tray's stored centre, as in 16.9 (`cells.nearest_slot`, the same
   rule as `tray_placement.nearest_slot`).
2. **No record of moves after 9 Nov.** The shuffle record ends with shuffle 12 (9 Nov). From then
   on the researcher harvests and moves plants as needed, with no record (Aaron, 2026-11-17). The
   rig's `visit` exclusion still applies, but a pair or an hour after 9 Nov 10:41 UTC may hold a
   move or a harvest. The charts shade this time.
3. **Photo quality** did not change: every photo of the run is JPEG 75, 4:2:0 (the older photos'
   empty columns mean the same). Nothing to mark.
4. 133 cells: 19 on each of trays 1 to 7. On 16 Nov 95 of the 114 cells of trays 1 to 6 still
   read; trays 2 and 3 read nearly nothing in every cell from 16 Nov (harvest, assumed, not checked).

**1 and 3. How much a cell's area changes** (root mean square of the change in mm²; undisturbed
pairs for one minute, following hours in the same slot for the hour columns; whole run, trays 1 to
6, tray 7 to 5 Nov 11:00 UTC; `data/photo_to_photo.csv`, `data/hour_to_hour.csv`):

| Cell area, mm² | Fixed green cutoff: 1 minute | One photo per hour | Hourly median | Grow from leaf cores: 1 minute | One photo per hour | Hourly median |
|---|---|---|---|---|---|---|
| 1 to 5 | 1.7 | 1.9 | 0.6 | 5.5 | 5.6 | 3.5 |
| 10 to 20 | 3.9 | 4.6 | 2.1 | 10.0 | 10.0 | 4.2 |
| 50 to 100 | 8.5 | 12.6 | 7.9 | 5.6 | 9.8 | 7.8 |
| 200 to 500 | 13.2 | 29.3 | 21.9 | 12.0 | 28.4 | 25.6 |
| 500 to 1000 | 18.1 | 42.4 | 32.8 | 20.1 | 44.5 | 41.2 |

- **Small plants (below about 20 mm²):** the hourly median changes a third to two thirds as much
  as one photo. The change there is from photo to photo, and the median removes most of it.
- **Larger plants (above about 100 mm²):** an hour's change is larger than a minute's, by 1.7 to
  2.4 times, and the median removes little of it. Something changes over the hour (leaves moving and the daily cycle
  seen in the charts, a rise through the day and a fall overnight in every grown cell). So one
  photo per hour does not do for large plants either; comparing the same time of day, or whole
  days, does.
- **Grow from leaf cores** changes less than the fixed cutoff from minute to minute at 20 to 500
  mm² (median 1.2 to 2.5 mm² against 3.3 to 6.5), with rare large jumps that lift the root mean
  square. At 5 to 10 mm² its change (median 13 mm²) is larger than the cells: it jumps between
  nothing and about 13 mm². It reads 10 to 40 mm² on sprouts where the fixed cutoff reads 1 to 5.

![How much a cell's area changes, by cell size](figures/38/noise.png)

*Root mean square change in a cell's area against the cell's size band, for one minute (circles),
one photo per hour (squares) and hourly medians (triangles), by rule. `charts.py`, from
`data/photo_to_photo.csv` and `data/hour_to_hour.csv`.*

**4. Does each plant's growth show?** Per cell, the median of each day's hourly medians, trays 1
to 6, 114 cells (`data/daily_growth.csv`):

| From, to (midday hours) | Grow from leaf cores: median area, mm² | Cells that grew | Fixed green cutoff: median area, mm² | Cells that grew |
|---|---|---|---|---|
| 23 to 30 Oct | 20 to 69 | 114 of 114 | 2 to 7 | 80% |
| 30 Oct to 5 Nov | 69 to 159 | 99% | 7 to 50 | 93% |
| 5 to 9 Nov (mats on 6 Nov) | 159 to 130 | 29% | 50 to 54 | 56% |
| 9 to 16 Nov (harvest time) | 143 to 241 | 67% (95 cells) | 55 to 146 | 72% (95 cells) |

- **Over a week, every plant's growth shows** by grow from leaf cores before the mats: 114 of 114
  cells grew from 23 to 30 Oct, 113 of 114 from 30 Oct to 5 Nov.
- **From one day to the next** (23 Oct to 5 Nov), a day's growth was a median 0.9 to 2.0 times the
  hour-to-hour change at that size by grow from leaf cores, and 76% to 98% of cells grew each day.
  By the fixed cutoff, whose sprouts read near the floor of 1 to 4 mm² (17.4), it was -0.5 to 3.2
  times, and 36% to 90% of cells grew.
- **13 to 15 Nov** both rules show strong growth: 92% to 100% of cells grew each day, 2.5 to 5.8
  times the hour-to-hour change. 16 and 17 Nov fall by both rules, in the harvest time.
- No threshold is set for when growth "shows" (16.4); the ratios are in `data/daily_growth.csv`.

**The blue mats (6 Nov) are inside every plant's curve.** Per cell, the median of 14:00 to 17:00 UTC
on 5 Nov against 10:00 to 13:00 UTC on 6 Nov (after the mats, the trays moved at 10:16 to 10:20),
with the same hours a day earlier (4 to 5 Nov) as the change with no mats:

| Rule | Change across the mats, median (10th to 90th percentile of cells) | Cells that fell | The day before |
|---|---|---|---|
| Grow from leaf cores | -29.7% (-45.3 to -17.6) | 114 of 114 | +14.7%, 20% fell |
| Fixed green cutoff | +33.6% (-16.9 to +96.2) | 23% | +42.7%, 11% fell |

- By grow from leaf cores, every plant's area fell when its mat was laid, by about a third, while
  the plants were growing about 15% a day. This is 36.2's step, now on all six trays: on a mat the
  rule loses the leaf's edge. **No area by grow from leaf cores after 6 Nov 08:10 UTC can be
  compared with one before it.** The fall from 5 to 9 Nov in the table above is the mats, not the
  plants. Growth within each side of the mats can be compared.
- By the fixed cutoff the step does not show against its own day-to-day change (as in 36.2, where
  it rose 9% to 40%). After the mats the two rules read nearly the same on most cells (charts).
- Researchers lay mats when their protocol needs them (36), so any experiment can hold such a
  step. The page does not mark it yet (#424).

**5. Pictures.** One chart per tray, one small chart per cell, both rules. Two are kept here; all
six and tray 7 are in `~/scratch/394-round2-cells/out/`, made again by `charts.py`.

![Tray 4, plant area per cell over the run](figures/38/tray4.png)

*Tray 4, one chart per cell laid out as the tray (A1 holds the tag). Faint dots: every usable
photo, fixed green cutoff. Lines: hourly medians, fixed green cutoff (blue) and grow from leaf
cores (orange). Grey: shuffle windows. Green line: mats laid. Yellow: harvest and moves, not
recorded. Log area axis, times UTC. `charts.py`.*

![Tray 1, plant area per cell over the run](figures/38/tray1.png)

*Tray 1, as tray 4. From 10 Nov its cells swing much more than tray 4's, in the harvest time.*

**6. Cell names** (#391). On all six trays, looked at by eye: at no shuffle do two cells step to
each other's areas; every cell's curve carries on across each shuffle. So no tag was seen to leave
cell A1 at a shuffle. This rests on the eye, and a swap of two cells of similar size would not
show.

**What it covers.** Experiment 18 on production, 22 Oct to 17 Nov 07:57 UTC, both rules as stored.
- Over a week, every plant's growth shows above the change from photo to photo and from hour to
  hour, by grow from leaf cores. Day by day it shows for most plants, about once to twice the
  hour-to-hour change.
- For plants above about 100 mm² the change within an hour is larger than within a minute; days or
  the same time of day should be compared, not single hours.
- The mats put a step of about -30% into every plant's area by grow from leaf cores.

**Limits of the evidence.**
- All the limits of 38 and of 16.9.
- After 9 Nov, moves and harvests are not recorded; changes then are not only growth.
- Leaf movement and the daily cycle count as change, not separated from the rig's own.
- The mat step is measured across one night (5 to 6 Nov), with growth taken from the day before.
- The run continues; these are results to 17 Nov 07:57 UTC.
- **Decision, not a measurement:** whether a day's growth of once to twice the hour-to-hour change
  is enough to find a treatment effect is Aaron's call.

## 39. Soil-green warning level on Potato Plants v001 (issue #373, method written 2026-11-17, before any soil level was read)

**Label: development check.** Grow from leaf cores sets each tray's lower cutoff from its soil level
(the peak of the tray's greenness histogram, blue and tag left out; sections 24.8 and 34). Soil that
turns green, from algae or a paler soil, brings the soil level up towards the leaves, and soil can
then count as plant with nothing on the page saying so (harm 1). Section 24.8 proposed a warning
"soil looks green" when the soil level is -0.04 or higher. That level is a decision from two soils
seen once (five greenish development trays at -0.035 to +0.005, production at -0.185 to -0.105),
not a measurement. This section checks it on one experiment over its whole length.

**Development photos are not available.** "development 002" (3 to 12 November) was purged on
npec-rig-01; its only copy, on npec-rig-02 (#418), no longer exists (Aaron, 2026-11-17). "development
rig" (28 October to 3 November) was purged without a copy (#389). The greenish development trays of
24.8 therefore cannot be looked at again, and this check covers production only.

**Questions.**

1. How does each tray's soil level move over experiment 18, from its first photo to now? Does it
   rise as the weeks pass?
2. On how many counted tray photos would the proposed level of -0.04 warn? On how many does the
   lower cutoff leave its floor of -0.045 (soil level above -0.115)?
3. Does the soil level agree with the eye: on which trays does the soil look green or show algae?

**Data.** Production's `rig.db`, read through a read-only connection (`mode=ro`) over ssh; nothing is
written on production. Experiment 18, every `tray_reading` with a soil level (`grown_soil_level`,
filled for every photo by the Reprocess of #410), on photos the app counts: an `exclusion` row with
no name, so not lights off, not light changing, not a visit. Days are UTC dates.

**Analysis.**

1. Per tray and day: the number of counted photos, the median soil level, its 5th and 95th
   percentiles. Per tray: the median of its first and last full day and the change between them.
2. Counts of counted tray photos with soil level at or above -0.04, and above -0.115, per tray.
3. *Pictures.* Every tray cropped from the counted photo nearest 11:00 UTC on three days: the first
   day with readings, 5 November (the day before the mats, section 36) and the last full day. The
   day and the soil level are written below each crop, outside the photo. Aaron says which crops
   show soil that looks green or algae (he is asked for the exceptions only). A tray named by eye
   that the soil level does not flag, or the reverse, is reported tray by tray.

**Decided after the results, with Aaron.** The warning level, and whether a warned tray's plant area
is hidden or only marked.

**Limits (as planned).** One rig, one soil, one experiment. Since 6 November blue mats cover most of
each plant tray's soil, so the soil level is read from the soil left between mats and leaves (section
36 found it unchanged by the mats on the morning they were laid). No development soil. Algae in
patches may leave the histogram's peak where it is while the patches still count as plant: question 3
is there to find that. The eye judgement is one person's.

*Raw data.* `experiments/373-soil-green/data/`, scripts in `experiments/373-soil-green/code/`.

### 39.1 Results (2026-11-17)

*Data.* 265,522 counted tray readings of experiment 18 (22 October 08:41 to 17 November 07:03 UTC),
read from production through a read-only connection after the Reprocess of #410; 484 readings of a
tray found without its tag are left out (no tray to name).

1. *Soil level over time, plant trays 1 to 6.* Daily medians -0.175 to -0.125 throughout, a rise of
   0.01 to 0.04 over the four weeks, every photo -0.215 to -0.085, except where the level jumps to
   +0.045 (point 2). Trays 7 to 12 hold no plants on any day (section 33): their "soil" is empty
   trays, black pots, tag sheets and targets (-0.285 to +0.045), and says nothing about soil.
2. *At or above -0.04, plant trays.* Tray 1: 3,438 photos (28 October 3, 9 November 405, 12 to 15
   November 714 to 776 a day); tray 5: 3 photos (16 November). Every one of them reads +0.045, the
   centre of the histogram's top bin below +0.05. No plant tray photo lies between -0.085 and +0.045.
   The lower cutoff left its floor on exactly these photos and on tray 7 (1,770 photos, levels up to
   -0.095, cutoff up to -0.025).
3. *By eye.* Aaron, 2026-11-17, from the chamber: there is no algae on production. Tray 1 at 09:30
   and 11:30 UTC on 12 November (`docs/figures/39/tray1-2026-11-12T0930.jpg`,
   `tray1-2026-11-12T1130.jpg`) shows the same plants and mats; the tray had been moved to another
   table location between them.

**Why the level jumps.** Since 6 November blue mats cover nearly all of each plant tray's soil. The
pixels left that are not blue are a little soil, the leaves and the pixels at their edges. Inside
tray 1's outline 8 to 13% of pixels are not blue, on photos at -0.145 and at +0.045 alike; their
median greenness is -0.025 to +0.016. When the leaves' edge pixels below +0.05 outnumber the soil,
the histogram's highest bin below +0.05 is the top one and the "soil level" is no longer soil. The
lower cutoff then becomes +0.115, above the leaf cores' 0.07, and most of each leaf is left out.

**The area it costs.** Tray 1 by grow from leaf cores, hourly means of counted photos: 3,033 to
3,662 mm2 from 11 November 12:00 to 12 November 09:00 UTC, then 337 to 675 mm2 from 11:00 (the fixed
green cutoff drops too, 1,202 to 548 mm2, in the new table location; not looked into here). With the lower cutoff held at the
floor, the 11:30 photo gives 83,003 plant px against 86,133 at 09:30; with the app's cutoff it gave
8,005 (`data/fixed_check.txt`). Nothing on the page said so: harm 1.

![Tray 1 at 11:30 UTC on 12 November, plant by grow from leaf cores in magenta](figures/39/tray1-1130-before-after.jpg)

*Figure 39a. Tray 1 in photo 32374 (2026-11-12 11:30:53 UTC). Left, the cutoff set from the top bin
(+0.115): 8,005 px. Right, the floor (-0.045), as since #373: 83,003 px.*

**Decided (Aaron, 2026-11-17).** A soil level in the top bin is no soil level: grow from leaf cores
uses the floor (-0.045) and the tray is marked "soil hidden: usual leaf cutoff used". The area is
shown, not hidden. A reading saved with the old cutoff (soil level in the top bin, cutoff above the
floor) is grown again from its photo by Reprocess, not counted again from its mask.

**What this does not settle.** The level of "soil looks green" (24.8's -0.04) is not tested: no
production soil came near it, and the development soils it came from are gone. On production the
proposed level would have flagged only the jumps of point 2. Green soil and algae still count as plant
(the page's general note says so); a check of them waits for soil that greens.

*Raw data.* `experiments/373-soil-green/data/` (`soil_levels.csv.gz`, `per_tray.csv`,
`per_tray_day.csv`, `plant_trays_warned_per_day.txt`, `tray1_photos.txt`, `fixed_check.txt`);
scripts in `experiments/373-soil-green/code/`. The photos stay in experiment 18's folder on
`ac-testing`.

### 39.2 The floor cutoff on the other flagged plant trays, checked by eye (2026-11-20)

**Label: development check**, by eye, one observer (Aaron). **The method was agreed in conversation
on the day and written here after the check**, not before it, a departure from this log's rule.

**Question.** Before a Reprocess of experiment 18 on production (#444): on the plant trays other
than tray 1, does the floor cutoff that #373 uses when the soil is hidden mark the plants, and only
the plants?

**Selection.** The readings a Reprocess would grow again from the photo (soil level in the top bin,
cutoff above the floor), counted on production's `rig.db` through a read-only connection on
2026-11-20, version 6fa155a:

| Tray | Readings | First to last (UTC) | What the tray holds |
|---|---|---|---|
| 1 | 3,586 | 9 to 16 Nov | plants under mats, 39.1 |
| 3, 4, 5, 6 | 7, 2, 5, 1 | 15 to 17 Nov | plants under mats, **checked here** |
| 7, 8, 10 | 4, 7,284, 12 | 22 Oct to 17 Nov | benchmark objects and empty trays, no soil (section 19); not checked |
| no tag | 64 | 22 Oct to 16 Nov | not checked |

Of the 15 checked readings, 3 are counted in the plant areas (tray 5, 16 November 16:01, 17:21 and
18:03 UTC). The other 12 are left out for light ("lights off" or "light changing", the exclusion
table, #382).

**Method.** Each photo was copied from production and its tray cut out by the saved outline. Grow
from leaf cores was run on it at this version with the floor (-0.045) as the lower cutoff, and the
plant drawn in magenta beside the photo (`draw_check.py`). The 15 pictures were put on one page, one
numbered section each. For each section Aaron answered one question in the chat, the same words as on
the page: "Is the magenta on the plants only, and on the whole of each plant?", choosing "Yes",
"Misses part of plants" or "Colours things that are not plants", and naming cells where he wished.
No reference outline was drawn; how much leaf is missed was not measured.

**Results.**

- **Plants only: 14 of 15.** In section 11 (tray 3, 16 November 06:53 UTC, lights off, a very dark
  photo) green test targets inside the tray outline were marked as well, and the plants barely.
  No soil, mat, tray wall, tag or pin was marked in any section.
- **Whole plants: 0 of 15.** Every section misses parts of leaves. Section 1 (tray 5, 16:01,
  counted) "matches fairly well", with leaf borders missed in 3 cells. The other 14 miss more: where
  cells were named, parts of 4 to 9 plants, and in tray 4 a whole plant (A5, in both of its photos);
  sections 8, 9, 10 and 12 were answered "Misses part of plants" with no cells named. Aaron's words per section are in
  `check_answers.csv`.
- **Counts, the 3 counted readings.** Saved 100,715 to 105,872 plant px; with the floor 208,542 to
  213,536 px, 2.0 to 2.1 times as many. Tray 5's photo one hour earlier (16 November 15:01 UTC,
  photo 38345), whose soil was seen (-0.135) and whose cutoff was at the floor already, has 216,488
  px; the three are 1.4% to 3.7% below it.
- **Counts, the 12 readings left out for light.** With the floor 1.4 to 8.1 times the saved count.
  The saved counts drawn again from the photo match the stored ones in 14 of 15; section 11 stores
  42,389 px against 58,605 drawn again (not looked into).

![Tray 5 at 16:01 UTC on 16 November: photo and the floor cutoff in magenta](figures/39/check-tray5-2026-11-16T1601.jpg)

*Figure 39b. Section 1: tray 5, photo 38405 (2026-11-16 16:01 UTC, counted). Left, the photo;
right, grow from leaf cores with the floor cutoff, plant in magenta, 213,536 px (saved: 100,715 px).
Tray outline in red.*

![Tray 3 at 06:53 UTC on 16 November, lights off](figures/39/check-tray3-2026-11-16T0653.jpg)

*Figure 39c. Section 11: tray 3, photo 37857 (2026-11-16 06:53 UTC, lights off, left out for
light). The plants are barely marked; green test targets in the outline are.*

![Tray 4 at 08:01 UTC on 15 November, lights off](figures/39/check-tray4-2026-11-15T0801.jpg)

*Figure 39d. Section 13: tray 4, photo 36485 (2026-11-15 08:01 UTC, lights off, left out for
light). The plant in A5 is not marked at all; the others in part.*

**What it shows.** On these photos the floor cutoff marks no soil, mat or tray, and on the 3
counted tray 5 readings it brings the area to within 4% of the same tray an hour before, where the
saved readings hold about half. It still misses parts of leaves on every photo, most in the dark ones
left out for light, so it is better than the saved cutoff and not complete. A Reprocess as it is now
would also grow trays 7, 8 and 10 again and move their benchmark numbers; a Reprocess limited to
plant trays since the mats is issue #444.

**Limits.** One observer, by eye, with no reference outline and no measure of how much is missed. 15
photos of 4 trays over 3 days, 3 of them counted; one experiment on one rig. The question joins
two (plants only, whole plants) and was answered as two.

*Raw data.* `experiments/373-soil-green/data/` (`flagged_per_tray.txt`,
`flagged_plant_readings.txt`, `check_answers.csv`); scripts `flagged_query.py` and `draw_check.py`
in `experiments/373-soil-green/code/`. The photos stay in experiment 18's folder on `ac-testing`.

## 40. Soak: both rigs over the weekend of 14 and 15 November (issue #80, rule set 2026-11-20, before any count was read)

**Label: development check.** Whether the app runs unattended for days: every scheduled photo taken
and nothing going wrong that a researcher would need to know about. Not a measurement of area.

**Rule (decision, Aaron, 2026-11-20).** A day passes with **no more than 1 missed photo** and **no
critical error**. Critical means an error that stops photos or the camera, loses data, or leaves an
area wrong with no warning on the page. The rule was set after the weekend but before any count or
log line was read. Days are Dutch local days (UTC+1): Saturday 14 November is 2026-11-13T23:00Z to
2026-11-14T23:00Z. Friday 13 and Monday 16 are given as well, for context.

**Data.** Read only, over ssh, on 2026-11-20: each rig's `rig.db` through a read-only connection
(`mode=ro`), the app's log and the kernel log. Nothing was written or restarted on either rig.

- *Production* (`ac-testing`, experiment 18, one photo every 60 s). App version a6632d6 from
  2026-11-13 09:59Z to 2026-11-17 (git reflog). Server log
  `/tmp/npec-rig-server-20261113T095920Z.log`, unbroken from 13 Nov 09:59Z to 17 Nov 07:08Z, and
  the one before it up to 13 Nov 09:59Z. Its lines carry no clock time and were dated from the
  kernel's time since boot, to about 2 s.
- *Development* (`npec-rig-01`, experiment 4, one photo every 300 s, schedule from 2026-11-13
  09:55Z). App version a6632d6 (main) from 2026-11-13 09:56Z to 2026-11-17 (git reflog). The
  `npec-rig` service journal is unbroken over the four days (one boot since 2026-11-03).

**Method.** Photos: `capture` rows of the experiment per local day, against the number expected
from the interval and the time the schedule ran, and `scheduled_photo` rows with no capture. A gap
between photos longer than 1.5 times the interval counts round(gap / interval) - 1 missed photos.
Restarts: `app_start` rows and the service journal. Errors: every traceback, ERROR or CRITICAL line
in the app log, `camera_events` rows, and out-of-memory kills in the kernel log. On production the
photo files in each UTC date folder were also counted.

**Results.**

| Local day | Production: taken / expected | Longest gap | Development: taken / expected | Verdict |
|---|---|---|---|---|
| Fri 13 | 1440 / 1440 | 64.4 s | 156 / 156 (schedule from 10:00Z) | Pass, both |
| **Sat 14** | **1440 / 1440** | 64.4 s | **288 / 288** | **Pass, both** |
| **Sun 15** | **1440 / 1440** | 65.6 s | **288 / 288** | **Pass, both** |
| Mon 16 | 1440 / 1440 | 65.3 s | 288 / 288 | Pass, both |

No photo was missed on either rig: 0 of 5760 scheduled slots on production, 0 of 1020 on
development. No gap was over 90 s on production or over 450 s on development. No `camera_events`
row and no out-of-memory kill on either rig.

*Restarts.* Production: one, 13 Nov 09:59:22Z (the update to a6632d6), between the photos of
09:58:53 and 09:59:53, so no photo was lost. Development: four on 13 Nov (06:41, 07:11, 08:31,
09:56Z), clean stops and starts from redeploys, all before experiment 4's schedule began.

*Errors, none critical.*

1. **`sqlite3.OperationalError: database is locked`.** Production: 7, 14 Nov 23:16Z to 16 Nov
   23:17Z. 4 were the scheduler failing to store the time of its last tick, 2 were Reprocess reads,
   and 1 was the tray reading of the photo of 15 Nov 23:16:54Z. That photo is saved, and its
   reading is marked `read failed`, so the photo has no plant areas but they are not shown wrong.
   Development: 3, at 13 Nov 06:35Z, when experiment 3 was purged and experiment 4 created, before
   any photo was scheduled. Follow-up: #439.
2. **Reprocess could not read a photo and kept the saved areas** (production, 26 times, 14 Nov
   08:41Z to 15 Nov 17:08Z). From the Reprocess of experiment 18 started 14 Nov 06:39Z (section
   37), on October and early November photos. The saved areas stayed in place.
3. **"Failed to start rpi-connect-wayvnc"** (production system log, 26,390 lines). The remote
   desktop service, not the app.

**Verdict.** Both rigs pass the rule on Saturday 14 and Sunday 15 November, and on Friday 13 and
Monday 16 as well.

**What it does and does not cover.** Four days on one app version (a6632d6), on two rigs. The
1-minute load was carried by production only; development took a photo every 5 minutes. It shows
the scheduler, camera and tray readings kept running over four days without a restart. It does not
cover a cold start, a camera fault (none happened), a full disk, or later app versions. Production
was also running the Reprocess of section 37 on 14 and 15 November, so it ran under more load than
usual for those two days.

*Raw data.* None kept: the counts can be read again from each rig's `rig.db`, which keeps these
rows. Re-run, on either rig:

```
python3 - <<'PY'
import sqlite3
c = sqlite3.connect('file:/var/lib/npec-rig/rig.db?mode=ro', uri=True)
EXP = 18  # 4 on npec-rig-01
for a, b in [('2026-11-12T23:00', '2026-11-13T23:00'), ('2026-11-13T23:00', '2026-11-14T23:00'),
             ('2026-11-14T23:00', '2026-11-15T23:00'), ('2026-11-15T23:00', '2026-11-16T23:00')]:
    taken = c.execute("select count(*) from capture where experiment_id=? and purpose='capture'"
                      " and taken_at>=? and taken_at<?", (EXP, a, b)).fetchone()[0]
    slots = c.execute("select count(*), sum(capture_id is null) from scheduled_photo"
                      " where experiment_id=? and due_at>=? and due_at<?", (EXP, a, b)).fetchone()
    print(a, 'taken', taken, 'slots', slots[0], 'unfilled', slots[1])
PY
```

## 41. Full Reprocess of Potato Plants v001 on production with the current code (issue #444, method written 2026-11-20, before the run)

**Label: development check.** Since production moved to v0.2.0 (2026-11-20), every new photo is read
with #373's soil-hidden rule (39.1). Readings saved before then hold the old rule, so experiment 18
holds two methods. Aaron decided (2026-11-20) not to reprocess by tray or by date, which would leave
more than one method inside one photo, but to reprocess the whole experiment once with the current
code. This section checks that the Reprocess changes the readings it should and no others.

**Prediction, from the code.** Reprocess reads every capture photo of the experiment again, oldest
first. A saved reading whose soil level is in the top bin (+0.045) and whose cutoff is above the
floor (-0.045) is grown again from its photo ("flagged"), and with it every other tray of that photo
("same photo"). Every other reading is counted again from its saved mask and keeps its areas. Before the run (2026-11-20, read only, 302,205 tray readings):

| Tray | Flagged readings | What the tray holds | Expected after |
|---|---|---|---|
| 1 | 3,586 | plants under mats | grown area up, about 2.7 to 10 times (39.1); marked "soil hidden" |
| 3, 4, 5, 6 | 15 | plants under mats | up about 1.4 to 8 times (39.2); marked |
| 7, 8, 10 | 7,300 | benchmark objects, empty trays, no soil | changed, to what the current code gives new photos; marked |
| no tag | 64 | trays without a tag | changed; marked |
| all trays | 107,555 in the same photos | | grown again from the photo by the same rule they were read with: expected unchanged, not guaranteed |
| all trays | 183,683, the rest | | unchanged |

**Correction to the table above, what the trays hold (Aaron, 2026-11-26).** The row for trays 7, 8
and 10 calls all three "benchmark objects, empty trays, no soil". That is wrong about tray 7.
**Trays 1 to 7 hold legitimate plants**; trays 8 to 12 are a mix of benchmark objects and synthetic
targets. Tray 7 has some synthetic targets mixed in among its plants, and its values are not relied
on. The prediction is left as written on 2026-11-20, because it is the record of what was expected
before the run: only the description of the trays was wrong, not the counts, which came out exactly
as predicted (41.1).

This matters for reading 41.1's comparison of the rig against the x86_64 box, which reports zero
differences across trays 1 to 7, the plants, with the only six differing cell readings on trays 8
and 10. Taking tray 7 for a benchmark tray would put it in the wrong group and misstate which
readings that comparison covers.

**Pass rule (decision, not a measurement).** Every "other" reading keeps its rig area and grown
area within 0.01 mm² (the code counts the same mask again, so equal is expected); "same photo"
readings that change are counted and listed per tray, as a finding, not a failure; every flagged
reading carries the "soil hidden" mark afterwards; Reprocess reports 0 failed photos. Any reading
outside this is listed and looked at, not explained away.

**Steps.**

1. Just before the start: production's version (`git log -1`), no data export building (no
   `export` row without a finish time and an error), no Reprocess running, free memory (`free -m`).
2. Before snapshot, read only: `snapshot.py tray` and `snapshot.py cell` on ac-testing.
3. Start: `POST /api/experiments/18/reprocess` on ac-testing, once, at the time Aaron approves.
4. During the run, about hourly: progress (`GET /api/experiments/18/reprocess`), free memory, and
   whether scheduled photos are still taken (`scheduled_photo` slots without a capture, the rule of
   section 40). Reprocess has no stop control; if photos stop being taken, Aaron is told and decides.
5. After it reports done: after snapshot, `compare.py` per tray, and the cell readings compared
   the same way by hand. Aaron then makes a new data export (export 16 holds the old values).

**Expected run time.** 10,929 of the 28,847 photos with tray readings are grown again; the rest are
counted from their masks. About 18 to 30 hours, from #410's 72 h when every photo was grown again
(section 37); not measured. Photos taken during the run are read by the current code as they arrive
and are not part of the comparison.

**Limits (as planned).** The comparison checks that the Reprocess did what the code says; whether the
new areas are right was checked by eye on 15 photos (39.2) and on tray 1 (39.1), not measured
against a reference. One experiment, one rig.

*Raw data.* Scripts in `experiments/444-full-reprocess/code/` (`snapshot.py`, `compare.py`); the per
tray comparison will be in `experiments/444-full-reprocess/data/`. The snapshots (about 8 MB for the
trays, more for the 6 million cell readings) stay on the controller, outside the repository, with
their checksums given in the results.


### 41.1 Results (written 2026-11-26)

**Label: development check.** The Reprocess was not finished on the rig. On production (`ac-testing`,
a Raspberry Pi 5) it started 2026-11-24 14:15:55 UTC and the Pi went offline about 04:30 UTC on
2026-11-25, interrupted at **8,215 of 47,457 photos, 13 failed**. Issue #511 finished it from a copy of
the Pi's SD card **on an x86_64 Linux box (AMD Ryzen 7 5700X, 8 cores, 16 threads, 30 GiB RAM), not on
the rig.** The method above was not changed.

The photo count (47,457) is larger than the plan's 28,847 because the two count different things at
different times. The plan counted photos *already holding tray readings* on 2026-11-20, the day the
method was written; this run covered *every capture photo* of the experiment, and the experiment went
on taking photos until 2026-11-24 07:32 UTC. Read back from the copy of the rig's database: 41,244
capture photos existed before 2026-11-20, of which 28,548 held tray readings — the plan's 28,847 was
counted from the live database on the day and is 299 higher. Neither figure is wrong; they are not
the same quantity.

**The copy and its checks.** The card was imaged with GNU ddrescue on a Mac (100% rescued, 0 read
errors). On the box the image was checked against the exact size (1,023,326,289,920 bytes) and against
the superblock read from the card, its ext4 journal was replayed with an undo file, `e2fsck -fn` found
only two stale free-space summary counters and no structural error, and the image was mounted read
only and the data copied to local ext4. All four `rsync -n --itemize-changes` re-checks listed
nothing. `rig.db` reports `integrity_check ok` and `user_version 26`, with **47,457 capture rows and
0 missing photo files**. When `ac-testing` came back on the network its own API reported
`interrupted`, `done 8215`, `failed 13`, matching the copied database exactly. The "before" snapshots
made on the box hold **317,784** tray rows and **6,327,101** cell rows, the counts recorded on the
controller for the same snapshots.

**Software against the rig.** App v0.5.0, commit `9498c0f`, schema 26: the commit `ac-testing` ran.
Python 3.13.5, numpy 2.5.3 and Pillow 12.3.0 match the rig. **OpenCV differs and could not be made to
match:** the rig uses `python3-opencv` 4.10.0+dfsg-5, a Debian system package reached through
`include-system-site-packages = true`; the box used the PyPI wheel `opencv-python-headless==4.10.0.84`,
the same upstream release (4.10.0) built differently. libjpeg is `libjpeg62-turbo` 1:2.1.5-4 on the
rig and `libjpeg-turbo8` 2.1.5-4ubuntu4 on the box: the same upstream version under another package
name. Workers: 6 for the main run, 4 for the redo below.

**Result 1: does the box reproduce the Pi's numbers?** First 300 photos (all 13 of the Pi's
failures, and 30 each from trays 1, 7, 8, 10, 25 lit, 25 dark, 207 spread over 2026-10-22 to 10-28), then
all **8,215** photos the Pi had finished:

| Readings compared | Count | Outside 0.01 mm² | Largest difference |
|---|---|---|---|
| Tray | 69,978 | 0 | 0.000441 mm² |
| Cell | 1,395,260 | **6** | see below |

By the literal pass rule (any reading outside 0.01 mm²) the cell comparison **fails**, and the
comparison script reports it as a fail. The 6 are not differences in measured area. They are two
objects, each filed under a neighbouring cell on one machine and the other, with the area identical to
every digit:

- tray 10, photo `2026-10-24/151153_610446`: 23071.94473636432 mm² in cell B3 on the Pi and B4 on the
  box; the grown value 22604.34994772799 likewise.
- tray 8, photo `2026-10-26/233453_618248`: grown area 35152.65015284417 mm², C3 on the Pi and B3 on
  the box.

*Cause.* The two machines estimate the tray's tilt very slightly differently (-0.35368° on the Pi,
-0.36034° on the box, 0.0067° apart). This moves every computed cell centre by a fraction of a pixel,
and where an object straddles a cell wall the whole object is given to the other cell. The tray totals
of those photos are bit-identical. This cause was identified from the readings; the OpenCV build is
the likely source of the tilt difference but this was not tested.

*Where it can matter.* Both trays (8 and 10) hold benchmark objects and synthetic targets, not plants.
**Across trays 1 to 7, which hold the real plants, there were 0 differences in any of the 1,395,260
cell readings** (the count is over all trays; the 6 are all on trays 8 and 10). Plant mass on trays 1
to 7 lies a median 15.6 to 33.6 px from its cell centre against a half-cell of 171.5 px, far from any
wall; trays 8 and 10 lie at medians of 115.3 and 199.0 px. An object near a wall on another rig
could be reassigned the same way.

**Result 2: do parallel workers change the answer?** The same 300 photos, once serially and once on 6
workers, both from the same pre-444 baseline: tray readings 2,562 and cell readings 48,420 compared,
**0 outside tolerance, largest difference 0.000000 mm²**. The order-dependent `exclusion` table holds
**47,526 rows on both sides, identical.** *Caveat:* the first exclusion check was defective. It queried
a column the table does not have, the error was compared against itself, and it reported agreement
without testing anything. It was re-run against the real schema (`capture_id, name, norm_e,
limit_fraction`) and the 47,526 figure is from that corrected run.

**Result 3: the run.** Started 2026-11-25 19:47:09 UTC, finished 2026-11-26 05:19:29 UTC, about 9.5
hours. Of **47,457 photos, 47,433 were reprocessed, 24 were left as they were with a recorded reason,
and 0 are unexplained.** Measured rate: **2.84 s per photo on one core**, against 7.0 to 10.3 s on the
Pi, so the box is 2.5 to 3.7 times faster per core (the plan's "about 18 to 30 hours" rested on an
assumed 2 to 3 times; it is now measured on this box). On 6 workers, 3.9 s per photo per worker, about
4.3 times faster than one core rather than 6.

*One worker of six aborted* with `cannot allocate memory for thread-local data` after 6,026 of its
7,910 photos. It was capped with `ulimit -v 6000000`, a limit on virtual address space, and OpenCV's
thread pools reserve large virtual arenas; its resident memory never exceeded about 600 MB against 23
GB free, and the kernel did not run out of memory. Progress is written per photo, so nothing was lost:
the 1,884 photos not reached were found by querying what had been read since the run began and redone
on 4 workers with no such cap (471 each, 0 failures). The lesson is about the cap, not the machine.

**Result 4: what the Reprocess changed.** `compare.py` on before and after snapshots. Every flagged
count of the prediction table came out as predicted:

| Group | Predicted flagged | Measured | Median grown-area ratio (after / before) |
|---|---|---|---|
| Tray 1 (plants under mats) | 3,586 | 3,586 | 3.26 (predicted 2.7 to 10) |
| Trays 3, 4, 5, 6 | 15 | 15 (7 + 2 + 5 + 1) | 2.12 to 7.26 (predicted 1.4 to 8) |
| Trays 7, 8, 10 | 7,300 | 7,300 (4 + 7,284 + 12) | 1.01 to 89 |
| No tag | 64 | 64 | 1.09 |

In total **10,965** readings were grown again, matching 39.2. Every flagged reading carries the
"soil hidden" mark. The "same photo" readings came out **unchanged on every tray**: the plan expected
this and did not guarantee it, and it held.

*Not predicted.* (1) **667 readings of experiment 18 still have an empty `grown_area_mm2`** after a
complete Reprocess, spread over 103 photos (the 787 and 799 counted across every experiment in the
database; one photo, capture 30763, accounts for 12 that were filled). **These are the chamber's
light changes, not a fault in the Reprocess.** They are of two kinds, and both are a photo arriving
while the light is wrong rather than anything about a tray:

- **407 readings, "tag seen, tray not found"** (`found` = `tag only`): the picture is dark, the
  high-contrast markers are still readable but the tray edges are not, so no tray outline is found
  and there is nothing to measure.
- **260 readings, no plant found**: the picture is dark enough that the segmenter returns nothing,
  and the tray reads zero plant area.

By hour of day the losses fall almost entirely at the two light changes: 199 and 96 at 08:00, 152
and 84 at 00:00, against near zero through the rest of the day. On 2026-11-11 the photo at 08:00:53
lost all 12 trays at exposure 66,465 µs and gain 4.0; the photo one minute later, at 08:01:53, read
all 12 normally at 64,438 µs and the same gain. The exposure barely moved, so it is the chamber's
light that changed, not the camera's response to it; the camera has caught up by 08:05 (15,330 µs,
gain 1.5). The rig photographs on a fixed schedule, so about one photo per transition falls in the
gap.

![One minute apart at the 08:00 light change](figures/41/light-change-one-minute-apart.jpg)

*Two photographs of experiment 18 one minute apart, 2026-11-11, picked from the copied capture
folder by the exposure and the empty readings recorded against them. Left, 08:00:53: lights still
off, exposure 66,465 µs at gain 4.0, and all 12 trays recorded "tag seen, tray not found". Right,
08:01:53: lights on, 64,438 µs at the same gain, all 12 trays read normally. Raw photos in the
experiment folder, `stills/2026-11-11/080053_*` and `080153_*`.*

![Lights off against lights on](figures/41/lights-off-vs-lights-on.jpg)

*The other kind of loss. Left, 2026-10-22 23:28:53, lights off, exposure 64,022 µs at gain 4.0: too
dark for the segmenter, and all 12 trays recorded zero plant area. Right, 2026-10-23 12:00:53, a
normal photo at 5,404 µs and gain 1.0, the same table. Picked the same way.*

![Lost readings by hour of day](figures/41/losses-by-hour.png)

*Every reading of experiment 18 with no grown area, counted by the hour its photo was taken (UTC),
split by kind. Both kinds fall at the two light changes and almost nowhere else. Counted from the
reprocessed `rig.db` by `found` and `grown_area_mm2`; checksum of that database above.*

*Open.* **"Soil hidden" marks appeared on readings that were not flagged:** 4 on tray 4, 10 on tray
5, 10 on tray 6 and 6 on tray 7. Not predicted and not yet looked at.

**Result 5: the photos not reprocessed.** All 24 failed with the same reason, "plant areas could not be
worked out now, kept the saved ones"; nothing was overwritten. **13 lie inside the Pi's finished range
and so hold current-method values; 11 lie beyond it and still hold pre-444 (old method) values.** Those
11 remain inconsistent with the rest of the experiment. They cluster at light-transition times (00:28,
07:00, 07:44, 08:00, 23:28), consistent with the light-ramp exclusions of section 29 (issue #382).

**Pass rule, as set above.** "Other" readings unchanged: not tested separately here, see the limits.
Flagged readings marked: met. "Same photo" readings unchanged: met. 0 failed photos: **not met**, 24
failed (13 + 11 as above). Comparison with the Pi: tray readings met, cell readings 6 outside, with the
cause given above.

**Bookkeeping.** The runner calls `read_photo(path, reuse_mask=True)` directly to get parallelism,
which bypasses the `reprocess_run` and `reprocess_failure` upkeep of `start_reprocess`, so those rows
were written afterwards: run 1 (the Pi's, `interrupted` at 8,215) kept as history, run 2 added as
`finished`, total 47,457, done 47,457, failed 24. Aaron then makes a new data export (step 5).

**Limits.** One experiment, one run, on different hardware from the rig. The comparison with the Pi
covers the 8,215 photos it finished, not all 47,457. Whether the new areas are correct against a
physical reference is not tested here; 39.1 and 39.2 checked that by eye.

*Raw data.* Scripts in `experiments/444-amd-reprocess/` (committed on branch `511-amd-reprocess`).
Snapshots, comparison outputs, the failure list and both databases are on the media-server scratch
viewer, `http://media-server:8001/511-amd-reprocess/`, outside the repository.

- `rig.db` sha256 `f0cfc6982bb1764d83fc32231c73bb2a4a069ee06785e96b8e1514ffc1e5add4`
- masks folder sha256 `026a9cdc1f79e58885025d148947c847ef57b9ed53dcd50bb3f0eda0a3eaf699`, of the
  sorted per-file manifest: 64,997 files, 14 more than the pre-444 snapshot's 64,983 (the Reprocess
  wrote new masks).

## 42. Soil-only trays by grow from leaf cores: is a floor needed? (issue #293, method written 2026-11-20, after the stored readings were first looked at)

**Label: development check.** Section 17.7 set a floor of 100 mm² per tray for the fixed green
cutoff: below it the Gallery shows "under 100", because an empty tray of experiment 18 read up to
98 mm². That value rests on one soil, one light and one rig. Soils differ, some light and some dark
(Aaron, 2026-11-20), so one value cannot hold for every experiment. Grow from leaf cores, the
default method since #373, has no floor: it sets each tray's cutoff from that tray's own soil in
each photo (sections 24.8, 34, 39). This section checks whether it needs one, by reading trays
that held soil and no plants. The method was written after the stored readings had been looked at
once on 2026-11-20, so it is not a check fixed before the data.

**Data.** Areas already stored by the app (`tray_reading.grown_area_mm2`, method "grow from leaf
cores, core 0.07"); no photo was segmented again. Counted photos only: an `exclusion` row with no
name (not lights off, not light changing, not a visit). Days are UTC dates.

1. *Development (npec-rig-01), experiment 4 "Dario 13 Emergence", 13 to 20 November.* Two untagged
   trays on the west side of the table (Aaron, 2026-11-20): NW full of soil, SW with its south row of
   cells holding soil and the rest of its cells empty. Neither holds a plant. The app finds them by
   their blue rim and stores them as "photo, no tag"; they are picked out as the untagged trays
   whose centre lies left of x = 2200 px, above y = 3500 px for NW. The NW tray was moved a little
   at 10:20 UTC on 16 November (its centre by about 500 px). Read from a copy of development's
   `rig.db` made with SQLite's backup from a read-only connection (2026-11-20 12:36 UTC). 1,288
   counted photos.
2. *Production (ac-testing), experiment 18, trays 9 to 12.* No plants at any time: calibration tags
   and green samples in pots (Aaron, 2026-11-20). The samples show as a step in area: on 23 October
   (tray 10) and 26 October (trays 9, 11, 12), gone on 5 November (trays 9, 11, 12). The soil-only
   stretch is 22 to 25 October for trays 9, 11 and 12 (22 October for tray 10). What lay in trays 9,
   11 and 12 from 6 November until they were removed on 12 November is not recorded; both methods
   read close to 0 there, as they would with the soil under blue mats (mats were laid on 6 November,
   section 36), so those days are shown but not counted as soil. Read with read-only queries over ssh;
   nothing copied or written on production.

**Analysis.** Per tray and day: the 5th percentile, median, 95th percentile and largest area by grow
from leaf cores, and the median by the fixed green cutoff for comparison.
`experiments/293-soil-floor/code/soil_days.py`. The largest single readings were looked at on the
photo, with the stored mask drawn over it (`code/overlay.py`).

**Results.**

| Soil-only tray | Counted photos | Daily median | Daily 95th percentile | Largest single photo | Fixed green cutoff, daily median |
|---|---|---|---|---|---|
| Development NW, full of soil, 13 to 20 Nov | 1,288 | 1.1 to 4.7 mm² | 5 to 15 mm² | 25 mm² | 10 to 30 mm² |
| Development SW, soil and empty cells, 13 to 15 Nov | 533 | 0 mm² | 0.7 to 1.4 mm² | 6 mm² | 0 mm² |
| Development SW, 16 to 20 Nov | 755 | 0 to 0.4 mm² | 22 to 72 mm² | 174 mm² | 0.1 to 0.7 mm² |
| Production trays 9, 11, 12, 22 to 25 Oct | 10,826 | 1.3 to 16.6 mm² | 3.7 to 36.8 mm² | 64 mm² | 29 to 76 mm² |
| Production tray 10, 22 Oct | 850 | 7 mm² | 13 mm² | 25 mm² | 59 mm² |
| Production trays 9, 11, 12, 6 to 12 Nov (contents not recorded) | 17,277 | 0 to 1.2 mm² | 0 to 3.4 mm² | 8 mm² (one photo 204 mm², not looked at) | 0 to 0.7 mm² |

1. **Soil reads close to 0.** On two soils (development's and production's) and two rigs, a tray of
   soil reads a daily median of at most 17 mm² by grow from leaf cores, and at most 64 mm² in any
   single photo. The fixed green cutoff reads the same trays 2 to 30 times higher (production, 22 to
   25 October). A whole tray is 305 x 366 mm (111,630 mm²), so 64 mm² is under 0.1% of it.
2. **The table seen through empty cells.** From 16 November single photos of the SW tray read up to
   174 mm², while its median stayed at 0 to 0.4 mm²; from one photo to the next the reading jumps
   between 0 and tens of mm² (19 November 18:05 to 19:20 UTC, every 5 minutes: 0, 4, 0, 0, 42, 3, 0, 1, 0, 1, 174, 0,
   58, 0, 2, 98 mm²). The stored mask shows where: two pale patches inside the drainage holes of empty
   cells, where the camera sees the grey table under the tray (figures below). The soil row reads
   nothing. Why it starts on 16 November is not known. A cell with its hole showing has no pot and no
   soil, so it holds no plant, and researchers do not read growth from it (Aaron, 2026-11-20). Only a
   "time at first green" worked out automatically per cell could be set early by it; the rig's pages
   work out no such time.

**Verdict.** Grow from leaf cores needs no floor for bare soil: on both soils seen, a soil-only tray
reads under 0.1% of a tray in any single photo. It is given none, and the soil-only level above is
its stated limit. The fixed green cutoff keeps its 100 mm² (17.7), which rests on production's soil
only. A new method or a new soil is checked the same way, from stored photos of a soil-only tray
(Aaron, 2026-11-20); no new photos are needed for a new method.

**What it does and does not cover.** Two soils, on two rigs, under each rig's one light program;
tray totals, not cells. Not covered: soil that turns green or holds algae (section 39), a soil
lighter or darker than these two, soil under blue mats, and a tray with a plant in it, where the
stray readings may add to the plant's area instead of standing alone.

*Figures.*

- [`42/overview-dev-2026-11-19.jpg`](figures/42/overview-dev-2026-11-19.jpg): development at
  18:55 UTC on 19 November, every tray outline the app stored, red for the two untagged soil
  trays (NW top left, SW bottom left), magenta for tagged trays. Made from capture 23505 scaled to
  0.12.
- [`42/sw-tray-174mm2.jpg`](figures/42/sw-tray-174mm2.jpg): the SW tray in the same photo, which
  read 174 mm²: the stored grow-from-leaf-cores mask in magenta, the stored outline in red.
  `code/overlay.py`, half size.
- [`42/sw-holes-174mm2.jpg`](figures/42/sw-holes-174mm2.jpg) and
  [`42/sw-holes-0mm2.jpg`](figures/42/sw-holes-0mm2.jpg): the two masked holes at full resolution,
  without and with the mask, in the 174 mm² photo and the next one, 5 minutes later, which read 0
  mm². Crops 240 px wide picked by hand around the masked patches.

*Raw data.* `experiments/293-soil-floor/data/development_nw_sw_per_day.csv` and
`production_exp18_trays9-12_per_day.csv` (from `code/soil_days.py`). Development's photos stay in
experiment 4's folder on `npec-rig-01`, production's in experiment 18's on `ac-testing`.

## 43. The dark limit against the camera's own auto-exposure state (issue #293, method written 2026-11-20, after the counts were first read)

**Label: development check.** Section 17.7 set a dark limit: a photo whose exposure (µs) times
analogue gain (E) is at least 200,000 is "lights off", a decision, not a measurement. Since #382
(section 29) the rig decides lights off from the camera's own auto-exposure state instead
(`capture.ae_state`, "searching"), and the 200,000 is used only for photos saved before that state
was recorded (`exclusions.LIGHTS_OFF_E`). This section asks how many photos still rest on the
limit, and whether the limit agrees with the camera's state on the photos that have both. The
method was written after the counts had been read once on 2026-11-20.

**Data.** Every `capture` taken as a capture on both rigs: production's `rig.db` through read-only
queries over ssh (2026-11-20 about 13:30 UTC), development's from the read-only copy of section 42.
`experiments/293-soil-floor/code/dark_limit.py`; each disagreeing photo with the photos either side
of it from `code/dark_neighbours.py`.

**Results.**

1. **Photos that rest on the limit.** On production, every photo before 09:21:53 UTC on 9 November:
   27,872 photos, among them experiment 18 to that time (25,963) and experiment 16 (1,393). On
   development, one photo (28 October). Every later photo uses the camera's state.
2. **Agreement, on 18,067 photos with a state** (production 16,027, development 2,040):

   | | E 200,000 or more | E under 200,000 |
   |---|---|---|
   | Camera searching (lights off) | 5,623 | 27 |
   | Camera converged (steady) | 0 | 12,417 |

   No steady photo came near the limit: the largest E of a steady photo was 73,064 on production
   and 21,347 on development, against about 256,000 to 266,000 for the camera at its ceiling in the
   dark.
3. **The 27 photos the limit would have called lit.** 25 are the first photo of the nightly fade
   (about 00:27 UTC on production, 00:25 on development) or the last of the morning one (about 08:02
   on production), with E 76,806 to 199,377, between a lit neighbour (E 9,561 to 62,774) and a dark
   one (E 231,729 to 265,860).
   The other 2 (production, 10:18 UTC on 12 November and 10:15 on 20 November) lie in steady
   bright light, E 3,221 and 1,974, between neighbours of slightly higher and lower E. In all 27 the
   photo's E lies strictly between the E of the photos before and after it, so the light-changing
   rule (section 29.2), which runs on old photos as well, marks them "light changing" when the limit
   is used. Under either rule all 27 are left out.
4. **Photos marked dark that hold an area.** Photos at E 230,000 to 258,000 in the morning fade
   still find trays and read part of their area (for example 25,835 mm² against about 49,000 mm² a
   few minutes later, 13 November). They are taken while the light rises and are left out by both
   rules; no steady lit photo was marked dark.

**Verdict.** The 200,000 limit is kept as the fallback for photos without a state. On the photos that
have both, it marks the same photos dark as the camera, and where the two differ the light-changing
rule leaves the photo out anyway, so photos taken before 9 November are counted the same way as
later ones. Nothing changes in the code.

**What it does and does not cover.** Two rigs, each with one light program (fades at night). Not
covered: a light program with a dim steady level, where E could lie between the lit and the dark
level for hours; with auto-exposure off the ceiling is never reached and the state is not
"searching", so neither rule marks a dark photo. Researchers are not expected to turn auto-exposure
off (Aaron, 2026-11-20); it stays a stated limit.

*Raw data.* `experiments/293-soil-floor/data/dark_limit_production.txt`,
`dark_limit_development.txt`, `dark_neighbours_production.txt`, `dark_neighbours_development.txt`.

## 44. A small neural network for plant pixels on the Hailo, against the reference set (issue #406, method written 2026-11-20, before any label is made or any network trained)

**Label: development check.** Whether a small segmentation network, run on the Hailo of each rig,
finds plant pixels as well as grow from leaf cores (33.1, 34) and more steadily, fast enough for
every photo. The known answer is Aaron's checked masks on the rig's own photos, so this is not a
reference comparison.

**Why.** Grow from leaf cores and the fixed green cutoff both rest on greenness cutoffs set by hand.
They fail on green soil and algae, trim leaves on blue mats (36), and move with watering (24, 33.1).
Aaron wants a method that is not mainly rules (2026-11-10). Every photo must be read: researchers
look for fast changes in area, which are hidden at 15 to 30 minute intervals. Only potato plants are
available, so the network starts from one trained on many general images and is trained with
brightness and colour varied on purpose, to cope with greens and light it has not seen.

**Reference, unchanged from 33 and 34.** The 60 truth masks of
`experiments/round3-classifier/data/truth/` (38 corrected by Aaron, 21 accepted drafts, A28 empty)
and the split fixed in 33: production 17 train and 13 test, development 24 train and 6 test. The 15
outlines of section 24, drawn from nothing, are the independent check. Yellow is not plant (#106).
Every leaf in a crop counts, the neighbours' leaves too. *A known lean:* 21 truths are accepted
drafts of grow from leaf cores, so the set favours that method; the 15 outlines do not.

**Photos for training labels** (copied read-only on 2026-11-20 to the work machine, list with
checksums in the raw data):
- production experiment 18: one photo every 2 hours (350, of which 203 lit), the 19 source photos
  of A01 to A30, and the steadiness run of 3 November, captures 19379 to 19439 (61 photos);
- development experiment 4: one photo every 2 hours (86, of which 50 lit). The full photos of
  development experiment 3 (B01 to B30) were purged on the rig on 13 November; only their crops in
  the reference set remain, so development cells are used as crops.
- production experiments 9 to 16: 19 photos without plants (tag sheets, empty trays, the printed
  target), as not-plant examples.

**Labels.** Three sources are scored first on the training cells only, with IoU and area ratio as
below: grow from leaf cores, SAM 2.1 and SAM 3 (a large model on the work machine's GPU, prompted
by text or by points from grow from leaf cores). The best of them labels the copied photos. Aaron's
training cells are given more weight in training than the machine labels. If the labels come from
grow from leaf cores, the network learns its errors too; the 15 outlines show whether it did.

**Public data.** Public top-down plant sets downloaded on 2026-11-20 (list, licences and checksums
in the raw data). Used only for pre-training. Whether they help is decided on the training cells. A
set that labels yellow leaves as plant (ARADEEPOPSIS) is relabelled or left out.

*Licences (Aaron, 2026-11-20; a decision, not legal advice).* Only sets whose licence allows any
use with credit are used: VegAnn (CC BY 4.0), ARADEEPOPSIS (CC BY 4.0), ALED (CC BY 4.0), Potato
Leaf data set (Zenodo, CC BY), Potato Canopy Cover Ground Truth Mask Samples (Mendeley, CC BY 4.0),
WE3DS (CC BY 4.0) and Sugar Beets 2016 (CC BY-SA 4.0). Left out, though downloaded: CropAndWeed
(non-commercial, no redistribution), PhenoBench (CC BY-NC-SA 4.0 in its archive), CWFID
(non-commercial research only) and KOMATSUNA (no licence stated). Why: NPEC is a research
organisation, but it bills university researchers for its services. Whether that billing counts as
commercial use under a non-commercial licence, and whether a network trained on a set counts as
use of the set, are not settled. A network that may go into the rig's app is therefore trained only
on sets where neither question arises. Each set used is cited where the results are written up.

**Network.** A segmentation network from Hailo's model zoo that the Hailo compiler supports,
retrained for two classes, plant and not plant, starting from weights trained on general images.
First candidate `unet_mobilenet_v2`; others from the zoo's list if it falls short. Settings
(network, input scale, training length, public data or not) are chosen by cross-validation over the
training days, grouped by day. No test cell is used for training or for choosing anything.

**Input.** The whole photo, not cropped, cut into overlapping tiles at one fixed scale for the
whole photo. Full or half resolution is chosen on the training cells. The cell outputs are cut from
the tile output at each reference cell's crop position (`manifest.csv`). A crop to the corner tags
was considered to save time and dropped (Aaron, 2026-11-20): trays and plants were found past the
tags (44.1). It comes back only if the time of measure 6 is too close to 60 s, and is then set from
44.1.

**Compiling for each chip.** Models are chip-specific. Hailo-8 (production, HailoRT 4.23.0):
Dataflow Compiler 3.33.1. Hailo-10H (development, HailoRT 5.1.1): Dataflow Compiler 5.1.0. Never a
newer compiler than the rig's HailoRT. The compiled model reads 8-bit numbers; the loss from that
is measured by scoring the full-precision network and the compiled one (on the Hailo-10H, and in
Hailo's emulator for the Hailo-8) on the same training cells.

**Measures, each also for grow from leaf cores and the fixed green cutoff on the same cells.**
1. Agreement with the truth masks on test cells, per rig: IoU and area ratio per cell, mean and
   range. Ceiling: Aaron's own repeat in 24, IoU 0.915.
2. Agreement with the 15 outlines of section 24.
3. Trained on one rig, tested on the other.
4. Photo-to-photo steadiness (method of 16.9) on the production run of 3 November, 61 photos one
   minute apart. Development: its one-minute run of 8 November was purged with experiment 3.
   Experiment 4 takes a photo every 5 minutes, so its run of 61 photos 5 minutes apart (19
   November, 18:50 to 23:50 UTC) is used, reported as a 5-minute run and not compared directly with
   the 1-minute run (Aaron, 2026-11-20). Experiment 4 holds only tiny plants with very little green
   (Aaron, 2026-11-20), so this run says little about steadiness on larger plants.
5. Pictures of algae, blue mats, green soil and seedlings.
6. Time and memory per full photo on the development Pi 5 with the Hailo-10H, from the JPEG on disk
   to cell areas, under the `hardware` label. The Hailo-8 is not timed now: production is read only.
   It is timed when a model goes into the app (its own issue), through development first.

**Passes when all three hold** (Aaron, 2026-11-20; decisions, not measured thresholds):
- on the test cells of both rigs, mean IoU and mean area error at least as good as grow from leaf
  cores, and better on the 15 outlines;
- photo-to-photo change no larger than grow from leaf cores on the steadiness runs;
- a full photo in under 60 s on the development Pi, together with the app's other work.

**Test, once per set of test cells.** Improving the network happens before the test, as often as
needed: every change of network, labels or settings is tried and scored by cross-validation on the
training cells only. When the settings are fixed, the chosen network, compiled for each chip, is
scored once on the test cells and the 15 outlines, and the result is written up whatever it is. The
test answers one question: how well the network does on photos it has never seen, which is the
case for every future photo. Changing the network after looking at the test score and scoring it
again would fit it to those few cells, so the score would rise without showing how it does on new
photos. A network improved after the test is therefore scored on newly outlined cells from photos
it has not seen (for example from a later experiment), again once.

**Raw data.** Scripts, label lists and results in `experiments/round4-segmentation-nn/`. The copied
photos, labels, public data and models are on the work machine (`media-server`,
`~/temp.nobackup/npec-406-nn/`), too large for the repository; their lists and checksums are in the
experiment folder.

**Limits, known before the run.** One person's outlines, potato plants only, two rigs of the same
camera and lighting type. A network that passes is not shown to hold for other species, lights or
cameras; the varied brightness and colour in training only make that more likely.

### 44.1 How far plants reach past the corner tags (2026-11-20)

**Label: development check.** Whether a crop to the corner tags (450 to 499) would cut off plants.
Method (written in the analysis folder before the run): for each lit photo copied for 44, the
corner-tag quadrilateral from the calibration in effect, then the farthest plant pixel past each
side of it, found with the fixed green cutoff, in mm at the table plane. Small clumps are ignored
and the farthest clumps are checked by eye, so tag ink, labels, green paper squares and targets are
not counted. The fixed green cutoff finds about a third of a leaf (24), so this understates how far
leaves reach.

**Result.**
- Production, experiment 18, 222 lit photos: no plant pixel past the quadrilateral. The outer east
  and west trays reach past it (stored outlines up to 240 mm east and 223 mm west), but held tag
  sheets and targets, not plants.
- Development, experiment 4, 50 lit photos: none; the seedlings are small and every tray is inside.
- Development, experiment 3, 795 lit thumbnails (480 x 364, about 2.9 mm per pixel; the full photos
  were purged): plant at least 224 mm past the east side and 216 mm past the west side, reaching the
  photo edge, so these are lower limits. Most of it is trays standing partly past the tags; leaning
  alone reached 59 mm north and 13 mm south. 11 photos with people or a phone in view were left out.

**What follows.** A crop to the tags would cut off plants on some days, so it is not used (44,
Input). *Raw data:* `analysis/margin/` on the work machine (`RESULTS.md`, `METHOD.md`, picture sheet
`figures/top12_sheet.png`), copied into `experiments/round4-segmentation-nn/` with the results.

### 44.2 Training and cross-validation on the training cells, stages A to F (2026-11-20 and 21)

**Label: development check.** Training cells only (42: production 17, development 25; log 34.2
corrects the development count from 24). No test cell was opened, and the 15 outlines of section 24
were not used: both are kept for the single test (44, *Test*).

**What was built, where it departs from the method.**
- *Labels.* Grow from leaf cores at the setting of log 34.1 (core 0.07), with the soil-level rule of
  log 39, on 293 copied photos (production 184 over 33 UTC days, 18 of them plant-free negatives;
  development 109 over 8 days). The photos of production test days were left out. Chosen over SAM 3 and
  SAM 2.1 on the 30 corrected training cells (mean IoU 0.908, 0.793 and 0.687). Two rules were added
  after Aaron checked a sheet of 12 labelled photos. Plant pieces brighter than 160 (glare on seed
  domes and water) became not plant: 12,401 px of 84 million. Pieces of at most 600 px were also seeded
  from olive pixels (G - R above -10), which added 154,195 px of smallest seedlings. Outside every
  tray is ignore. Aaron approved the labels on 2026-11-20 ("not perfect, but good enough to move on").
  Tray 8 (a synthetic plant) is ignore. Trays 9 to 12 (paper, targets, empty pots) are not plant.
- *Network.* A U-Net with a MobileNetV2 encoder (the shape of the model zoo's `unet_mobilenet_v2`),
  built with `segmentation_models_pytorch` 0.6.0, with the encoder starting from ImageNet weights.
  Two classes, plant and not plant.
- *Training.* 256 px tiles at half resolution, cut from 320 px patches shifted up to 32 px. Brightness
  and colour were varied. Loss: binary cross-entropy plus Dice. AdamW, learning rate 5e-4 with 150
  warm-up steps, then cosine to zero. Batch 24. One patch in eight came from Aaron's 42 training cells.
  Last weights kept, no early stopping. Work machine: one RTX 2060 SUPER, 8 GB.
- *Reading a photo.* 256 px tiles every 192 px. Next to each tile edge, the outputs are blended over
  32 px, so the middle of each tile is kept. Production cells are read from the whole photo.
  Development cells are read from the crop alone, because the full photos of development experiment 3
  were purged (44).
- *Scoring.* Cross-validation by UTC day in 5 folds (`results/train_cv_folds.csv`). Each cell is
  scored once, by the fold model that never saw its day. IoU and area ratio (network px / truth px)
  per cell; area error is mean |area ratio - 1|.
- *Keep test, per change* (Aaron, 2026-11-20; a decision, not a measured threshold). A change is kept
  only if it beats the current best on both rigs, in mean IoU and in mean area error, each by more
  than the standard deviation over folds of the paired per-fold difference.

**Results.** Mean IoU and mean area error, 42 training cells. Production has 17 cells, development 25.

| Stage | What changed against the current best | Production IoU | Production area error | Development IoU | Development area error | Kept |
|---|---|---|---|---|---|---|
| grow from leaf cores | (not a network; the label source) | 0.885 | 11.4% | 0.968 | 2.9% | |
| A | network at half resolution, 15 epochs | 0.847 | 12.5% | 0.936 | 3.6% | first best |
| A, full resolution | full instead of half resolution | 0.873 | 11.0% | 0.930 | 3.9% | no |
| B | tiles read at half-tile stride (128 px), outputs averaged | 0.848 | 12.5% | 0.936 | 3.7% | no |
| C | training patches shifted up to 128 px instead of 32 | 0.864 | 11.2% | 0.942 | 3.1% | no |
| D1 | first trained on 6 public sets (below), then ours | 0.872 | 10.3% | 0.937 | 3.8% | no |
| D2 | first trained on all 7 public sets, then ours | 0.871 | 10.8% | 0.939 | 3.6% | no |
| E | 40 epochs instead of 15 | 0.878 | 9.4% | 0.940 | 3.3% | no, missed by 0.0013 |

- *No change passed the keep test.* C, D1, D2 and E each lifted stage A's weakest fold, from mean IoU
  0.779 to about 0.86. That fold is production 24 to 27 October, which holds seedling A01. Each change
  moved the other folds by 0.02 or less. E was better than A in 5 of 5 folds, D1 and D2 in 4, C in 3.
- *Full resolution* was better on production (0.873 against 0.847) and worse on development, so half
  resolution stayed. This followed the rule Aaron set before any score was seen (README, step 3).
- *On the 30 truths Aaron corrected* (the other 12 are accepted grow drafts, where grow scores 1.000
  by construction):
  - production: E 0.860 IoU and 10.6% area error, grow from leaf cores 0.804 and 19.3%;
  - development: E 0.939 and 3.2%, grow 0.960 and 3.6%.
- *Seedling A01* (237 px): grow from leaf cores finds nothing (IoU 0). Stage E reaches 0.689.
- *Final settings, stage E* (Aaron, 2026-11-21): stage A's settings trained for 40 epochs. E was
  chosen because it beat A in every fold and uses no outside data.

**Purple leaf tissue** (Aaron, 2026-11-21). Purple (anthocyanin-rich) living tissue is plant. Stressed
potato plants turn purple, though no whole purple leaf is in our photos yet.
- Cell B21: a reddish-purple stalk (896 px) became plant.
- Cells B12, B13 and B19: four reddish spots became plant (+1,278, +586 and +807 px at full
  resolution). They came from a check of the 15 largest of 31 reddish spots that the truths marked not
  plant. The other 11 stayed not plant, and the 16 smallest were not checked.
- Originals and a log of each edit: `analysis/labels/truth_edits/` on the work machine.
- Every stage was re-scored on the edited truths from its saved predictions, and no decision changed.
  The table above is before the B12, B13 and B19 edits. After them, development moves by 0.001 at most:
  grow from leaf cores 0.967 and 3.0%, E 0.939 and 3.3%.

**Plants never seen in training** (information, not a decision). ARADEEPOPSIS Arabidopsis rosettes on
blue mesh: 1,899 photos, labels from the authors' classes (healthy and anthocyanin-rich are plant,
senescent is not). Neither network had seen them. Pooled IoU:

| Method | Pooled IoU, all photos | Pooled area ratio, 444 purple-rich photos |
|---|---|---|
| grow from leaf cores | 0.40 | 0.68 |
| network, stage A | 0.59 | 0.47 |
| network, D1 | 0.61 | 0.50 |

On purple-rich rosettes every method finds half to two thirds of the plant. D2 had seen these photos in
pre-training and still finds only 0.53.

**Final network (stage F).** Stage E's settings, trained on every training day: 232 photos (the
flagged steadiness photos left out) and all 42 truth cells, in 25.9 min. On one whole production photo
(capture 28022), its mask and the held-out fold model's mask agree to IoU 0.970. Its scores on the
training cells (production 0.894, development 0.965) are not a result, because it saw those cells.

**Public sets** (D1 and D2 only; the final network uses none). D1 used:
- VegAnn: Madec et al. 2023, *Sci. Data* 10:302, doi:10.1038/s41597-023-02098-y, CC BY 4.0;
- ALED: Bell & Dee 2016, doi:10.5281/zenodo.168158, CC BY 4.0;
- Potato Leaf: Williams, MacFarlane & Britten 2023, doi:10.5281/zenodo.7938231, CC BY;
- Potato Canopy Cover: Maurya 2026, doi:10.17632/wg3rv2rddd.1, CC BY 4.0;
- WE3DS: Kitzler et al. 2023, *Sensors* 23:2713, doi:10.3390/s23052713, CC BY 4.0;
- Sugar Beets 2016: Chebrolu et al. 2017, *IJRR* 36:1045, doi:10.1177/0278364917720510, CC BY-SA 4.0.

D2 also used ARADEEPOPSIS: Schandry et al. 2020, doi:10.5281/zenodo.3946393, and Hüther et al. 2020,
*Plant Cell* 32:3674, doi:10.1105/tpc.20.00318, CC BY 4.0.

![Stage E against grow from leaf cores on 8 training cells](figures/44.2/stage-E-eight-cells.jpg)
*The same 8 training cells as in every stage. Columns: colour crop, Aaron's truth, grow from leaf
cores, stage A network, stage E network. Solid magenta is plant on a grey copy of the crop. IoU and
area ratio are above each panel. Each network panel is the fold model that never saw that day. Made
by `train_cv.py compare --stage E` on 2026-11-21; scaled-down copy of `scratch/406-train/stage-E.png`.*

![Training loss of the 5 stage E folds](figures/44.2/stage-E-loss.png)
*Training loss per epoch, 5 folds, 40 epochs. Copied from `scratch/406-train/stage-E-loss.png` on
2026-11-21.*

### 44.3 Compiled for both Hailo chips, and the loss from 8-bit numbers (2026-11-21)

**Label: development check, in Hailo's emulator.** No compiled model has run on a chip, and no rig
was touched.

**Method.**
- *Compiling.* ONNX opset 13, with the input scaling inside the compiled model, so it takes 8-bit RGB
  tiles of 256 x 256. Optimisation level 1, run on the CPU.
- *Calibration.* 1,024 tiles from training photos only, half with plant. Each fold model was calibrated
  only on its own training days.
- *Compilers.* Hailo-8 with Dataflow Compiler 3.33.1, Hailo-10H with 5.1.0, each matching its rig's
  HailoRT (44).
- *Scoring the 8-bit loss.* The 5 stage E fold models were quantised and run in the emulator. They were
  read and scored like the full-precision models (44.2). As a check, the full-precision tiles stitched
  by the same code gave stage E's saved masks with 0 pixels differing over all 42 cells.

**Compiled final network.**

| | Hailo-8 (production) | Hailo-10H (development) |
|---|---|---|
| Result | compiled, no unsupported layers | compiled, no unsupported layers |
| Optimise and compile time, work machine CPU | 25.8 + 1.8 min | 46.8 + 17.0 min |
| Contexts | 1 | 3 |
| Compiler's speed estimate | 147 tiles/s; about 2.9 s for one photo's tiles | none given for 3 contexts |
| File size | 6.2 MB | 6.1 MB |

**8-bit loss, cross-validated on the training cells.**

| Rig | Network | Mean IoU | Mean area error | Pooled area ratio |
|---|---|---|---|---|
| production | full precision | 0.878 | 9.4% | 0.967 |
| production | Hailo-8, 8-bit | 0.879 | 8.8% | 0.983 |
| development | full precision | 0.939 | 3.3% | 1.027 |
| development | Hailo-8, 8-bit | 0.936 | 4.1% | 1.032 |

- *Change from full precision to 8-bit,* with the standard deviation over folds:
  - production: IoU +0.001 (SD 0.005), area error -0.6 points (SD 2.3);
  - development: IoU -0.004 (SD 0.008), area error +0.8 points (SD 1.4).
  - Both are within fold-to-fold variation.
- *Hailo-10H* gives the same scores as Hailo-8 to the third decimal.
- *Seedlings* (10 cells): IoU 0.862 at full precision, 0.860 at 8-bit.
- *8-bit marks slightly more plant* on both rigs (pooled area ratio above).
- *Most of the development loss is one fold model* on the 9 November cells, which gain 4 to 6% in area.
- The final network's own 8-bit loss cannot be scored on truth, because it saw every cell. On 200
  check tiles, its 8-bit and full-precision masks agree to IoU 0.986.

**Speed.** The Hailo-10H was timed on the development Pi afterwards (44.6). The Hailo-8 is not timed:
it is on production, which is read only.

![8-bit against full precision on 8 training cells](figures/44.3/stage-G-8bit-eight-cells.jpg)
*The same 8 cells. Columns: colour crop, Aaron's truth, full-precision fold model, Hailo-8 8-bit,
Hailo-10H 8-bit, all in Hailo's emulator. Solid magenta is plant. Made by `final_fg.py stage_g` on
2026-11-21; scaled-down copy of `scratch/406-train/stage-G.png`.*

### 44.4 Against 8 cells outlined from nothing (added 2026-11-21, after the results of 44.2 were seen)

**Label: development check.** Not in the method of 44. It was added because every truth of 44.2
began as a grow-from-leaf-cores draft (44, *A known lean*). The 15 outlines of section 24 are kept for
the test.

**Cells.**
- 8 pots, 5 production and 3 development. They were drawn by fixed random seed from groups set before
  any cell was looked at: production seedling, blue mat, small plant, larger plant and reddish stalk;
  development small, large and pale seedling.
- No cell with yellow leaves was found: production has none (Aaron).
- No real reddish stalk was found either. The colour rule picked reddish soil, so H08 is a two-leaf
  seedling.
- Every cell is from a training day, so each can be scored by the fold model that never saw its day.
  A first draw from production test days was replaced (Aaron, 2026-11-21).
- Crop: the cell's stored corners plus 40 px on every side, native pixels.
- Code: `code/handlabel_select.py`. List: `results/handlabel/manifest.csv`.

**Outlines.**
- Aaron outlined the plant in Fiji on 2026-11-21, once, from the colour crop alone. No machine
  output was shown.
- Tools: the Wand and Polygon tools, by the written rules of the package README: living green and
  purple tissue is plant; yellow or dead leaves, soil, mat and pot are not; every leaf in the crop
  counts; soil gaps between leaves stay open.
- Masks: `results/handlabel/*_hand_mask.png`, 255 = plant.

**Scoring.** `code/score_handlabel.py`, over the whole crop:
- grow from leaf cores: the photo's training label (44.2);
- network: the stage E fold model that never saw the cell's day, at full precision.

| Cell | Rig | Plant | Outlined px | Grow IoU | Grow area ratio | Network IoU | Network area ratio |
|---|---|---|---|---|---|---|---|
| H01 | production | seedling | 261 | 0.709 | 1.38 | 0.723 | 1.36 |
| H03 | production | seedling | 541 | 0.580 | 1.72 | 0.668 | 1.50 |
| H08 | production | seedling | 513 | 0.619 | 1.61 | 0.611 | 1.63 |
| H05 | development | seedling | 295 | 0.554 | 1.80 | 0.643 | 1.56 |
| H07 | development | pale seedling | 1,382 | 0.705 | 1.39 | 0.666 | 1.50 |
| H04 | production | larger plant, blue mat | 14,467 | 0.802 | 0.82 | 0.820 | 0.83 |
| H02 | production | larger plant, blue mat | 30,090 | 0.919 | 0.94 | 0.916 | 0.92 |
| H06 | development | large plant | 22,286 | 0.925 | 1.01 | 0.923 | 1.07 |
| **Mean of 8** | | | | **0.727** | area error **40%** | **0.746** | area error **36%** |
| Mean, 5 seedlings | | | | 0.633 | | 0.662 | |
| Mean, 3 larger plants | | | | 0.882 | | 0.886 | |

**What it shows.**
- *Both methods make the same errors.* On seedlings they mark 1.4 to 1.8 times the outlined area,
  mostly as a ring around the leaves. On the two plants on blue mat they mark 0.82 to 0.94 times. This
  matches the blue-mat edge loss of 36.2.
- *The draft-based truths flatter both methods.* Grow from leaf cores scores mean IoU 0.885 on the
  production truths of 44.2, and 0.727 here.
- *The network is better on 4 of the 8 cells,* by up to 0.09 IoU (H03, H05), and worse on 4, by up to
  0.04. Eight cells cannot rank the two methods.
- *The network learned from grow from leaf cores' labels.* So it copies grow's edge, including the
  ring around seedlings.
- *On a seedling, the edge decides the area.* A ring 1 px wide around a 300 px seedling is about 20%
  of its area.

**Limits.** One pass by one person, so the outline's own edge uncertainty is not measured here. Aaron's
two passes on 15 larger plants in section 24 agreed to IoU 0.915 and 6% in area. Seedlings may vary
more. 8 cells, potato only.

![Hand outlines against grow from leaf cores and the network](figures/44.4/hand-outlines-against-methods.jpg)
*The 8 cells. Columns: colour crop, Aaron's outline drawn from nothing, grow from leaf cores, stage E
network (the fold model that never saw that day). Solid magenta is plant on a grey copy of the crop.
Made by `code/score_handlabel.py` on 2026-11-21; scaled-down copy of
`scratch/406-train/handlabel_scores.png`.*

### 44.5 What was not done, and the decision (2026-11-21)

**Not done.** Measures 1 to 4 of the method: the test cells, the 15 outlines of section 24,
trained on one rig and tested on the other, and the steadiness runs. So the pass test of 44 was not
applied. Measure 6, time on the development Pi, was done afterwards (44.6). The test cells and the 15 outlines stay
unopened, so they can still serve as a fair test later.

**What the work cost.**
- Training: up to 26 min per network (40 epochs) on the work machine's GPU. Stages A to F trained over 30
  networks.
- Compiling: about 28 min for Hailo-8 and 64 min for Hailo-10H, on its CPU.
- Aaron's time: checking the labels, the purple spots and the 8 outlines, on 20 and 21 November.
- In use, the network needs the Hailo on each rig: 2.3 s per photo on the Hailo-10H (44.6). Grow from
  leaf cores runs on the Pi's CPU, in about 2.9 s per photo (34.1).

**Assessment (Aaron, 2026-11-21).** The network costs time, needs extra hardware, and is similar in
quality to grow from leaf cores. It is worth using only if it does better across different crops.

**Decision.** Grow from leaf cores stays the plant-area method. The network does not go into the app
now. The development rig grows four or five different crops. When it holds more data, the network
and grow from leaf cores are compared again on those crops. That comparison needs:
- outlines drawn from nothing for each crop;
- the same timing as 44.6, repeated for any new network.

**Raw data.**
- In the repository, `experiments/round4-segmentation-nn/`:
  - `README.md`, step by step;
  - `code/`;
  - `results/`: per-cell scores; `stages/`, the page of each stage and the Hailo notes; `handlabel/`,
    the 8 outlines and their scores.
- On the work machine (`media-server`, `~/temp.nobackup/npec-406-nn/`):
  - labels: `analysis/labels-grow/`;
  - models: `analysis/train/runs/`, final network `s2_final_e40`;
  - compiled models: `hailo/final/`;
  - public data: `data/public/`, with checksums.

### 44.6 Time and memory for one photo on the development Pi with the Hailo-10H (2026-11-21)

**Label: development check.** Measure 6 of the method. Run on `npec-rig-01` between about 12:30 and 12:45
UTC, on Aaron's go-ahead. Issue #439 still held the `hardware` label. The app kept running experiment 4,
a photo every 5 minutes, and was not touched. The compiled model and the script were copied to `/tmp` on
the rig and removed afterwards. Memory was capped (`ulimit -v`, 4 GB), and the script ran at a lower
priority (`nice 10`).

**Chip alone.** `hailortcli benchmark`, 15 s per mode, random input: 282 tiles/s at batch 1 and at batch
8, with the chip at 45 to 51 °C. The compiler gave no estimate for this 3-context model (44.3).

**One full photo.** Script `code/pi_time_photo.py`, with the app's own Python and its decoder
(`npec_rig.images.decode_full`). It times every step from the JPEG on disk to a full-size plant mask.
Counting the mask per cell was not timed, as it is small next to these steps. Photo: development capture
23494 (19 November, 18:00 UTC, 9152 x 6944), read at half resolution as 432 tiles, batch 8, 3 repeats.

| Step | Time per photo, 3 repeats |
|---|---|
| Decode the JPEG | 0.61 to 0.62 s |
| Scale to half resolution | 0.04 s |
| Run 432 tiles on the Hailo-10H | 1.34 to 1.35 s |
| Blend the tile outputs | 0.15 to 0.16 s |
| Threshold and scale the mask back to full size | 0.14 to 0.15 s |
| **Total** | **2.28 to 2.33 s** |

- Peak memory of the process: 1.0 GB, of the Pi's 8 GB.
- *The chip's mask against the full-precision network*, same photo, half resolution: IoU 0.987, area
  ratio 0.996.
- *Against the pass test of 44* (under 60 s, together with the app's other work): it passes, at about
  4% of the limit. For comparison, grow from leaf cores takes about 2.9 s per photo on the Pi's CPU
  (34.1). Speed therefore gives neither method an advantage.
- *Limits:* one photo, one rig, 3 repeats. The app was idle between its photos, so this does not show the
  time with a Reprocess or an export running alongside.
- *Raw data:* `results/pi_timing_hailo10h.md`; the chip's output for the photo is on the work machine,
  `hailo/final/pi_timing/`.

## 45. M3 acceptance tests: 24 hour photo count, reboot, CSV, disk headroom (issue #67, written 2026-11-20, after the records were read)

**Label: development check.** PLAN.md's M3 test list: unattended 24 h at exactly the expected
photo count; reboot mid-run, it resumes; download `captures.csv` and open it in Excel; the disk
headroom readout matches `df`. The timelapse scrub on the same list is not part of this test: the
timelapse (#64) is not built and may be cut. Aaron decided on 2026-10-27 that the count is read from
the records of the running potato experiment, with no new run. This section was written after
those records were read, so it is not a check fixed before the data.

**Data.** Production (ac-testing), experiment 18 "Potato Plants v001", one photo every 60 s since
2026-10-22 08:40:51 UTC, app version a6632d6 on 13 to 17 November (section 37) and main 6fa155a on 2026-11-20. Read
on 2026-11-20 with read-only SQLite connections over ssh, the server logs in `/tmp` and `df`;
nothing written on production. Days are UTC dates.

### 45.1 Photo count per day

The scheduler writes one `scheduled_photo` row for every due photo, taken or missed (#62). Count of
rows and of rows with no photo, per day:

| Days | Due per day | Taken | Not taken |
|---|---|---|---|
| 23 Oct to 16 Nov (25 days) | 1440 | 1440 each day | 0 |
| 17 Nov | 1440 | 1429 | 11 |
| 18 and 19 Nov | 1440 | 1440 each day | 0 |

22 October (from 08:41) and 20 November (to 15:00) are partial days with 0 not taken. As an
independent count, the `capture` table holds 1440 photos of experiment 18 on each of 24 October,
1 November, 18 November and 19 November, the days sampled. App restarts on 10, 11, 13 and 20
November (two on 20 November) lost no photo.

**17 November.** One photo was due while the app was stopped (07:06 UTC) and carries that reason.
The other 10 slots have no photo and no reason. The server logs show why: while the production
Reprocess of section 37 ran, the database was locked (17 and 39 `database is locked` errors in the
logs of 07:08 and 12:31 UTC). **11 photos were taken and saved to disk with their JSON** (12:29 and
14:07 to 14:43 UTC) but their database row was not written ("Could not add the photo ... to the
database"). None of the 11 has a `capture` row, so the Gallery, the readings and the export leave
them out, and nothing on a page says so. This was reported on #439 (moved to Round 4, High). No
such failure appears in the production logs since 17 November 14:49 UTC.

**Result: pass on 27 of 28 full days**, each unattended. 17 November was not unattended (Reprocess
and restarts) and fails by 11 photos, from the database lock, not from the scheduler.

### 45.2 Reboot mid-run, it resumes

Not run on production: production has not been rebooted since 2026-10-21 14:57 UTC, and the app
there is started by hand, not by the `npec-rig` service (`systemctl` reports it not found), so
after a reboot it would not start again by itself. Aaron accepted the development tests of #62
instead (2026-11-20): on npec-rig-01 with a test experiment taking a photo every minute,
`sudo systemctl reboot` on 2026-10-23 (service up 10 s after boot, every slot taken, 6 photos, 0
missed; PR #285), and on 2026-11-02 a reboot and a boot without network time, both pass (PR #344,
#62's comments).

**Result: pass on development.** Production resumes after a reboot only once it runs the
`npec-rig` service.

### 45.3 CSV download

The data export of experiment 18 made on production at 09:47 UTC on 2026-11-20 (48.9 MB zip, data
only) was copied to the controller and every CSV read in full with Python's `csv` reader:

| File | Rows | Columns | Every row the same width |
|---|---|---|---|
| `captures.csv` | 41,820 | 18 | yes |
| `tray-readings.csv` | 301,335 | 15 | yes |
| `cell-readings.csv` | 5,998,520 | 15 | yes |
| `time-in-table-location.csv` | 12 | 7 | yes |

Opened in Excel by Aaron, 2026-11-20, the same export:

| File | In Excel |
|---|---|
| `captures.csv` | Opens, after a data conversion prompt |
| `time-in-table-location.csv` | Opens, no prompt |
| `tray-readings.csv` | Opens, no prompt |
| `cell-readings.csv` (700 MB) | Does not open. It is also over Excel's limit of 1,048,576 rows |

Which columns of `captures.csv` the conversion prompt is about was not recorded.

**Result: pass for `captures.csv`, the file PLAN.md names, and for the tray and location files.
Fail in Excel for `cell-readings.csv`**, the per-cell areas researchers need most; it reads in
full with Python's `csv` reader.

### 45.4 Disk headroom against `df`

On production at about 15:00 UTC on 2026-11-20, `/api/about` reported 683,642,777,600 bytes free
and `df -B1` on `/var/lib/npec-rig` reported 683,642,777,600 bytes available: the same number.
The app also showed 12.1 GB written per day and 56.6 days left.

**Result: pass.**

**What this does and does not cover.** One rig and one experiment at a 60 s interval. The count
shows the scheduler takes every photo while the app is up; it does not show that every photo
reaches the database while another job writes to it (17 November, #439). The reboot test is on
development, not on production. Excel was tried once, on one computer; its version was not recorded.

## 46. Dark pots: a noise-aware rule that adapts to each photo (issue #497, part 1 of #484, method written 2026-11-24, revised the same day after Aaron's review, before any pixel was measured)

**Label: development check.** Grow from leaf cores, the Gallery's default method, reads empty dark pots
as plant. On production, tray 4 after the harvest of 23 November read 4,856 to 11,789 mm² grown against
19 to 54 mm² by the fixed green cutoff (#480 finding 1, #484). Section 42's verdict "grow from leaf
cores needs no floor" covered soil, not dark pots, and is reopened (Aaron, 2026-11-23).

**Cause.** Greenness is a ratio, `(2G - R - B) / (R + G + B)`. Near black the denominator is small, so
a few levels of JPEG noise decide the ratio: a pixel of RGB about 9,12,10 has greenness about 0.12 and
passes as a leaf core, while the pots around it (about 7,7,7) have greenness 0 and pass the lower
cutoff, and grow joins them. The error is in code levels, not in brightness as such.

**What was rejected (Aaron, 2026-11-24), and why it is not tested.** Lighting differs between
experiments and chambers and cannot be controlled, so:

1. *A fixed brightness limit* (`R+G+B` or the largest channel below a number): a number measured on
   November photos may not hold under other light.
2. *A limit relative to the AprilTags in the same photo*: tags are not always black and white, and are
   not as deep black as the pots.
3. *A limit relative to the tray's own soil brightness*: it fails under blue mats and on emptied
   trays, which are the cases this fixes.

**The rule under test (noise-aware).** A pixel may be a leaf core, and may be grown into, only if its
green exceeds red by more than noise can produce, in actual code levels:
`G - R > k * sigma`, with `sigma` the noise (standard deviation, in code levels) of a pixel of that
photo, and `k` a single dimensionless factor. `G > R` is already required of a core
(`segmentation.grow_from_cores`); this makes the margin a measured quantity instead of 1 level.
Whether the rule also needs the blue channel (`G - B`) is looked at in the data, not assumed. The
noise should depend on the camera's analogue gain (recorded in every capture's sidecar as
`sensor_metadata.AnalogueGain`, with `ExposureTime` and `DigitalGain`) and on the JPEG quality
(`photo_quality`, #359), not on how bright the room is. That is a hypothesis, tested below.

**Question.** Does one `k` work in every condition below: it removes the pots' false plant without
removing leaves?

**Conditions and data (production only, read-only; nothing run or written on the rig).**

| Condition | What | Available |
|---|---|---|
| Before and after the harvest | Experiment 18, trays 4 to 6 (after 23 November), trays 1 to 3 (after 16 November), the same trays with plants before | Yes |
| Another layout | Experiment 20, a dummy run, not a real experiment (Aaron, 2026-11-24): a blue 4 x 5 tray with the green target and a paper tag sheet, the other cells empty with no pots (from 24 November 07:33 UTC, 300 s interval; folder `2026-11-24_d0fc0d74`) | Yes, 6 photos copied (09:00 to 10:00 UTC, two of them while the light was still changing), nothing run on the rig |
| Time of day | Morning, midday, evening, lit and counted (section 43) | Yes |
| Different gains | See the limit below | **Not on lit photos** |
| Both JPEG settings | `photo_quality` of each photo | To be read from the sidecars; only the settings really used are tested |
| Development rig | Experiment 4 "Dario 13 Emergence", `2026-11-13_f991a199` | Yes since Aaron's answer of 2026-11-24: 5 photos copied read-only with `rsync` (JPEG 85, 4:4:4, lit at gain 1.0 and 1.5, lights off at gain 4.0). No tray outlines (the rig's API was not asked), so only fixed rectangles |

*What the sidecars show.* On a sample of 12 lit photos of experiment 18 (20 to 23 November at 07:00,
13:00, 20:00 UTC) and the first lit photo of experiment 20, every one has analogue gain 1.0 and
exposure about 1.7 ms (auto exposure converged); the photos at gain 4.0 are the lights-off ones (02:00
to 06:00 UTC, exposure tens of ms), which the app leaves out. So lit production photos carry **one**
gain, and the gain dependence of the noise cannot be tested on counted production photos. It can be
looked at on the lights-off photos of the same pots (gain 4, no plant seen), which are not counted
photos, as a check on whether the noise rises with gain; it is not a test of the rule on leaves.

**Pixels.**

1. *Empty-pot pixels.* Emptied trays of experiment 18 and any empty pots in experiment 20: the cells
   the app places (`tray_placement.place_cells`), every pixel inside the opening that is not blue or
   white or in the tag's enlarged square (the app's own rules), in cells judged empty by looking at the
   crop. The list of cells is kept. This is chosen by eye because no rule for "empty pot" exists.
2. *The 60-cell reference set (section 33)*: the lossless crops and Aaron's truth masks.
3. *Dense late-November canopy, an upper bound.* Photos of experiment 18 trays with full canopy,
   16 to 22 November, run through `grow_from_cores` as the app does. The pixels of the app's own grown
   mask that the rule would remove, as a share of the mask, are an **upper bound** on the shaded leaf
   the rule could cost: some of them are false plant, and there is no hand outline of them. No new
   outlines are drawn (Aaron, 2026-11-24).

**How `sigma` can be found (the options reported to Aaron; the choice is his, see below).** The test
runs the chosen option; the options are compared on the same photos if time allows.

- *(a) A table, gain to noise,* measured once from stored photos of a still, dark pot, applied by the
  photo's recorded gain and JPEG quality. Cheap, no circularity in use. Needs photos at each gain and
  quality: lit production has only gain 1.0.
- *(b) Measured in each photo from the image,* from the noise of pixels known not to be plant: for
  example the difference between each pixel and the median of its neighbours, taken in dark flat
  areas of the tray (pot, plastic, tag), as a robust spread (median absolute deviation). It adapts to
  gain, JPEG quality and sensor, and to a photo whose settings are not recorded. The risk is
  circularity: if a tray is all pot, the pots are the sample, and the spread of a dark area of noise
  is the very thing being thresholded. It is avoided by taking the noise from pixels of a
  different kind, or by checking that the estimate does not move when the pots are removed.
- *(c) A fixed floor in code levels* (`G - R` at least a few levels), with its gain dependence
  checked. Simplest, and needs the least code. It holds only as far as the noise does not move with
  gain and JPEG quality; the data here show one gain, so that check is not complete.
- *Ordinary exposure state instead of gain:* use `ExposureTime` times gain (the E of section 43) as
  the predictor. Not tested separately; E is already about 1.7 ms times 1.0 on every lit photo.

**What is reported.**

1. The noise in code levels, in each photo, for pot pixels: standard deviation and median absolute
   deviation of `G - R`, and of each channel, per photo, with its gain, exposure and JPEG quality; by
   time of day.
2. The false-plant pixels (what `grow_from_cores` marks in an emptied tray): their `G - R` (code
   levels) and their `R+G+B`, percentiles 1, 50, 99, 99.9 and the maximum.
3. For each `k` in 0 to 12 in steps of 1: (a) the emptied trays' grown area, (b) the 60 reference
   cells' IoU and area ratio against truth, (c) the canopy upper bound, all by the app's
   `grow_from_cores` with the rule applied in an experiment-side copy (a pixel failing the rule is not
   a core and is not grown into), so no app code changes.
4. Whether one `k` serves all conditions, or whether the best `k` of each condition differs.
5. **Grown over fixed area on ordinary readings:** from the 183 hourly tray readings of 16 to 23
   November (`~/temp.nobackup/rig-copies/ac-testing/review-434/readings/`), the ratio
   `grown_area_mm2 / fixed area` per tray reading, percentiles and largest, and for tray 4's false
   readings. This is for Aaron's decision on #484's "many times the fixed area" warning factor. No
   factor is chosen here.

**Pass and fail, decided before any pixel is measured.** A single `k` **passes** if at that `k`, in
every condition that has data:

1. the false-plant pot pixels fall to under 1% of their number without the rule (**placeholder**),
   and emptied trays read about the fixed cutoff's 19 to 54 mm² (I take 60 mm², a **placeholder**, as
   the most that counts);
2. on the 60 reference cells the mean IoU loses at most 0.005 (**placeholder**) and the area ratio
   stays within 0.02 of the figure without the rule (**placeholder**). *Corrected 2026-11-24 on Aaron's
   instruction: this was first written as "not below section 34's 0.874 by more than 0.005", a
   comparison with whole-photo runs that these crops do not reproduce (they score 0.926 without the
   rule, 46.4). The loss is judged on the same cells, without the rule.*
3. the canopy upper bound is at most 1% of the grown mask on every photo (**placeholder**).

The placeholders put a number on "about" and "small"; they are decisions made here, not measurements,
and the full table over `k` is published so anyone can use others. If no `k` passes in every
condition, the result is **"no single `k` works"** and this section says so, with what fails, before
anything is coded in #484.

### 46.0 Amendments before measuring (Aaron, 2026-11-24) and what was added after

Written before any area was measured, from Aaron's answers:

1. **The noise estimate.** Methods (b) (noise measured in each photo, above) and (c) (a fixed floor in
   code levels) are run side by side on the same photos and both are reported. Method (a) (a table of
   noise against gain) is used only as a side check, on the lights-off photos at gain 4.0.
2. **Gain.** Counted production photos all have analogue gain 1.0, so what is tested is stated as
   "counted production photos at gain 1.0 only" (46.7). Development's photos are also read, to look
   for lit photos at another gain.
3. **Pass numbers as written above** (all placeholders): emptied trays at most 60 mm², the 60 cells'
   mean IoU loses at most 0.005 against the same cells without the rule, area ratio within 0.02 of the ratio
   without the rule, canopy upper bound at most 1% of the grown mask on every photo, false-plant pot
   pixels under 1% of their number without the rule.
4. **Experiment 20's blue tray** is a test condition: (a) its green target (a known object: the flat
   target of section 17.5, 149.9 x 149.8 mm by callipers, 22,455 mm² nominal) must keep its grown area;
   (b) its empty cells, which hold no pots, must read about 0 mm². The app reads the target at 23,600
   to 24,600 mm² with the rule off (5 to 10% above the nominal area; the target lies on the tray top at
   100 mm, and this section does not look into why), so the rule-off reading is the reference. No
   number for "keep" was set before measuring; the change is reported.

**Added after rule A had been measured.** Rule A (`G - R > thr`, as written) was run first and removed
about half of every reference cell (46.2). A second form, **rule B**, was then tried: the greenness
test keeps its cutoff and its numerator must clear the cutoff by more than `thr` code levels,
`(2G - R - B) - cutoff x (R + G + B) > thr`, with the core cutoff on cores and the lower cutoff on
growth. In `thr = 0` it is the app's own test. Rule B was chosen because rule A had failed, so it
is not a test fixed before the data; the same pass numbers are used on it. In method (b) the noise for
rule B is measured on `2G - R - B` (the residual about its 15 x 15 neighbourhood mean) and for rule A on
`G - R` (about the neighbourhood median), in the darkest tenth of the pixels inside the trays' outlines
(by rank in each photo, no fixed value), as a root mean square. The robust spread first tried
(median absolute deviation) is 0: most dark pixels have a residual of exactly 0.

*What the code does.* `experiments/497-dark-pots/code/rule.py` is a copy of `grow_from_cores` with the
rule added; with the rule off it gives the app's mask pixel for pixel (checked on a crop with
`code/check_copy.py`: 0 pixels different), and its pixel count on every full photo equals the count the app
stored (for example 286,088 px for tray 4 on 23 November 13:00). Tray outlines and tags are the ones
the app stored, read from the rig's API (`GET /api/captures/trays/...`) and kept in `data/api/`;
the tag square is taken from cell A1's corners shrunk from the cell (about 59 mm) to the tag (40 mm).

### 46.1 Data used

| Condition | Photos | What was read |
|---|---|---|
| Experiment 18, emptied trays | 23 Nov 11:00, 12:00, 13:00, 14:00 UTC (4 photos; tray 4 emptied about 11:00, tray 5 about 13:00, tray 6 about 14:00) | trays 4 to 6 once empty (the app's fixed cutoff reads 6 to 54 mm²) |
| Experiment 18, canopy | 18 Nov 13:00; 20 Nov 13:00, 20:00; 22 Nov 09:00, 13:00, 20:00; 23 Nov 09:00 (7 photos) | trays 4 to 7 with plants (fixed cutoff 7,100 to 14,200 mm²) |
| Experiment 18, green target | the same 11 photos | tray 10 |
| Experiment 20 | 24 Nov 08:09, 08:34 (light still changing, so not counted by the app), 09:04, 09:29, 09:44, 09:59; the sweeps use all 6, the cell readings of 46.8 only the 4 counted | tray 10: green target, tag sheet, empty cells |
| 60 reference cells (section 33) | the lossless crops with Aaron's truth masks | 30 production, 30 development; the lower cutoff given as the draft's (the whole tray's, from the manifest) |
| Development, experiment 4 | 23 Nov 12:00 and 20:00, 24 Nov 08:05 (gain 1.5), 10:00; lights off 24 Nov 05:00 (gain 4.0) | two fixed rectangles over two trays of seedlings on soil plugs |
| Lights-off, experiment 18 | 24 Nov 03:00 and 07:00 | the outlines of trays 4 to 6 as at 23 Nov 14:00 |

Photos are at `~/temp.nobackup/rig-copies/ac-testing/497-dark-pots/` and `.../npec-rig-01/497-dark-pots/`
(not in git); experiment 18's JPEG setting is 75, 4:2:0 and development's is 85, 4:4:4. Trays 1 to 3 of
experiment 18 left the table on 16 November and have no pots left to read.

### 46.2 Rule A, `G - R > thr`: fails on the reference cells at every value

On the 60 reference cells the mean IoU is 0.926 with no rule, **0.551 at `thr = 0`**, 0.505 at 2, 0.449 at
4, and 0.214 at 12 (method (c)); method (b) is lower still. Rule A leaves out every pixel the lower
cutoff admits with green not above red (leaf edges, grey pixels joined to a leaf, shaded leaf) and the
reference masks contain many of them. It does cut the emptied trays to 9 mm² at 2 levels. It loses
0.375 of IoU on the same cells (0.926 to 0.551) against the 0.005 allowed, and is not considered further; the numbers are in
`data/summary_levels.csv` (form A).

### 46.3 Rule B: emptied trays, empty cells, the target

Method (c), floor of N levels (largest of the 4 emptied photos' readings of trays 4 to 6; share of the
false-plant pixels left; the app's mask has 286,088 px, 11,789 mm², on tray 4 at 13:00):

| N | Emptied trays, largest mm² | False-plant pixels left | Experiment 20 and tray 10, other than the target, largest mm² | Target, change in grown area (17 photos) |
|---|---|---|---|---|
| 0 (no rule) | 11,789 | 100% | 413 | 0 |
| 1 | 357 | 4.1% | 600 | -0.30 to -0.10% |
| 2 | 96 | 1.4% | 577 | -0.61 to -0.31% |
| **3** | **45** | **0.73%** | **34** | **-0.72 to -0.43%** |
| 4 | 16 | 0.28% | 23 | -0.77 to -0.51% |
| 5 | 9 | 0.14% | 16 | -0.87 to -0.59% |
| 8 | 2.8 | 0.02% | 6.8 | -1.19 to -0.78% |

(The tray 10 column covers both experiments' photos: patches in the dark cells that hold no pot or that sit
beside the target. The target's change is measured on the target alone: what survives an opening of 201 px
of the app's mask, widened by 15 px, so the patches in the dark cells that touch it are not counted;
`code/target_zone.py`. With the rule off the target's zone holds 565,000 to 573,000 px.) Method (b), k
times the photo's own noise: **k = 3 gives 58.8 mm² and 0.91% left** (just inside 60 mm² and 1%); k = 2
gives 136 mm² and 1.7%, k = 1 gives 1,135 mm² and 10.5%.

*The false plant at a floor of 3.* What it removes is picture 46a, picture 46b and the table above: in
the emptied tray 4 at 13:00 the app counted 286,088 px and the floor of 3 leaves 1,026 px (42 mm²;
`figures/46/tray4-emptied-2026-11-23T1300.jpg`). The pixels it counts as plant have a margin of
under 1 level in 83.8% of the cases, under 4 levels in 98.7% and under 9 in 99.9% (margins are floored to
whole levels before they are counted; `figures/46/margin-cdf.png`).

### 46.4 Rule B: the leaves

*The 60 reference cells* (mean IoU against Aaron's masks; area ratio, mask over truth, pooled):

| | No rule | N = 1 | N = 2 | N = 3 | N = 4 | N = 5 | k = 1 | k = 2 | k = 3 |
|---|---|---|---|---|---|---|---|---|---|
| All 60 | 0.926 / 1.046 | 0.905 / 1.034 | 0.897 / 1.024 | 0.888 / 1.015 | 0.878 / 1.006 | 0.869 / 0.998 | 0.867 / 0.992 | 0.785 / 0.946 | 0.663 / 0.886 |
| 38 corrected by Aaron | 0.911 / 1.050 | 0.888 / 1.038 | 0.883 / 1.028 | 0.879 / 1.018 | 0.874 / 1.010 | 0.867 / 1.002 | 0.864 / 0.996 | 0.796 / 0.951 | 0.675 / 0.894 |
| 30 production | 0.899 / 0.988 | 0.860 / 0.950 | 0.847 / 0.936 | 0.833 / 0.922 | 0.818 / 0.907 | 0.804 / 0.895 | 0.812 / 0.902 | 0.707 / 0.823 | 0.555 / 0.702 |
| 30 development | 0.954 / 1.048 | 0.951 / 1.038 | 0.947 / 1.029 | 0.943 / 1.019 | 0.939 / 1.011 | 0.934 / 1.003 | 0.923 / 0.997 | 0.863 / 0.952 | 0.771 / 0.895 |

(The rows by group come from `code/analyze.py`, written to `data/ref_iou_by_group.csv`.) The mean IoU of 0.926 with no rule is above section 34's 0.874 to 0.879, because these crops are scored with
the draft's own lower cutoff and 21 of the 60 truth masks are accepted drafts (section 33); the loss is
therefore taken against the same cells without the rule. **Method (c) loses 0.021 at N = 1 and 0.038 at N = 3
(0.066 on production's 30 cells), against the 0.005 allowed: it fails at every N from 1.** (Held to an
absolute 0.869, the 60-cell mean would pass to N = 5; that is not the number fixed, and it is not used.) Method (b) measures the noise of each crop at 3.1 to 7.7 (production, median 4.8)
and 4.7 to 9.3 (development, median 6.5), so k = 1 is a floor of 3 to 9 levels and loses 0.03 to 0.09 at k = 1.

*Dense canopy, an upper bound on the leaf a rule could take.* Share of the app's mask the floor removes, per
tray and photo, at N = 3 (trays 4 to 6: 0.07% to 0.50%; tray 7, 8 photos: 0.18%, 1.15%, 1.36%, 6.63%, 1.48%,
0.91%, 2.22%, 2.58%). Tray 7 is above 1% on 6 of 8 photos, so the pass number (1% on every photo) is not met.
The removal is not spread over leaves (`data/tray7_cells.csv`): on 22 November 09:00 it is 97% in cell D5,
a black pot where the app counted 23,835 px (6.6% of the tray) on that photo and 213 px on 18 November
(`figures/46/tray7-canopy-2026-11-22T0900.jpg`), and in the other photos about a third of it is in cell C1,
a plant with dark leaves, of which the floor of 3 removes 11% to 47% of the pixels the app counts (1,116 to
2,536 of 4,961 to 10,562 px). So the upper bound mixes false plant, correctly removed, with a real cost on dark leaves that
no hand outline measures. On development's seedlings (JPEG 85; `data/dev_rect.csv`) a floor of 3 removes 6.5%
to 8.3% of the app's mask of one tray (left, 9,200 to 14,800 px) and 1.6% to 2.6% of another (top right,
99,000 to 112,000 px), 6.5% and 1.6% on the one photo at gain 1.5 against 7.8% to 8.3% and 2.1% to 2.6% on the two at gain 1.0 (the three photos differ in more than gain, so one photo at 1.5 shows nothing about gain).

### 46.5 Noise: how it moves with the photo, the gain and the settings

Method (b) reads the noise from the image. In the darkest tenth of the tray pixels it gives, in code levels
of `2G - R - B` (`figures/46/noise-estimate-by-condition.png`):

| Photos | Noise by method (b) |
|---|---|
| Experiment 18, 4 emptied-tray photos | 0.82 to 0.95 |
| Experiment 20, 6 photos | 1.04 to 1.13 |
| Experiment 18, 7 canopy photos | 2.75 to 3.96 |
| Reference crops, production, 30 | 3.1 to 7.7 |
| Reference crops, development, 30 | 4.7 to 9.3 |

The estimate follows what is in the trays, not the camera: the same camera at the same gain 1.0 and the same
JPEG setting gives 0.9 over empty pots and 3.1 over canopy, a factor of 3.4 (about 2.9 to 4.8 from the ranges above, 0.82 to 0.95 against 2.75 to 3.96). That is the circularity: the darkest
tenth of an emptied tray is the pots themselves, whose noise is not the noise of a leaf's shade. With
k = 3 the emptied trays are just inside the pass number (a floor of about 2.7 levels) while on canopy photos
the same k is a floor of 8 to 12 levels.

*Side check, method (a), gain.* The noise of the same pixels, root mean square of the residual of `2G - R - B`
(all pixels of the region, then the darkest tenth; `data/noise_vs_gain.csv`):

| Photo | Gain, exposure | JPEG | Mean R+G+B | All | Darkest tenth |
|---|---|---|---|---|---|
| Production, trays 4 to 6, 23 Nov 14:00 | 1.0, 1.8 ms | 75 4:2:0 | 120 | 2.85 | 0.87 |
| Production, 23 Nov 13:00 | 1.0, 1.7 ms | 75 4:2:0 | 213 | 2.62 | 0.77 |
| Production, lights off, 24 Nov 03:00 and 07:00 | 4.0, 66.5 ms | 75 4:2:0 | 1.5 | 0.53 | 0.54 and 0.56 |
| Development, left tray, 23 Nov 12:00, 20:00, 24 Nov 10:00 | 1.0, 3.5 ms | 85 4:4:4 | 194 to 200 | 4.29 to 4.35 | 2.35 to 2.39 |
| Development, 24 Nov 08:05 (lit, converged) | 1.5, 16 ms | 85 4:4:4 | 197 | 4.34 | 2.32 |
| Development, lights off, 24 Nov 05:00 | 4.0, 66.5 ms | 85 4:4:4 | 4.1 | 1.10 | 0.86 |

On development, a lit photo at gain 1.5 has the same noise as the three at gain 1.0 (4.34 against 4.29 to
4.35). The lights-off photos at gain 4.0 are almost black (mean R+G+B 1.5 and 4.1), the sensor is clipped at
0, and their noise is lower, not higher. So **how the noise grows with gain is not shown**: no counted
production photo has a gain other than 1.0, the only lit photos at another gain are development's 11
converged photos at 1.5 at about 08:05 UTC, and the lights-off photos carry no information on it. Development's
JPEG (85, 4:4:4) reads about 1.6 times the production noise on pixels that differ in content (soil plugs
against canopy), which is not a comparison of the settings alone.

### 46.6 Grown area over fixed area on ordinary readings (for the warning factor)

From the 183 hourly readings of production (16 to 23 November, `review-434/readings/`), counted readings
of trays with a fixed area of 100 mm² or more: **548 tray readings in 111 photos**. The ratio of the
grown to the fixed area is 0.98 to 1.65 (median 1.10; 5th percentile 0.99; 95th 1.34; 99th 1.54). By tray:
tray 4, 1.06 to 1.63; tray 5, 1.08 to 1.65; tray 6, 1.06 to 1.31; tray 7 (green squares and leaves), 0.99 to 1.11;
tray 10 (green target), 0.98 to 1.00. The 14 counted readings of trays with a fixed area under 100 mm²
are all above 2.5: trays leaving on 16 November at 11 to 32 mm² fixed read 2.6 to 6.4 times
(33 to 186 mm² grown), and the dark pots of tray 4 read 133 to 272 times (4,856 to 11,789 mm² grown, fixed 19
to 54 mm²), trays 5 and 6 read 10 to 15 times (69 to 161 mm²). Among ordinary readings the ratio never
reaches 2; among small readings a ratio is large for areas that are themselves tiny. The factor, and
whether to ask for a minimum area, are Aaron's decisions; none is proposed here.

### 46.7 Verdict, what it covers and does not

**No single pixel rule passes every number fixed before the measurement. Nothing is coded.**

| | Rule A (`G - R`) | Rule B, (c) floor of N | Rule B, (b) k times noise |
|---|---|---|---|
| False plant removed, emptied trays at most 60 mm², under 1% left | Yes from N = 2 | Yes from N = 3 (45 mm², 0.73%) | Yes only at k = 3 or more (58.8 mm², 0.91%) |
| Experiment 20's empty cells about 0 | Yes from N = 2 | Yes from N = 3 (at most 34 mm²) | Yes from k = 3 |
| Green target keeps its area | No (-0.6 to -0.3% at N = 2) | -0.7 to -0.4% at N = 3; no number was set | -1.2 to -0.4% at k = 3 |
| 60 reference cells, IoU loss at most 0.005 (from 0.926) | **No: loses 0.375 at the smallest value** | **No: loses 0.021 at N = 1, 0.038 at N = 3** (0.066 on production's 30) | **No: loses 0.26 at k = 3** |
| Canopy upper bound at most 1% on every photo | No | **No: tray 7 loses 0.18% to 6.63% (the 6.63% is 97% a black pot in cell D5; without that photo, 0.18% to 2.6%, mostly cell C1's dark leaves)** | **No** |
| One factor across all conditions | No | No | **No: the noise estimate itself moves by 3.4 (2.9 to 4.8)** |

- **Method (b) fails the question asked.** Its noise estimate is 3.4 times higher (2.9 to 4.8) on canopy photos than
  on emptied-tray photos at the same gain, so k = 3 is a floor of 2.7 levels in one and 8 to 12 in the
  other; at k = 3 the reference cells' IoU is 0.66.
- **Method (c), a floor of 3 or 4 code levels on the greenness margin, removes the false plant but at a
  cost on real leaves.** It removes 99.3% to 99.7% of the false-plant pixels and takes the empty cells and the
  dark pots to 45 mm² or less. The cost is on dark leaves and seedlings: 0.038 of IoU on the 60 cells (0.066
  on production's 30), 11% to 47% of one dark-leaved plant, 0.18% to 6.63% of tray 7's mask (0.07% to 0.5% for trays 4 to 6; the 6.63% is a black pot, and without that photo 0.18% to 2.6%), 6.5% to 8.3% of a
  tray of small seedlings, and 0.4% to 0.7% of the green target's area.
- **Recommendation and decision (Aaron, 2026-11-24): no pixel rule.** Empty pots and empty cells are of no
  interest to researchers, who follow plants by tray and cell, and a floor would shrink real dark-leaved
  plants and seedlings with nothing on the page saying so. Instead a **cell is flagged** when its grown area
  is much larger than its fixed-cutoff area ("grown area includes background, cell probably empty"), and a
  tray keeps its total and adds "N cells flagged, together X mm²". The flag uses only the two areas
  already stored per cell, so a change of light moves both together. #484 is changed to that flag.
  Section 46.8 gives the cell-level ratios and records the factor Aaron chose (R = 5, A = 100 mm²).
- **Not covered:** gain other than 1.0 on counted photos (stated limit; development's gain 1.5 photo shows the
  same noise as gain 1.0, nothing beyond); another pot or tray plastic, another light program or camera; a
  development rig measured with tray outlines; the bound on shaded leaf is not a measurement of shaded leaf,
  because no outline of late canopy exists; JPEG settings are two (75 4:2:0 and 85 4:4:4), on different
  scenes. The reference cells are young plants (production 22 October to 9 November, development 3 to 9 November).

### 46.8 The cell-level grown over fixed area, for the flag's factor (a development check, written after 46.7)

**What is read.** The two areas the app already stores for each cell: the fixed green cutoff's `area_mm2`
and grow from leaf cores' `grown_area_mm2` (a missing area counts as 0). Production's 183 hourly readings of
16 to 23 November, counted photos only (`~/temp.nobackup/rig-copies/ac-testing/review-434/readings/`), and the
4 counted photos of experiment 20 (`data/api/`; its 08:09 and 08:34 photos are marked "light changing" and are not counted, so the 40 readings are 4 photos of 10 cells); tag cells and cells whose status is "leaves over other cells" (the
green target's cells) are left out. Development has no stored cell readings in what was copied, so
development's seedlings are read from the 60 reference crops (section 33), whose two areas were recomputed
with the app's green threshold and grow from leaf cores (the draft's lower cutoff); a crop holds the cell with a 40
px margin, so a neighbour's leaf can count. `code/cell_ratio.py`, `code/cell_ratio_tables.py`,
`data/cell_ratio.csv`, `data/cell_ratio_ref.csv`.

**Groups, and how a cell is put in one.**

- *(a1) Plant cells:* cells of trays with plants (production, 16 to 23 November) whose fixed area is at
  least 20 mm². This is a size rule chosen here, not a look at each cell; it leaves out cells whose plant the
  fixed cutoff barely sees. 7,989 cell readings. Cells with 1 to 20 mm² (489) and under 1 mm² (973) are
  listed apart.
- *(a2) Production plants in the reference set:* the 26 cells with plants (sizes 1 to 5 of 5, blue mats, green soil;
  22 October to 9 November, young plants).
- *(c) Seedlings:* development's 27 reference cells with plants (sizes 1 to 5 of 5, green soil), JPEG 85, the smallest
  at 71 to 332 mm² fixed. Production's smallest plants are in (a2).
- *(b) Empty cells:* the 133 cell readings of production's trays 4 to 6 once emptied on 23 November (the harvest
  was recorded: tray 4 at 11:00 UTC, tray 5 at 13:00, tray 6 at 14:00), 33 of which hold false plant (grown 20
  mm² or more; 23 to 1,661 mm², median 836 mm²). Also experiment 20's cells without the target (40 cell readings,
  no pots) and the 6 empty reference cells.

**Ratio of grown to fixed area, per group** (percentiles of the cell readings):

| Group | Cells | Fixed area (mm², median) | Grown over fixed |
|---|---|---|---|
| (a1) plant cells, fixed at least 20 mm² | 7,989 | 426 | 1st 0.50, 5th 0.94, median 1.11, 95th 1.9, 99th 2.9, 99.9th 6.3, largest 17.1 |
| Plant-tray cells, fixed 1 to 20 mm² | 489 | 2.9 | median 0.27, 95th 5.0, 99th 26, largest 117 |
| Plant-tray cells, fixed under 1 mm² | 973 | 0.12 | grown above 0 in 285; ratio 22 at the 95th, 156 largest |
| (a2) production reference plants | 26 | 18 | smallest 1.3, median 5.7, 90th 74, largest 677 (fixed 0 to 171 mm², grown 26 to 274 mm²) |
| (c) development reference seedlings | 27 | 360 | smallest 1.11, median 1.42, 90th 2.0, largest 3.0 |
| (b) emptied-tray cells holding false plant | 33 | 2.6 (largest 16) | smallest 9.2, then 29, 43, 54; the rest higher |
| (b) experiment 20 cells without the target | 40 | 1.2 | 23 with grown above 0, grown largest 8.0 mm²; ratio 95th 2.9, largest 12.5 |

**Does one ratio separate the plants from the empty cells?** Not by itself. (a1) and (c) mostly sit below 2
(95th percentile 1.9 and 2.0), and (b)'s false-plant cells sit above 9. But production's young plants (a2) have
ratios of 1.3 to 677, because the fixed cutoff reads a young dark leaf as 0 to 30 mm² while grow from leaf
cores reads 26 to 274: a cell of a few mm² fixed and 26 to 50 mm² grown is a seedling there, and looks like an
empty cell with a little false plant. The groups differ more in the size of the excess: the false-plant cells
have an excess of 22 to 1,660 mm² (median 831; 28 of 33 above 200), while production's young plants (a2) have 26 to
274 mm² grown and development's seedlings (c) 133 to 460 mm² grown for sizes 1 and 2 with a ratio of at most 2.3.
Two false-plant cells (23 and 24 mm²) are as small as a production seedling.

**Cells flagged by a candidate** (grown above R times fixed *and* grown minus fixed at least A mm²; with fixed
0 any grown area above 0 is above R times it; counts of cell readings):

| A (mm²) | R | (a1) plant, of 7,989 | (a2) production reference plants, of 26 | (c) development seedlings, of 27 | (b) emptied-tray cells flagged, of 33 holding false plant | Share of the emptied trays' false grown area (27,190 mm²) flagged | Experiment 20 empty cells flagged, of 40 |
|---|---|---|---|---|---|---|---|
| 0 | 2 | 341 | 22 | 3 | 33 | 100% | 4 |
| 0 | 3 | 74 | 19 | 1 | 33 | 100% | 2 |
| 0 | 5 | 15 | 14 | 0 | 33 | 100% | 1 |
| 20 | 2 | 341 | 22 | 3 | 33 | 98% | 0 |
| 20 | 3 | 74 | 19 | 1 | 33 | 98% | 0 |
| 50 | 2 | 339 | 9 | 3 | 31 | 98% | 0 |
| 50 | 2.5 | 146 | 9 | 1 | 31 | 98% | 0 |
| 50 | 3 | 74 | 7 | 1 | 31 | 98% | 0 |
| 50 | 5 | 15 | 4 | 0 | 31 | 98% | 0 |
| 100 | 3 | 61 | 1 | 1 | 30 | 98% | 0 |
| 100 | 5 | 15 | 0 | 0 | 30 | 98% | 0 |

(All candidates of R = 2, 2.5, 3, 5 and A = 0, 20, 50, 100, for every group including experiment 20, are in `code/cell_ratio_tables.py`'s output.)

- **A minimum on the fixed area would exclude the cells to flag:** the false-plant cells' fixed area is
  at most 16 mm² (median 2.6; 7 of 33 have 5 mm² or more, 2 have 10 mm² or more), so a minimum of 5 mm² would
  drop 26 of the 33 and a division by a fixed area of 0 is avoided by writing the test as grown above R times
  fixed. A minimum on the *excess* (grown minus fixed) is what keeps small seedlings and noise out: without it (A = 0) 19 to 22 of the 26
  production reference plants and 3 of 27 seedlings are flagged at R = 2 to 3; with A = 50 mm², 7 and 1 at R = 3, and with
  A = 100 mm², 1 and 1.
- **Plant cells flagged are few cells read many times:** at R = 3 and A = 50 mm², 74 of 7,989 readings (0.9%), in
  20 cells, 18 of them in tray 7 cell C1 (a dark-leaved plant, fixed 30 to 93 mm² against 208 to 354 mm² grown)
  and 9 in tray 6 cell D2; they are real plants whose leaves the fixed cutoff mostly misses. The flag marks
  them although they are not empty.
- **Cells flagged correctly:** at A = 50 mm² 31 of the 33 false-plant cells and 98% of the false grown area,
  for every R from 2 to 5; the two missed hold 23 and 24 mm².
- **Not covered:** one harvest on one rig (trays 4 to 6, 23 November); dark pots of another colour or a dark
  soil; development's seedlings only as crops with neighbours' leaves; production's plants after 23 November
  and any plant with leaves the fixed cutoff reads well from the start.

**Decision (Aaron, 2026-11-24): R = 5 and A = 100 mm².** A cell is flagged when its grown area is more than 5
times its fixed-cutoff area *and* the grown area exceeds the fixed area by at least 100 mm². This is a decision
made on the numbers above, not a measurement. On the data it flags 30 of the 33 false-plant cells (98% of the
emptied trays' false grown area), 15 of the 7,989 plant-cell readings (0.2%), 0 of the 26 young production
reference plants, 0 of the 27 development seedlings and 0 of experiment 20's 40 empty-cell readings (4 counted photos). Among the plant-tray cells with a fixed area under 20 mm² (1,462 readings, not in the 7,989) it flags 5, all with a fixed area of 1 to 20 mm²; they were not looked at one by one (a black pot such as tray 7 cell D5 is one possible kind). It rests on
one harvest on one rig (production's trays 4 to 6, 23 November) and on the reference crops for young plants and
seedlings; it is not shown for other pots, soils, plant types or rigs.

*Figures.*

- [`46/margin-cdf.png`](figures/46/margin-cdf.png): share of pixels with a margin at or below N levels, for the
  false plant of the emptied trays, the reference leaf pixels and the app's mask in canopy trays 4 to 7.
  `code/margins_and_pictures.py`, `data/margin_hist.csv`.
- [`46/sweep-rule-b.png`](figures/46/sweep-rule-b.png): the sweep of N and k against the four measures.
  `code/plots.py` from `data/summary_levels.csv` and `data/target_zone_B.csv`.
- [`46/noise-estimate-by-condition.png`](figures/46/noise-estimate-by-condition.png): method (b)'s noise by
  condition. `code/plots.py`.
- [`46/tray4-emptied-2026-11-23T1300.jpg`](figures/46/tray4-emptied-2026-11-23T1300.jpg),
  [`46/tray7-canopy-2026-11-22T0900.jpg`](figures/46/tray7-canopy-2026-11-22T0900.jpg),
  [`46/tray10-target-2026-11-22T2000.jpg`](figures/46/tray10-target-2026-11-22T2000.jpg): each tray as the
  photo, the app's mask (green), and after a floor of 3 (green kept, red removed), at a quarter of the
  size. `code/margins_and_pictures.py`.

*Raw data and code.* `experiments/497-dark-pots/data/` (sweeps `sweep_e18_{A,B}.csv`, `sweep_e20_{A,B}.csv`,
`sweep_ref_{A,B}.csv`, the API readings in `api/`, `target_zone_*.csv`, `tray7_cells.csv`, `dev_rect.csv`,
`noise_vs_gain.csv`, `margin_hist.csv`, `summary_levels.csv`), run by `code/run_all.sh A|B`, `code/ref_cells.py`,
`code/analyze.py`, `data/cell_ratio*.csv`.

**Raw data.** Photos stay in `~/temp.nobackup/rig-copies/ac-testing/497-dark-pots/` (production's copy is
unchanged); the statistics, the cell list and the scripts go under `experiments/497-dark-pots/`.

**Limits, known before the run.** One rig, one pot and tray plastic, one lighting program, one gain on
every counted photo, one camera. Two experiments, a few days. A noise-aware rule is not shown to hold
at a gain other than 1.0 on counted photos, for another JPEG setting not in the data, or on the
development rig. The 60 reference cells hold young plants (production 22 October to 9 November,
development 3 to 9 November); late canopy shade is bounded, not outlined.

## 47. How far apart are two outlines of one tray, and what does a shift of the outline cost? (issue #483, method written 2026-11-24, before the script was run)

**Label: development check.** Reprocess reads a photo's trays again. A saved grown mask holds plant
only inside the outlines found when it was made (section 41, finding 7 of the #480 review), so
Reprocess must grow the photo again when a tray's outline now differs from the saved one, and may
reuse the mask when it does not. The program decides this with one number, `OUTLINE_SAME_PX` in
`src/npec_rig/tray_readings.py`: two outlines are the same when no corner of one lies farther than
that from a corner of the other. The number is a **decision, not a measurement**; this section
records the numbers behind it.

**Decision (Aaron, 2026-11-24).** A false "changed" costs only a regrow (time). A missed change gives
a wrong number with no warning. So the tolerance is as small as the storage allows. The outlines
are saved in rig.db as JSON of floats (`tray_reading.outline`, `docs/database.md`), which Python
reads back exactly, so an unchanged outline comes back identical and float noise is below 1e-9 px.
`OUTLINE_SAME_PX` is 0.01 px: far above float noise, far below a shift that matters.

**Method.** Script `experiments/483-outline-tolerance/run.py`, run with `PYTHONPATH=src` on the six
quarter-size stills of `tests/fixtures/trays/blue-finder/` (production and development photos of
October 2026; `README.md` there). No rig was contacted.
- (a) `find_outlines` is run twice on each still. The largest distance from a corner of one run to
  the nearest corner of the other is reported. Expected: 0 px.
- (b) Each outline of each still is moved by 1, 2 and 5 px (full-size photo pixels), once in x and
  once in y. The tray's plant area by the fixed green cutoff (`ExGSegmenter`, enlarged 4 times to
  full size, `measure_trays`) is worked out for the moved outline and compared with the unmoved
  one, in mm2 and in per cent of the unmoved area.

**Result (a), run 2026-11-24.** Largest corner gap between two runs: 0 px on every still (a1-tags-sheet-on-tray 12 trays,
dev-2x2-untagged 9, edge-tags 12, pots-touching 12, sheets-every-tray 12; dark has no tray).

**Result (b), run 2026-11-24.**

| still | shift (px) | mean change (mm2) | largest change (mm2) | largest change (% of unshifted area) |
|---|---|---|---|---|
| a1-tags-sheet-on-tray | 1 / 2 / 5 | 0.0 / 0.0 / 0.0 | 0.2 / 0.2 / 0.2 | 1.45 / 1.45 / 1.45 |
| dev-2x2-untagged | 1 | 3.9 | 35.3 | 0.23 |
| dev-2x2-untagged | 2 | 7.6 | 68.9 | 0.46 |
| dev-2x2-untagged | 5 | 18.5 | 165.0 | 1.09 |
| edge-tags | 1 / 2 / 5 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.5 | 0.00 / 0.00 / 2.15 |
| pots-touching | 1 / 2 / 5 | 0.0 / 0.0 / 0.1 | 0.3 / 0.5 / 1.0 | 0.07 / 0.11 / 0.22 |
| sheets-every-tray | 1 / 2 / 5 | 0.1 / 0.1 / 0.2 | 0.7 / 1.1 / 1.9 | 0.92 / 1.15 / 2.77 |

**What this shows.** Two runs on one photo give identical outlines, so a tolerance of 0.01 px never
reports a change for an unchanged photo. At 1 px the largest change in a tray's area is 35.3 mm2 (development stills, 0.23%, the largest in mm2) and
1.45% of the tray's area (a1-tags-sheet-on-tray, where that is 0.2 mm2 of a very small plant area; the
largest percentage at 1 px, followed by 0.92% on sheets-every-tray, 0.7 mm2). On the development stills the change
grows with the shift (165 mm2 and 1.09% at 5 px); the largest percentage at 5 px is 2.77%
(sheets-every-tray, 1.9 mm2).

**What it does not cover.** The stills are quarter-size copies of photos taken for the tray finder
(little plant at the tray edge, pale sheets and cards on some trays), so the percentages are for the
fixed cutoff on those pictures only, not for grown plants at the rim of a full tray. It says nothing about outlines found by a changed
`find_outlines` on a different photo; that is the case the tolerance is there to catch. The
tolerance of 0.01 px is chosen from the storage format, not from the area changes.

## 48. The grown/fixed flag in the app, and its effect on the data already measured (issue #484, written 2026-11-24, after the flag was coded)

**Label: development check.** #497 (metrology log 46) found that no pixel rule removes the false
plant grow from leaf cores reads into empty dark pots without also shrinking real dark-leaved
plants and seedlings (46.7). Aaron's decision was to flag the disagreement instead of correcting
it (46.8). #484 adds that flag. It uses only the two areas every cell reading already stores, worked
out when a reading is read back (`tray_readings.capture_readings`), so no past reading needs
Reprocess and no new pixel is touched.

### 48.1 The rule, and whose decision sets it

A cell is flagged "grown and fixed areas disagree, check the cell" when

```
grown_area_mm2 > 5 x area_mm2   and   grown_area_mm2 - area_mm2 >= 100 mm2
```

(`grown_area_mm2` from grow from leaf cores, `area_mm2` from the fixed green cutoff;
`_grown_far_above_fixed` in `src/npec_rig/tray_readings.py`). Written as "grown more than 5 times
fixed", a fixed area of 0 still flags. **The factor 5 and the margin 100 mm² are Aaron's decision
(2026-11-24), not a measurement.** They are informed by, not computed from, the cell-level ratios
metrology log 46.8 measured, and 46.8's own final paragraph already records the counts this entry
confirms below. A tray with no cells (a 1 x 1 tray) is tested the same way on its one, whole-tray
area.

### 48.2 The effect on the data metrology log 46.8 measured

Applying the rule to the cell readings 46.8 used, from production (`ac-testing`): the plant-cell
readings are its hourly readings of 16 to 23 November 2026, and the false-plant readings are from
the one harvest on 23 November 2026 (trays 4 to 6):

- Of the 7,989 ordinary plant-cell readings (cells of trays carrying plants, fixed area at least
  20 mm²), 15 are flagged (0.2%), mostly one dark-leaved plant, tray 7 cell C1.
- Of the 26 cells of young production reference plants (section 33) and the 27 cells of
  development's reference seedlings, none is flagged.
- Of the 33 cells known to hold false plant (the emptied trays of the 23 November harvest), 30 are
  flagged: 98% of the false grown area in that set. The two misses hold 23 and 24 mm² of false
  plant, under the 100 mm² margin.

These are the same counts 46.8 reports for R = 5, A = 100 mm²; nothing here is a new measurement.
It restates them against the rule as coded, run over the stored values, in place of a candidate read
off a table. `tests/test_tray_readings.py` and `tests/test_exports.py` check the same arithmetic
against made-up readings, not against production data.

### 48.3 What this does not cover

One harvest (23 November 2026) on one rig, production (`ac-testing`): that chamber's dark pots and
soil only. Not shown: another pot colour, tray plastic or soil; another crop; another lighting
program; whether the two areas' ratio drifts over a longer run; cells near the 5x/100 mm² boundary
outside this sample. Development enters only through the 27 reference crops of section 33 (section
46.8, "Data used"), not through its own stored hourly readings.

### Wording and where the flag appears

The tray warning line Aaron approved: "N cells where grown and fixed areas disagree (X mm² in
total). Usually an empty pot. Check the cells." (singular wording, no "in total", for one cell).
Nothing is removed or corrected; the stored areas are unchanged, and a tray keeps its total area
with the flagged cells and their summed grown area shown alongside it.

**Source.** Issue #484; the data and its method are metrology log 46 and 46.8 (issue #497, PR
#500); the flag's code and tests are `src/npec_rig/tray_readings.py`, `src/npec_rig/exports.py`,
`src/npec_rig/export_fields.yaml`, `tests/test_tray_readings.py`, `tests/test_exports.py`,
`tests/web/test_gallery_routes.py`, on branch `484-flag-cells`.

## 49. The production device is replaced: `d6-daylight` for `ac-testing` (issue #513, written 2026-11-25, after the device was read)

**Label: development check.** This records a change of hardware. It is not a measurement of area, and
no area was measured on the new device. It is here so that a reader of sections 1 to 48 knows which
device "production" and `ac-testing` mean, and what the new one lacks.

### 49.1 What changed

On 2026-11-25 Aaron told the session that the old production Pi, `ac-testing`, had issues and was
taken out of service, and that `d6-daylight` replaces it. It is a different Pi, not a rename and not a
reimage. The camera is the same Arducam 64MP; everything else is new; it has no Hailo and less
memory (Aaron). Every section above that says production or `ac-testing` is about the old device,
and stays worded that way on purpose: it is the device the measurement was taken on. Section 33's
production reference plants, experiment 18, the production calibration and validation, and the
Hailo-8 build in section 44 all belong to it.

### 49.2 How it was read, and what it showed

**Method.** From the controller (`testpi-02`), on 2026-11-25 between about 11:15 and 12:00 UTC
(12:15 to 13:00 Dutch time): `ssh pi@d6-daylight` and `ssh pi@10.248.49.137` (read only: `uname`,
`/etc/os-release`, `free -m`, `df`, `lspci`, `lsmod`, `ls /dev/hailo*`, `rpicam-hello
--list-cameras`, `ps`, `git describe`); the port 8000 API (`/api/about`, `/camera/health`,
`/api/experiments`, `/focus/status`, `/snapshot.jpg`). One read of each, no repeats. Nothing on the
device was changed. Its SSH host key (ed25519, `SHA256:4vCV5x+S2heIIrrzTs4OFquLeS9+OiG9i4LlBwOaZ/s`) was the
same by name and by address, so both reach one device; the controller's stale `known_hosts` line for
that address (left from an earlier device) was replaced with Aaron's approval.

| | `ac-testing` (retired) | `d6-daylight` (production from 2026-11-25) |
|---|---|---|
| Address | LAN `10.248.49.131`, Tailscale `100.99.221.85` | LAN `10.248.49.137`, Tailscale `100.87.234.36` |
| Board | Raspberry Pi 5 | Raspberry Pi 5 Model B Rev 1.1, 4 cores |
| Memory | not recorded here; more than the new one (Aaron) | 4049 MB total (3104 MB free at the read); development `npec-rig-01` has 8062 MB |
| AI accelerator | Hailo-8, HailoRT 4.23.0 (section 44) | none: no `/dev/hailo*`, nothing in `lspci` or `lsmod`, `/api/about` `ai_accelerator: false` |
| System | not recorded in this log | Debian 13 (trixie), kernel 6.18.50+rpt-rpi-2712, Python 3.13.5, Europe/Amsterdam |
| Disk | not recorded here | 235 GB SD card, 6.3 GB used (`/api/about`: 234.4 GB free of 251.4 GB) |
| App | main, last recorded a6632d6 (2026-11-17) | release v0.5.0, commit `9498c0f` (2026-11-24T14:08:45+01:00), schema version 26, plain uvicorn on port 8000 |
| Camera | Arducam 64MP | Arducam 64MP, `arducam_64mp` on `rp1/i2c@88000`, 9248x6944 10-bit RGGB, state ok; serial not read |
| Data | experiment 18 and the calibration of sections 15 to 48 | none: `/api/experiments` is `[]`, calibration null, validation "No calibration yet", focus locked at lens position 6.0 |

The app started at 09:48:26 UTC on 2026-11-25. One camera fault is logged at 09:48:05 UTC ("the
camera program ended during capture_array", 1228 s after boot, so the Pi booted about 09:27 UTC); the
camera program restarted and `/camera/health` reports ok, `restarts_24h: 1`. `/snapshot.jpg` returned a
valid JPEG of the table with the four corner tags visible (HTTP 200, 173 KB).

### 49.3 What this does and does not cover

It covers the state of one device at one time, read once. It does not show:

- that the table, tags, camera mounting or lens position match the old setup. The calibration and
  validation of sections 15 to 48 were made on `ac-testing` and do not carry over; no area from
  `d6-daylight` has a band until it is calibrated and validated there;
- that the camera is the same physical unit (Aaron says it is; the serial was not read);
- the old Pi's memory, disk and system, which this log never recorded;
- how the app behaves on 4 GB. Section 25 measured the app's memory on the 8 GB
  development Pi, and said that this does not show a 4 GB Pi 5. `d6-daylight` is the first rig that can
  show it; nothing has been run on it yet.

**What it changes in earlier results.** Section 44 compiled the plant network for the Hailo-8 and the
Hailo-10H and timed the Hailo-10H on the development Pi (the Hailo-8 was not timed, because production
was read only). Production now has no accelerator, so the Hailo-8 build has nowhere to run there. The
fixed green cutoff and grow from leaf cores (`segmentation.py`) are the only readings that can run on
production unless Aaron decides otherwise (issue #513 lists this as a decision, not a change made).

**Source.** Issue #513; Aaron's messages of 2026-11-25; the reads above, run from the controller on
the same day. Project text that names the device was changed in the same change: `CLAUDE.md`,
`CONTRIBUTING.md`, `hardware/Installation.md`.

## 50. Soil counts as hidden only when blue covers most of the tray: a placeholder threshold, not yet measured (issue #486, written 2026-11-25, before any photo is measured)

**Not yet a result: the threshold below is a decision, not a measurement.** #434 (metrology log 39)
made a tray's soil level fall back to a fixed floor cutoff whenever it landed in the greenness
histogram's top bin, on the assumption that only blue mats covering most of the soil could put it
there. #480's review (finding 3) showed ordinary soil a little greener than usual lands in the same
bin, with no mats anywhere, and was wrongly given the same fallback: a 200 x 200 px tray box with a
1,600 px leaf read as 40,000 px of plant once its soil greenness crossed 0.0435 (issue #486).

**Decided (Aaron, 2026-11-23, decision 3).** Soil counts as hidden only when blue covers most of
the tray. Otherwise the soil-based cutoff is kept and a "soil looks green" warning is added instead.

**The fix (#486).** `grow_from_cores` (`src/npec_rig/segmentation.py`) now measures `blue_coverage`:
the fraction of the tray's countable area, a leaf core left out so its own growth over an
experiment never changes the reading, that is blue. "Hidden" (`segmentation.soil_hidden`) requires
both a soil level in the top bin and `blue_coverage >= GROWN_BLUE_COVERAGE_MIN`; a top-bin level
found without that keeps the soil-based cutoff and is marked `SOIL_GREEN` instead
(`segmentation.soil_green`). Every tray's `blue_coverage` is saved with its reading (`rig.db`
`tray_reading.grown_blue_coverage`, migration 28 — renumbered from 27 after #518 merged its own
migration 27 first) so a reading made under the old, soil-level-only rule is never silently
reclassified: `blue_coverage` is `NULL` for every reading saved before this change, and only such a
reading falls back to the old rule.

**Amendment (code review of #486, 2026-11-26): an empty cell, or the tray itself, is not a mat.**
Checked against real photos (a development 2 x 2 tray, no mats anywhere): blue coverage over the
whole tray read 0.52 to 0.56, above the threshold, purely from the tray's own blue plastic — a 2 x 2
tray's walls and rim are about 57% of it, a 4 x 5's about 37%, and an empty cell (no pot placed)
shows its own blue bottom the same way a mat would. Neither can be told apart from a mat by colour
alone (open since #424). Since a cell with no leaf core cannot grow any plant mask regardless of the
cutoff chosen, excluding it from the measurement costs no plant-area accuracy: `blue_coverage` is
now counted only inside cells that hold a core (`tray_placement.place_cells`'s geometry, the tag's
own cell left out), falling back to the whole tray when none does (a tray whose cells are not known,
or none of them seeded yet). Known, accepted gaps, not fixed here: a neighbouring leaf overhanging
into an empty cell still marks it as cored; a round pot's corners inside a square cell can still
show the tray's blue even when planted.

**What is still open.** `GROWN_BLUE_COVERAGE_MIN = 0.5` ("most of the tray") is a placeholder,
chosen to make the fix testable, not measured. "Most of the tray" is to be set from stored photos
with mats (logs 39 and 42) and without them; the method for that measurement is written up in this
log, as its own numbered entry, before any photo is measured, per the usual rule. The cell-only
restriction above changes what fraction 0.5 is measured against (walls and rim no longer count), so
that measurement must use the same restriction, not the whole-tray fraction logs 39 and 42
describe. Until then, 0.5 is a guess, not a result, and should not be cited as one.

**Source.** Issue #486; the decision is Aaron, 2026-11-23 (issue #486, decision 3), 2026-11-25
(session following #480's review) and 2026-11-26 (the cell amendment, found checking real
development photos and reviewed by an Opus agent before and after coding); the code is
`src/npec_rig/segmentation.py`, `src/npec_rig/tray_readings.py`, `src/npec_rig/database.py`, tested
in `tests/test_segmentation.py`, `tests/test_tray_readings.py`, `tests/test_database.py`,
`tests/test_timelapse.py` (confirming `SOIL_GREEN` stays off video frames, no source change
needed), on branch `486-soil-looks-green`.

## 51. M5 acceptance: green squares of known area in all 12 slots (issue #78, method written 2026-11-26, before the photos)

**Label: validation.** Purpose: the M5 acceptance test of `PLAN.md`. A flat object of known area
lies in each of the 12 slots, and for each one we check whether the area the rig reads, with the
band the rig gives beside it, contains the calliper area. Run on the production rig `d6-daylight`
(section 49), with the app at 3136f5e, the calibration of 2026-11-25 13:29 UTC (lens position 6.0)
and the validation of 2026-11-25. The plant pixels come from the current green threshold, as
decided on 2026-10-27: the result is recorded as measured, and a fail is the evidence for choosing
an edge method (section 18.9 read 55 mm squares about +6.5% and 10 mm squares about +28%).

**Objects.** The twelve green test squares A to L of section 18.5, with their calliper areas
there (98.60 to 3,023.17 mm²). They are not measured again.

**Placement as planned.** Twelve tagged trays, portrait, in slots North 1 to 6 and South 1 to 6,
off the corner tags. One square per tray, flat on the pot top of cell C3, taped underneath only.
This is the plan as written before the run; what was placed is under *Placement as placed* below.

| Slot | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| North | I (55 mm) | A (10 mm) | E (20 mm) | K (40 mm) | B (10 mm) | F (20 mm) |
| South | G (20 mm) | L (40 mm) | C (10 mm) | H (20 mm) | J (55 mm) | D (10 mm) |

Each size is in both rows; the centre slots 3 and 4 (the central low reading,
`reference/arducam-central-error-2026-10.md`) hold three sizes. Aaron records each tray's tag ID,
and any cell other than C3 used where a square does not fit. Cell C3 holds nothing else green: any
plant or green soil in it would be added to the square.

**Placement as placed (read from the stills and confirmed by Aaron on 2026-11-26, after the
runs).** Aaron placed the squares by the planned table counting the South row from the other end
than the app does, so the South row is in reverse order. Slots are the app's names, and each square
is in cell C3. Aaron gave the size class of each slot (1 = 10 mm, 2 = 20 mm, 3 = 40 mm, 4 = 55 mm);
the letters were read from the tags beside the squares in the stills.

| Slot | North 1 | North 2 | North 3 | North 4 | North 5 | North 6 |
|---|---|---|---|---|---|---|
| Tray tag | 56 | 52 | 55 | 50 | 60 | 29 |
| Square | I (55 mm) | A (10 mm) | E (20 mm) | K (40 mm) | B (10 mm) | F (10 mm) |

| Slot | South 1 | South 2 | South 3 | South 4 | South 5 | South 6 |
|---|---|---|---|---|---|---|
| Tray tag | 35 | 53 | 36 | 26 | 34 | 59 |
| Square | D (20 mm) | J (55 mm) | H (20 mm) | C (10 mm) | L (40 mm) | G (20 mm) |

**A labelling error in section 18.5.** Aaron's sizes make D 20 mm and F 10 mm. Section 18.5 lists D
as 10 mm (9.910 x 9.983 mm) and F as 20 mm (20.007 x 19.957 mm). The 10 mm squares placed here are
A, B, C and F, and the 20 mm squares D, E, G and H, so the two rows of 18.5 have the letters D and F
swapped. Aaron's callipers of F on 2026-11-26 (3 readings per side, 9.96 / 9.96 / 9.96 and
9.92 / 9.91 / 9.90 mm, mean 9.960 x 9.910 mm, 98.7 mm²) agree with the 18.5 row labelled D (98.93 mm²)
to 0.2%. This section therefore scores D against the 18.5 row labelled F (399.27 mm²) and F against the
row labelled D (98.93 mm²). No calliper reading of D was taken; using the mean of its size class
instead (398.3 mm² for 20 mm, 98.8 mm² for 10 mm) moves the errors by 0.3% or less. No reading of
section 18.5 changes; it carries a note of the swap since 2026-11-27 (issue #573).

**Runs.** A test experiment on the Experiments page, stills taken by Aaron, at least 5 per run,
under the steady chamber lights, no camera setting changed. Aaron notes the start and end of each
run (Dutch local time, UTC+1; converted to UTC here).

1. Run 1: edges parallel to the tray edges.
2. Run 2: each square lifted and taped back on the same pot top, turned about 45 degrees.
3. Run 3, if time allows: lifted and taped back, edges parallel again.

Lifting the squares makes the runs differ: without it, runs 2 and 3 would repeat run 1's scene and
show only the photo-to-photo change. Section 18.5 found the background under a square changes its
reading; the 45 degree turn changes how the edges meet the pixel grid, as leaves lie at any angle.

**Analysis** (read-only, on copies of the photos and of `rig.db`):

1. For each still, the area the rig reads for the cell holding each square, and the band shown
   beside it.
2. Per square and run: the median area over the run's stills; error = median / calliper area - 1;
   inside = the calliper area lies within the band around the median.
3. Pass rule (issue #78, 2026-10-09): at least 11 of 12 inside in every run, and no slot outside
   in 2 runs.

**What it covers and does not.** Flat green squares at pot-top height, with the current green
threshold, on one rig, one calibration and one lens position. Not plant height, soil, blue mats or
leaf shapes. The second acceptance step of `PLAN.md` (change the calibration, Reprocess, the areas
update) was dropped from the acceptance test: Reprocess is a development-only tool for testing
new area methods, not part of the system researchers use (Aaron, 2026-11-26).

**Results (2026-11-26).** Production `d6-daylight`, app 3136f5e, calibration 20261125T132847632943,
validation 20261125T133149250777. Experiment 1 "I78 Milestone" (folder `2026-11-26_a6eb8878`),
stills one per minute, taken by the scheduler. The squares were in place from the first still.
Aaron stopped the experiment after the last run; its photos stay on production and were not copied.

| Run | Squares | Stills | UTC (Dutch time is one hour later) |
|---|---|---|---|
| 1 | parallel to the tray edges | 7 | 12:38:08 to 12:44:08 |
| 2 | each lifted, put back turned about 45 degrees | 13 | 12:47:08 to 12:59:08 |
| 3 | each lifted, put back parallel again | 6 | 13:02:08 to 13:07:08 |

Four stills fall while Aaron was handling the squares (12:45:08, 12:46:08, 13:00:08 and 13:01:08) and
are in no run. A tray of loose tags in the lower left of the frame, outside the table, made the
gallery warn that it saw extra tags; it is outside the 12 slots and is not used here.

**Two changes from the method above.** The squares lay on blue mats (the method's list of what the
test does not cover names blue mats, and the results therefore cover them), and the readings were
taken through the rig's API and not from copies of the photos and of `rig.db`; the photos stay on
production.

**Two methods, both reported.** The method above named the green threshold (decision of 2026-10-27).
Aaron decided on 2026-11-26, after seeing its result, to score the same stills with Grow from leaf
cores as well, which researchers now see, and to report both. Both values come from the rig's own
per-cell readings of each still (`green threshold, 0.1`: `area_mm2`; Grow from leaf cores, core
0.07: `grown_area_mm2`), made by app 3136f5e. For each square and run, the reading is the median
over the run's stills of the area of cell C3. Error = reading / calliper area - 1. A square is
inside when the calliper area lies within the slot's band, taken as the reading times the slot's
`band_pct`. The band is the validation band of the slot (flat targets at tray-top height); it does
not include segmentation error (`CLAUDE.md`, *Facts not to rediscover*).

Error by square and run (%), the band, and whether the square is inside (Y) or outside (n) in
runs 1, 2 and 3:

| Slot | Square | Calliper (mm²) | Green threshold, runs 1 / 2 / 3 | Grow from leaf cores, runs 1 / 2 / 3 | Band (±%) | Inside, grown |
|---|---|---|---|---|---|---|
| North 1 | I | 3,018.77 | +6.4 / +7.6 / +4.0 | +5.9 / +2.9 / +5.2 | 1.6 | n n n |
| North 2 | A | 98.60 | +6.5 / +6.4 / +10.9 | +6.8 / +8.6 / +10.5 | 1.4 | n n n |
| North 3 | E | 397.74 | -11.2 / -10.6 / -5.5 | +0.4 / +0.7 / +0.5 | 3.0 | Y Y Y |
| North 4 | K | 1,599.87 | -33.6 / -35.9 / -24.2 | -0.7 / -0.1 / +0.1 | 3.1 | Y Y Y |
| North 5 | B | 98.97 | -4.0 / -16.0 / -6.0 | +2.8 / +6.8 / +4.6 | 1.8 | n n n |
| North 6 | F | 98.93 | +12.7 / +16.2 / +17.8 | +4.2 / +5.1 / +4.1 | 1.7 | n n n |
| South 1 | D | 399.27 | +9.1 / +10.2 / +9.2 | +7.5 / +7.4 / +4.8 | 1.8 | n n n |
| South 2 | J | 3,023.17 | +2.8 / +2.6 / +3.0 | +3.8 / +3.3 / +3.8 | 1.2 | n n n |
| South 3 | H | 397.40 | -29.0 / -34.3 / -63.7 | +0.3 / 0.0 / +0.8 | 2.9 | Y Y Y |
| South 4 | C | 98.87 | -93.4 / -83.8 / -79.5 | +3.2 / +2.5 / +3.1 | 2.9 | n Y n |
| South 5 | L | 1,596.00 | +4.0 / +5.1 / +4.9 | +2.5 / +3.3 / +3.3 | 1.5 | n n n |
| South 6 | G | 398.80 | +7.5 / +10.4 / +10.4 | +2.3 / +5.0 / +5.9 | 1.8 | n n n |

| | Green threshold | Grow from leaf cores |
|---|---|---|
| Squares inside the band, runs 1 / 2 / 3 | 0 / 0 / 0 of 12 | 3 / 4 / 3 of 12 |
| Mean size of the error, runs 1 / 2 / 3 | 18.4 / 19.9 / 19.9% | 3.4 / 3.8 / 3.9% |
| Range of the errors | -93.4% to +17.8% | -0.7% to +10.5% |
| Slots outside the band in 2 or more runs | 12 | 9 |
| Pass rule (11 of 12 inside in every run, no slot outside in 2 runs) | **fail** | **fail** |

![Error of each square by slot, both methods, with the band of each slot](figures/51/errors-by-slot-2026-11-26.png)

*Figure 51a. Error of each square, by slot and run, for the two methods. Top: all 12 slots, scale
-100% to +20%. Bottom: Grow from leaf cores only, scale -2% to +12%, where the grey band of each
slot can be read. Made 2026-11-26 by `experiments/78-acceptance/fig51.py` from
`experiments/78-acceptance/score78g.json`; the readings are in `rows78g.json` there.*

**The jump between the square and the blue.** For the green threshold, the mask's index is
(2G - R - B) / (R + G + B) with a cut at 0.1. In one still of run 1 (12:41:08) and one of run 3
(13:05:08), full size, the index was measured inside each square (the median over the square
shrunk by 4 px) and on the blue ring 20 to 30 px outside it (median). The jump is the first minus
the second. "Kept" is the share of the square's pixels, found by a looser test (green above red
and blue), that pass the 0.1 cut. Run 1 values; run 3 differs by 0.02 or less in every index, and
in "kept" by up to 41 points (South 3, 75% against 34%) and 11 points (South 4, 7% against 18%):

| Slot | Square | Index in the square | Index of the blue | Jump | Kept by the 0.1 cut |
|---|---|---|---|---|---|
| North 1 | I | 0.185 | -0.046 | 0.231 | 99% |
| North 2 | A | 0.147 | -0.075 | 0.222 | 97% |
| North 3 | E | 0.110 | -0.052 | 0.162 | 88% |
| North 4 | K | 0.105 | -0.045 | 0.149 | 68% |
| North 5 | B | 0.129 | -0.076 | 0.206 | 93% |
| North 6 | F | 0.181 | -0.023 | 0.204 | 100% |
| South 1 | D | 0.154 | -0.042 | 0.196 | 98% |
| South 2 | J | 0.147 | -0.075 | 0.222 | 99% |
| South 3 | H | 0.105 | -0.046 | 0.151 | 75% |
| South 4 | C | 0.088 | -0.049 | 0.137 | 7% |
| South 5 | L | 0.145 | -0.027 | 0.172 | 100% |
| South 6 | G | 0.183 | -0.040 | 0.223 | 100% |

**What the results show.**

1. **Both methods fail the acceptance rule.** No square was inside its band with the green threshold
   in any run. With Grow from leaf cores 3, 4 and 3 of 12 were, against the 11 needed.
2. **The green threshold is wrong by position.** The four centre slots (North 3, North 4, South 3,
   South 4) read 5% to 93% small, and the other slots 3% to 18% large, except North 5 (B), 4% to
   16% small. In the centre the index in the
   square falls to 0.09 to 0.11, at the cut of 0.1, and the cut keeps only 7% to 88% of the square
   in run 1 (18% to 93% in run 3).
   The squares are one material, printed together and kept together (Aaron, 2026-11-26), so the
   difference in how green they look is the light and the lens, not the squares.
3. **Grow from leaf cores removes the position dependence.** Its centre-slot squares are within
   +3.2% and -0.7%, because its core cutoff of 0.07 lies below the index of every square (0.088 to
   0.185). What is left is an over-read of +2% to +11% on 9 of the 12 squares (up to +10.5% on a
   10 mm square), larger than the bands of 1.2% to 3.1%.
4. **The over-read is beyond the calliper error.** Calliper error at 0.1 mm is about ±2% in area on a 10 mm
   square, ±1% on 20 mm, ±0.5% on 40 mm and ±0.4% on 55 mm (section 18.5). The 55 mm squares and the 40 mm
   square L read +2.5% to +5.9% large with Grow from leaf cores, beyond that error.
5. **Putting the squares back changes the reading.** With Grow from leaf cores the same square read
   up to 4 points differently from run to run (B +2.8 / +6.8 / +4.6, G +2.3 / +5.0 / +5.9), as the
   background under it and its angle changed (section 18.5).
6. **Blue is not the problem.** The blue is at -0.02 to -0.08 on the index in every slot and the
   jump is 0.14 to 0.24, so the edge is clear. The green threshold fails because one fixed cut sits
   at the level of the paler squares; the over-read on the others is the blurred edge (sections 18.2
   and 18.9).

**What it covers and does not.** A *validation* of flat green squares at pot-top height, on blue
mats, on one rig (`d6-daylight`), with one calibration and one lens position, 26 stills, both
methods as they stood on 2026-11-26. It does not cover plants, plant height, soil, overlapping
leaves or other backgrounds. Grow from leaf cores sets its levels from the tray's soil (sections 33 and
34.1) and its own warning says leaf edges on blue mats read a little small; a flat square has no soil, so
that this test reads the square's edge cleanly is not shown for leaves. The jump was measured in
two stills. The calliper areas of D and F come from the swapped rows of 18.5 (above); D was not
measured again. No Reprocess step was run (dropped from the acceptance test, Aaron, 2026-11-26).

**Source.** Photos and readings on the rig; the script, readings and scores in
`experiments/78-acceptance/`; Aaron's placement and size classes of 2026-11-26.

### 51.1 Conclusions of the M5 acceptance test (written 2026-11-26, after the results of section 51)

**Label: validation.** Written by the agent for Aaron from section 51 and his statements of
2026-11-26, to be cited as "log 51.1". M5 is recorded as not met (`PLAN.md`, M5 status line; issue
#78). No rerun is planned, because the chamber is not free (Aaron, 2026-11-26).

**What the test shows.** Twelve flat green squares of known area on blue mats, one in each slot, were
read in 3 runs (26 stills, production `d6-daylight`). The rule was at least 11 of 12 squares inside
the slot's band in every run, and no slot outside in 2 runs. Neither method met it:

- The green threshold put 0 of 12 inside the band in every run, with errors from -93% to +18%. It
  under-read the four centre slots, where the light and the lens bring the green down to the fixed
  cut of 0.1, and over-read most of the others.
- Grow from leaf cores put 3, 4 and 3 of 12 inside, with errors from -0.7% to +10.5%. It removed the
  centre-slot error. What is left is mostly an over-read, largest on the 10 mm squares, and larger
  than the bands of 1.2% to 3.1%.

**Conclusions.**

1. Segmentation, not geometry, is the largest remaining error source for area, and the bands do
   not include it. With Grow from leaf cores the error was larger than the band on 9 of the 12
   squares, by up to about 7 times; with the green threshold it was larger on all 12 (section 51).
2. The rig therefore gives an area as an estimate. It does not give a definite plant area, and no
   measured error range exists for living plants.
3. The error depends on the object's size and, for the green threshold, on where it lies in the
   frame. A bias that changes with size bends a growth curve as a plant grows. How much it changes
   a comparison between treatments is not shown here.
4. The bands remain what `docs/measurement-trust.md` says: for flat objects at tray-top height, at
   the locked focus. This test did not recheck them on flat targets.

**Limits of these conclusions.**

- One rig, one calibration, one lens position, flat squares only, 26 stills.
- The three runs differ only in how the squares were put back. The slots stayed the same, so no run
  is independent data for a band fitted to these results. The test was not rerun in different slots,
  so a band that includes segmentation error is not validated.
- Fixes for the over-read were tried and work only for the setup they were tuned on. That is Aaron's
  assessment of 2026-11-26. It is not a measured result and no record of those attempts is in this
  log.
- Plants, plant height, soil, overlapping leaves and backgrounds other than blue mats are not covered.

**What would change them.** A rerun with the squares in different slots, to check a band that
includes a measured segmentation term; a measurement on living plants against a hand reference
(sections 33 and 34.1 started this); or a segmentation method that works across setups. None is
planned. What researchers see in the meantime is issue #536.

*Development note, not a measurement (issue #536):* the Gallery now shows one line under the tray
table saying the area is an estimate and that the ± range leaves out errors in finding the plant's
edges, and the operator guide (*What the uncertainty column means*) now says what the numbers can
and cannot be used for. The Grow from leaf cores warning quoted above ("leaf edges on blue mats
read a little small") was removed from the page for this reason: it pointed the wrong way for flat
squares. Only its second part, "Algae or green soil can count as plant.", stays.

**Where the rest is.** Results, data and the jump table: section 51 above and
`experiments/78-acceptance/`. The claim's scope: `docs/measurement-trust.md`, *The claim* and
*Limits of the evidence*.

## 52. Time-lapse video memory: the peak while the rig keeps working (issue #503, method written 2026-11-26, before the run)

**Label: development check.** Purpose: find how much memory a time-lapse video needs at its peak
while the rig keeps taking its scheduled photos and reading its trays, so that the memory limit of
the video job (`MEMORY_LIMIT_BYTES` in `src/npec_rig/timelapse.py`) rests on a measurement. This
section is written before the run. The limit is a decision at the end (52.6), not a result.

### 52.1 Why this is measured

A video is made in a child process, and ffmpeg runs inside that child. The child sets a cap with
`RLIMIT_AS` to `MEMORY_LIMIT_BYTES`, now 2 GiB. That number is a placeholder, never measured
(`timelapse.py`, comment above the constant). Making a video while the rig keeps taking photos is
normal use, and a process killed for lack of memory could disturb a running experiment (#430, #503).

Three memory figures are read from `/proc`, and they mean different things:

- **VmPeak**: the highest virtual size of a process (address space reserved, not all in use).
  `RLIMIT_AS` caps this figure, so the limit is set from VmPeak.
- **VmHWM**: the highest resident size (memory actually held in RAM). The Linux out-of-memory
  killer acts on resident memory, so VmHWM is what threatens other processes.
- **MemAvailable**: what the whole Pi can still give out. Pi-wide used memory is MemTotal minus
  MemAvailable.

ffmpeg inherits its own separate 2 GiB cap, so the child and ffmpeg together can reach about twice
the limit. `choose_frames` holds database rows, not pixels, so the frame count does not by itself
raise memory; each frame is decoded one at a time in `_encode`.

### 52.2 Rig and data

Development `npec-rig-01` (Pi 5, **8 GB**, 2 GiB swap). This is not the 4 GB production Pi, so
absolute per-process peaks and Pi-wide used memory are reported, from which a 4 GB budget is worked
out in 52.6. App version d6feef7 (branch 531-auto-exposure-rig-settings), checked identical to main
e312cff in `timelapse.py`, `routes/data.py`, `tray_readings.py` and `camera_process.py`. No deploy
and no restart.

Data: experiment 4 "Dario 13 Emergence", running, one photo every 300 s, about 3,800 photos since
2026-11-13 (about 13 days), 6 trays. The issue's longest case (about 1,000 frames per tray, 3 weeks
at 2 an hour) is out of reach. **5 photos an hour on one tray (about 1,560 frames) is a stand-in
for it**, not the case itself.

### 52.3 Cases

Start is at or before the experiment's start and end is the time of the run's start. Smallest first.
Every case runs while the app keeps its normal live capture and tray reading.

| Case | Trays | Photos an hour | Mask | Frames (about) |
|---|---|---|---|---|
| A | one | 1 | no | 313 |
| B | one | 2 | yes | 626 |
| C | all 6 | 1 | no | 1,900 |
| D (stand-in) | one | 5 | no | 1,560 |
| E | the case with the highest child VmPeak, repeated once | | | |

**Case F was added after A to D were run:** one tray, 5 photos an hour, with the mask. Case B (the mask)
had the highest child VmPeak and case D (the stand-in rate) the most frames, so F puts the two together.
It was not in the method as first written. Frame counts in the table are the estimates made before the
run; the counts found are in 52.8.

Each job is started about 20 s before the next scheduled photo is due, so the tray reading of that
photo overlaps the video. No export and no Reprocess run (the app refuses the combination).
**No "alone" case is run.** An "alone" run for all trays would pause the experiment. So the share
of memory due to the video alone, against the rig's own use, is not separated from it; the figures
are the peak of both together.

### 52.4 Method

1. The sampler `experiments/503-timelapse-memory/sample.py` (standard library only) reads `/proc`
   every 0.25 s and keeps the highest VmPeak and VmHWM of each process: the app, the video child and
   ffmpeg (the camera child is not sampled by itself; its memory is part of Pi-wide used memory). It
   writes one CSV row per second:
   VmPeak, VmHWM and VmRSS of each, MemTotal, MemAvailable and used memory.
2. Jobs are started by `POST /api/data/timelapse` on the development server.
3. **Safety.** Smallest case first. `free -m` before each run; start only with about 5 GiB
   available. The sampler aborts the video job (ffmpeg first, then the video child; never the app or
   the camera child) if used memory passes 3.0 GiB or MemAvailable falls below 1.0 GiB. After each
   case: `NRestarts` of `npec-rig`, the kernel log for out-of-memory kills, and whether experiment
   4's photos stayed on time.
4. A case that fails with "ran out of memory" has reached the 2 GiB cap. That is itself a result.
   Measuring beyond it needs a build with a higher cap and Aaron's approval.

### 52.5 What the results will give

Per case: frames, highest VmPeak and VmHWM of each process, lowest MemAvailable, highest used
memory, whether photos stayed on time, and the CSV paths (`experiments/503-timelapse-memory/data/`,
or the path set at the run).

### 52.6 Decision rule, written before the run (a decision, not a measurement)

`MEMORY_LIMIT_BYTES` = the largest measured child VmPeak plus a margin, **only if** the summed
resident peaks (app, camera child, video child and ffmpeg) fit a 4 GB Pi with 0.5 GiB to spare.
Otherwise the limit is set lower, so large requests fail with the existing message instead of
pushing the Pi towards an out-of-memory kill.

**The margin (decision, Aaron, 2026-11-26): 25%, rounded up to a multiple of 256 MiB.** It was proposed before the run and confirmed after the results.

### 52.7 Limits of the evidence

- One rig, with 8 GB, not the 4 GB production Pi; the 4 GB fit is worked out from absolute figures,
  not observed.
- One experiment's photo sizes, as stored (the photo quality setting of that time).
- 13 days of data, not 3 weeks; case D is a stand-in.
- The issue's longest case (3 weeks, about 1,000 frames per tray, with the mask) was not run: development
  holds 13 days. At 1.5 GiB such a video could fail with "ran out of memory" where it would have passed at
  2 GiB. Case F, the nearest, sits 0.35 GiB under the new cap; the slope in 52.8 puts the longer case
  below it, but that is read off six runs and is not a measurement.
- No "alone" case (52.3). The cap itself was never reached: no run ended with "ran out of memory",
  so how a video behaves at the new, lower cap is not observed on the rig.
- If ffmpeg reaches its own cap, the message shown does not mention memory.
- The cap message says "GB" for a value in GiB (`_failure`); fixed in the same change as the constant (52.8).

### 52.8 Results

**Label: development check.** Run 2026-11-26 15:07 to 15:43 UTC on `npec-rig-01`, app `d6feef7`, experiment 4
running. Every video ended `ready`. `NRestarts` of `npec-rig` stayed 0, the kernel log held no
out-of-memory kill, and the app's journal held no error in that time. Photos stayed on time: 10 photos
between 15:00 and 15:50 UTC (the list is in `data/photo-times-15-00-to-15-50.txt`), each 300 s after the one before. Every run took place alongside the live
photo and tray reading (52.3). Raw data: `experiments/503-timelapse-memory/data/` (one CSV of the
sampler and one JSON of the run per case); scripts `sample.py` and `run_case.py` in the folder above.

Peaks are the highest value seen (sampled every 0.25 s). Memory is in GiB (1 GiB = 1,048,576 kB).

| Case | Frames | Seconds | Child VmPeak | Child VmHWM | ffmpeg VmPeak | ffmpeg VmHWM | Lowest MemAvailable | Highest used (Pi-wide) |
|---|---|---|---|---|---|---|---|---|
| A one tray, 1 an hour | 133 | 60 | 0.93 | 0.40 | 0.74 | 0.18 | 5.42 | 2.42 |
| B one tray, 2 an hour, mask | 256 | 155 | 1.08 | 0.56 | 0.74 | 0.18 | 5.44 | 2.43 |
| B again | 256 | 166 | 1.08 | 0.56 | 0.74 | 0.18 | 5.29 | 2.56 |
| C all 6 trays, 1 an hour | 664 | 289 | 0.94 | 0.41 | 0.74 | 0.18 | 5.48 | 2.35 |
| D one tray, 5 an hour (stand-in) | 631 | 277 | 1.02 | 0.49 | 0.74 | 0.18 | 5.37 | 2.50 |
| F one tray, 5 an hour, mask (added) | 632 | 407 | **1.15** | 0.63 | 0.74 | 0.18 | 5.17 | 2.55 |

"Highest used" is MemTotal minus MemAvailable in the one-second rows; the lowest MemAvailable is from
the 0.25 s samples, so the two do not add up to the 7.9 GiB total. The app's own figures are for its
whole run since it started, not for the video: VmPeak 2.16 GiB and VmHWM 1.23 to 1.24 GiB in the cases (the
camera child is not sampled by itself). The frame counts are lower than the estimates in 52.3: steps
with the lights off in every photo give no frame (`choose_frames`), and 9 to 52 steps with photos but
no usable tray were skipped. The two runs of case B had the same child VmPeak (1,137,232 kB).

What the figures show:

- The child's VmPeak is set mostly by the mask and little by the number of frames. Going from 133 to
  631 frames (A to D, no mask) raised it by 0.09 GiB; adding the mask (D to F) raised it by 0.14 GiB.
  Whole-rig 3-week cases were not run, so this slope is read off these six runs and is not a
  measurement beyond them.
- ffmpeg's VmPeak was the same, 0.74 GiB, in all runs, and its resident peak 0.18 GiB.
- Neither cap (2 GiB each) was reached.
- The 4 GB budget. The rule in 52.6 sums the resident peaks of four processes; the camera child was not
  sampled, so that sum could not be made, and the Pi-wide figure is used instead (a change from the
  method as written). The highest Pi-wide use was 2.56 GiB, on a Pi whose idle use was about 0.9 GiB
  (Hailo-10H and the development services in it). A 4 GB Pi has about 3.8 GiB usable (an assumption, not read
  from a 4 GB Pi), so about 1.2 GiB would stay free. Production's idle use was not measured here, so this is a fit worked out from
  dev's absolute figures, not observed.

**Decision (not a measurement): `MEMORY_LIMIT_BYTES` = 1.5 GiB (1536 MiB).** It is the highest child
VmPeak, 1.15 GiB, plus 25%, rounded up to 256 MiB, which is the rule of 52.6, and the 4 GB fit above
holds. It replaces the 2 GiB placeholder. The 25% margin was confirmed by Aaron on
2026-11-26 (52.6). The failure message now gives the limit in decimal GB with one decimal
(1.5 GiB shows as "1.6 GB"); before it printed GiB as "GB" rounded to a whole number.

## 53. JPEG ringing at a sharp edge in a synthetic test scene, on and off the 8 x 8 block grid (issue #547, written 2026-11-26, after the measurement)

**Label: development check.** This is about a test fixture, not about the rig's trays, plants or
table. It is written down because it changed how a test scene is drawn, and because the margin it
measures is small enough that the next person halving a scene should know about it.

### 53.1 Why it was measured

Issue #547 halved the synthetic scenes of `tests/test_tray_readings.py` from 10 px/mm to 5 px/mm to
cut the file's run time. One of them, `_matted_tray_scene`, draws a tray whose soil is hidden under
blue mats: a large rectangle of mat-edge colour (`MAT_EDGE_RGB`, RGB 100, 105, 96) on a blue tray,
with a mint leaf elsewhere on the tray. The mats must not read as plant. Halved exactly, the scene
stopped behaving: the mats seeded their own leaf cores and the tray's grown area came out at
7,756 mm² where 1,156 mm² was expected.

### 53.2 What was measured and how

A photo was taken of each scene through the ordinary capture path (`captures.take_photo`, the
synthetic camera backend, the rig's own JPEG settings), the stored JPEG was read back, and the
greenness of every pixel inside the mat rectangle was worked out the way the segmenter does,
`(2G - R - B) / (R + G + B)`. Two numbers are reported for each scene: the highest greenness
inside the rectangle, and how many of its pixels reach `segmentation.GROWN_CORE_MIN` (0.07), the
cutoff above which a pixel can start a leaf. The mat colour itself is a flat 0.0465, so anything
higher is the JPEG's doing. One photo per scene; the drawing and the encoder are deterministic, so
there is no spread to report. Measured 2026-11-26 on the controller `testpi-02`, branch
`547-faster-unit-suite`.

Three scenes:

| Scene | Mat rectangle | On the JPEG 8 x 8 grid? |
|---|---|---|
| 10 px/mm, as it stood before #547 | y 600 to 1200, x 2000 to 3100 (660,000 px) | No |
| 5 px/mm, halved exactly | y 300 to 600, x 1000 to 1550 (165,000 px) | No |
| 5 px/mm, moved onto the grid | y 304 to 600, x 1000 to 1552 (163,392 px) | Yes |

### 53.3 Results

| Scene | Highest greenness in the mats | Pixels at or above 0.07 | Margin to the 0.07 cutoff |
|---|---|---|---|
| 10 px/mm, off the grid | 0.0612 | 0 | 0.0088 under |
| 5 px/mm, halved exactly, off the grid | 0.2263 | 603 | 0.1563 over |
| 5 px/mm, on the grid | 0.0535 | 0 | 0.0165 under |

JPEG encodes in 8 x 8 blocks. An edge that falls inside a block is spread across the whole block
when it is encoded, and the ringing around it reaches further from the true colour than an edge
lying on a block boundary. At 10 px/mm the scene was already off the grid, but its ringing stopped
0.0088 below the leaf-core cutoff; halving the coordinates moved every edge to a different place
inside its block and the ringing rose past the cutoff, by a wide margin. Aligning the two blocks to
multiples of 8 put the whole mat rectangle 0.0165 under it again.

### 53.4 What was decided, and what it does and does not cover

The on-grid 5 px/mm scene was kept. The alternative, keeping this one scene at 10 px/mm, was
timed: one photo of it read through `tray_readings.read_photo` takes 1.33 s at 10 px/mm against
0.33 s at 5 px/mm, and twelve tests in the file use the scene, so the alternative costs at least
12 s on a file that now runs in about 31 s.

This covers:

- One synthetic scene, one colour pair (`MAT_EDGE_RGB` against `TRAY_BLUE`), one rectangle size,
  the rig's current JPEG quality setting, and one encoder (Pillow, as `captures` uses it).

It does not cover:

- Real photographs. Real mats are not aligned to the JPEG block grid, so this scene now exercises
  an alignment production never meets. Nothing in the test suite now catches "leaf-core growth
  seeds itself from a mat edge in a real photo"; if that is wanted it needs a fixture photograph,
  not a drawn scene.
- Any claim about how much ringing a real photograph has. The figures above come from a drawn
  rectangle with a perfectly sharp edge, which is the worst case for ringing; a photographed edge
  is already soft.
- The other scenes in the file. They were halved without moving onto the grid and they still read
  the areas expected of them, but their margin to the cutoff was not measured.

## 54. M4 acceptance: 12 trays identified, a tray moved, a tag covered by black marker on clear plastic (issue #72, method written 2026-11-27, before the session)

**Label: development check.** The known answer is the layout a person sets out and records, not an
independent measurement of the trays, so this is not a reference comparison. It is the M4
acceptance test of `PLAN.md`, run on the development rig `npec-rig-01` with the app at `bfb5de2`
(no code change, no migration). The results are in 54.1.

**Changes since the issue was written (2026-10-08).** The 12 regions of `PLAN.md` became 6 table
locations (NW NM NE along the top of the photo, SW SM SE along the bottom) in #332. A tray counts as
moved after it has been found in another location for over 1 hour (`dwell.MOVE_AFTER`, a decision of
Aaron, 2026-10-30). Trays are placed from their cell A1 tag (#247); the app stores no rotation, so
the check reads it from the cell readings: cell A1 in the south-west corner of the tray outline is 0 degrees,
in the north-east corner 180. Dirty tags have no special handling: an unreadable tag gives a tray
outlined with "No tag" and a "not seen" report for 48 hours (#331, #318); measuring a tray with no
tag is #471, not part of this test (triage of #68, Aaron, 2026-10-27).

**Setup.** Experiment 4 (Dario 13 Emergence, 6 trays: tags 8, 9, 11, 12, 25, 51) keeps running with its
5 minute interval, and none of its settings is changed. Its 6 trays stay on the table, slid a few
centimetres to touch, each in the table location it had before, and are put back at the end (a
`restore` check compares each tray's location, cell A1 corner and centre with a snapshot taken
before). Six spare 4 x 5 trays (tags 55, 29, 49, 36, 50, 33, named A to F), each with its own unused
tag in cell A1, take the other slots. The test photos are taken by hand with the Capture button of
the Gallery, which puts them into the running experiment, so they are read for trays like the
scheduled ones; the scheduled photos continue and also count. The spare trays and the hand-taken
photos therefore appear in experiment 4's own readings and Table locations panel (a decision of
Aaron, 2026-11-27: leaving the experiment running is acceptable). Chamber lights are steady from about
08:35 to 00:00 UTC.

The layout was chosen by hand before the session, not drawn at random: 12 trays in 2 rows of 6
(North 1 to 6, South 1 to 6, trays touching), every tray at 0 or 180 degrees (A1 south-west or
north-east, the 12-tray rule of `reference/trays.md`), with a mix of both, and experiment 4's trays
kept in their table locations so that its own dwell record does not change. The layout is in the
rig's `m4.py` (below) and in the figures.

**Check 1, 12 trays identified.** After the layout is set and nobody is in the chamber, the newest
5 photos with the lights on are read for trays. Pass: in every one of them, all 12 tags are read
with the tray found in the photo, each tray is in the planned table location with cell A1 in the
planned corner, no tag is read that is not on the layout, and no tag is read twice.

**Check 2, a moved tray.** Two spare trays (E, in South 3 turned 180 degrees, and F, in South 6 at 0)
are lifted off and put back in each other's slots, each turned 180 degrees. Nothing else moves for the
next hour and a few minutes. Pass: the first photo after the swap lists both as moved since the
previous photo (SM to SE and SE to SM); about 65 minutes later the Experiments page's Table
locations panel shows, for each of the two, a move from the old to the new location and "Now in" the
new one; no other tray of the experiment shows a move.

**Check 3, a covered tag.** Soil cannot be brought into the chamber (it could interfere with the
running experiment), so dirt is stood in for by clear plastic sheets about 7 x 7 cm with solid black
permanent marker on them, made beforehand over a printed copy of the tag. There are five, one per
level: 0, no marker (a control: does clear plastic alone change the reading); 1, about 10% of the
tag's area covered (a 13 mm blotch over one corner of a 40 mm tag); 2, about 25% (a band across one
side); 3, about 50%; 4, all of it. The fractions are a choice, not measurements, and the tag size is
to be measured when the sheets are made. On one spare tray, a sheet is taped by one edge over its tag
for each level in turn, 3 hand-taken photos after each level (a burst), then the sheet is taken off and 3 photos follow.
Levels after the first one at which the tag is no longer read are skipped. Pass, from the decision
of 2026-10-27 (today's behaviour): at no level is any tag number read that is not on the layout or
any other tray named by this tray's number; the rig keeps taking a photo a minute and its pages
load; a tag that is no longer read shows as a tray outlined with "No tag" or as "not seen" with its
warning; the other 11 trays keep reading as in check 1; with the sheet off, the tag is read again
within 3 photos.

**What is recorded.** Every check command of `~/scratch/72-m4-acceptance/m4.py` (read only: GET
requests to the rig and one ssh read) is appended with its UTC time to `session-log.txt`. The person
writes nothing down: the photos carry their own times, hand-taken photos come in bursts (3 after the
layout is set, 2 after the swap, 3 per cover level, 3 after the sheet is off), and the person's
messages to the checker mark each step. The photos and their tray readings stay in the
experiment's folder on `npec-rig-01`. At the write-up the session log is copied to
`docs/figures/54/` and the overlays the Gallery draws for the first photo of each check are copied
beside it, as `docs/figures/README.md` asks.

**What it covers and does not.** One rig, one calibration, one layout of 12 empty or lightly planted
4 x 5 trays, one tag per tray in cell A1, one covered tag, black marker on clear plastic as the stand-in for dirt. Not covered: other
rotations (any angle other than 0 and 180), fewer than 12 trays, a tag half hidden by a leaf,
real dirt (sharp-edged covers are not irregular soil or smears), a tray out of the chamber for over 48 hours, and centroids against a tape
measure (the issue asks for identification, movement and degradation). The layout is not random.

### 54.1 Results (session of 2026-11-27, 08:51 to 10:26 UTC, written the same day)

**Label: development check.** Development rig `npec-rig-01`, app `bfb5de2`, inside the running experiment 4
(folder `2026-11-13_f991a199`), calibration `20261113T080210445944`, validation `20261113T080345991857`, lens 5.75
locked. Experiment 4 kept its 5 minute interval; no setting was changed and none of its photos was missed (271 taken
since its last start, 0 missed, read from the rig at 11:41 UTC). 54 photos from 08:51:15 to 10:26:15 UTC were
analysed, 21 on the 5 minute schedule and the rest taken by hand with the Capture button. None carried an exclusion.
Spares A to F were tags 55, 29, 49, 36, 50 and 33. Data: `docs/figures/54/photos72.csv` (one row per photo),
`data72.json`, `session-log.txt`; scripts in `experiments/72-m4-acceptance/`; run with `analyse72.py` after the session
(read only, GET requests).

*Figure 54-a.* `docs/figures/54/timeline-54.png`: every photo of the session. A circle is read or as planned, a cross is
not read or not as planned; the grey bars are what lay on tag 49. Made with `make_figure72.py` from `photos72.csv`.
The layouts are `layout-1.png` and `layout-2.png` (`make_layouts.py`) and experiment 4's trays before the session are
in `before-exp4-layout.jpg` (numbered by `m4.py snapshot`, taken from experiment 4's photo of 08:36:15 UTC).

**Check 1, 12 trays identified: met.** The spares were placed between 08:51 and 08:56. In the 4 photos from 08:56:15
to 08:57:16 UTC (3 taken by hand, 1 scheduled) all 12 tags were read with the tray found in the photo, each in its
planned table location with cell A1 in the planned corner (0 degrees for 9 trays, 180 for 3: tags 29, 49 and 50), no
tag read that is not on the layout and none read twice. Tray 36, at the east edge of the frame, carried the warning
"partly outside the photo" and was read correctly. The method asked for 5 photos; there were 4 (the photo of 08:51:15
is from before the spares were placed). Not met in the 4 photos: nothing.

**Check 2, a moved tray: met.** Tray 50 was lifted from South 3 and put in South 6, tray 33 from South 6 to South 3,
each turned 180 degrees (tags 50 and 33). The first photo after (09:01:18 UTC, `2026-11-27T090118_293174`) lists
"tray 33 SE to SM" and "tray 50 SM to SE" as moved since the previous photo, and it and the next 3 photos (09:01:18
to 09:01:27) read all 12 trays as planned for layout 2. The Table locations panel was read at 10:18 UTC, after the
first photo more than an hour later (10:06:15): tray 50 shows "SM to SE, 27 Nov 09:01" and "Now in SE"; tray 33 shows
"SE to SM, 27 Nov 09:01" and "Now in SM". No other tray showed a move that day: trays 25, 29, 36, 49, 51 and 55 had
none, and trays 8, 9, 11 and 12 show only their moves of 16 November, from experiment 4's own shuffle. A first read at
10:18 gave tray 50 as "now SW" because the checking script attached tray 51's line to tray 50 (warned trays have an
extra line in the panel); the panel was right, the script was fixed and run again.

**Check 3, a covered tag: met for the claim tested, with a result the claim did not ask for.** The plan was five
clear plastic sheets with black marker. The first, a control with no marker, hid the tag (Aaron: "control tag reflects
too much light"), so from the second the pieces were the black parts cut out of the plastic, ink side up,
taped by their outer edge. Aaron measured them (instrument and number of readings not stated to me) and the share is of a
nominal 40 x 40 mm tag, whose own size was not measured here.

| What lay on tag 49 | Size (mm) | Share of tag | Photos | Tag 49 read | Other 11 trays as planned | Wrong or repeated tag |
|---|---|---|---|---|---|---|
| Nothing (before), 08:56 to 09:01 | | 0% | 8 | 8 of 8 | 8 of 8 | 0 |
| Clear plastic, no marker | not measured | 0% of black | 3 | 0 of 3 | 3 of 3 | 0 |
| Plastic off | | 0% | 2 | 2 of 2 | 2 of 2 | 0 |
| Black piece 1, centre of tag | 13.99 x 10.65 | 9.3% | 3 | 0 of 3 | 3 of 3 | 0 |
| Black piece 2 | 21.29 x 20.8 | 27.7% | 3 | 0 of 3 | 3 of 3 | 0 |
| Black piece 3 | 31.92 x 29.64 | 59.1% | 3 | 0 of 3 | 3 of 3 | 0 |
| Black piece 4 | 40.45 x 39.36 | 99.5% | 4 | 0 of 4 | 4 of 4 | 0 |
| Black piece 1 again, just inside the black edge | 13.99 x 10.65 | 9.3% | 3 | 0 of 3 | 3 of 3 | 0 |
| Nothing, all covers off, 09:16 to 10:16 (scheduled) | | 0% | 13 | 13 of 13 | 13 of 13 | 0 |
| Small piece | 4.83 x 4.85 | 1.5% | 3 | 0 of 3 | 3 of 3 | 0 |
| Medium piece | 6.71 x 7.34 | 3.1% | 3 | 0 of 3 | 3 of 3 | 0 |
| Large piece | 9.65 x 9.44 | 5.7% | 4 | 0 of 4 | 4 of 4 | 0 |

The photos are assigned to what lay on the tag from Aaron's messages (times in chamber time, +1 hour) and from the
bursts of hand-taken photos, 3 per piece; the windows are in `analyse72.py`, `STATES`. Where a photo's state is a
guess, it is a scheduled photo that fell inside a burst: 09:06:15 (taken as clear plastic, since the next photo 29 s
later reads the tag), 09:11:15 (piece 4) and 10:21:16 (large piece). Aaron's first piece was not "too large": it was
9.3%, a little under the 10% planned; the planned 25% and 50% came out at 27.7% and 59.1%.

- **No wrong number.** In all 54 photos no tag was read that is not on the layout and none was read twice. In all 29
  photos with something on tag 49 (3 plastic, 16 in the first series of pieces, 10 in the second), the tag was not read,
  the tray was outlined with no tag and the rig reported "not seen" for tray 49. That is today's behaviour decided on
  2026-10-27 (#68).
- **The other 11 trays were unaffected** in all 29 covered photos and in every photo with the spares on the table
  except one taken during the put-back.
- **The rig kept running.** The scheduled photos of the experiment followed 5 minutes apart and none was missed, including the 13 from 09:16 to 10:16 after the first covers;
  every reading above was made through the rig's API while the covers were on.
- **Tag 49 was read again after the covers came off:** in 2 photos within 1 minute of the plastic coming off (09:06:44
  and 09:06:48) and in all 13 scheduled photos from 09:16:15 to 10:16:15 after the black pieces (the first photo after the pieces came off, 09:16:15, already read it). After the small, medium
  and large pieces no photo of the tag followed, because the trays were being removed; so recovery is shown after the
  first two series only.
- **A cover of about one square of the tag loses it.** The smallest piece, 4.83 x 4.85 mm, about one of the 8 x 8
  squares of a 40 mm tag (to be checked on the tag itself), was enough, in the centre of the tag (9.3% piece) and just
  inside the black edge. No smaller piece was tried, so no size below which the tag still reads is known. The reader
  reads a tag fully or not at all: no partly read tag gave a wrong number.

**Restore.** Experiment 4's trays were put back by Aaron. Trays 8, 9, 11 and 12 lie in the same table location with A1
in the same corner (centres about 39 to 81 mm east of before, up to 23 mm south, at about 4.85 pixels per millimetre). Trays 25 and 51 lay on the line between the
north and the south row and are now in NW instead of SW (40 and 23 mm north of before). Aaron accepted this on
2026-11-27 ("the location is fine"). The rig recorded it: experiment 4's panel shows "SW to NW, 27 Nov 10:26" for both
at 11:41 UTC. This is a move of the trays as the rig reads them, in a running experiment.

**Where it differs from the method.** 4 photos for check 1, not 5. The levels of check 3 are not the 10, 25, 50 and 100%
planned, and the clear sheets were dropped for black pieces cut to size, after the control failed. A second 10% run and
three smaller pieces were added at Aaron's choice. The test went into experiment 4's own data (decision of Aaron,
2026-11-27): its readings, export and Table locations panel now hold the 6 spare trays for 48 hours, and its photos
hold 33 hand-taken photos.

**What it covers and does not.** One rig, one calibration, one hand-chosen layout, 12 empty or lightly planted 4 x 5
trays at 0 and 180 degrees, one swap of one pair, one covered tag with black pieces on a tag in cell A1. Not covered:
random positions and rotations, other angles, fewer than 12 trays, soil or other dirt, a patch smaller than 1.5%,
other tags, how often a tag is hit by dirt in a real run, a tray left more than 48 hours, and centroids against a tape
measure. The covered tag results come from one tag. The time-in-location rule (1 hour) was checked with one pair of
trays: the panel could show the move from the scheduled photo of 10:06:15, 1 hour 5 minutes after the swap photo, and
showed it at the first read, 10:18; when it first showed it was not read.


## 55. A tray lying off the grid of its touching neighbours (issue #577, written 2026-11-27, after the measurement)

**Label: development check.** Why the app returned twelve tray outlines for eleven trays on a
production photo, what the wrong outlines cost in the reported numbers, and what was tried against
it. Written after the measurement: the fault was found while looking at a live experiment, not in
a planned test. It extends sections 20 and 21, which chose and built the blue finder; nothing
there has a tray lying off its neighbours' grid.

*Data.* Production (`d6-daylight`), experiment 2 ("Preliminary test parent lines"), photo 319 of
2026-11-27 13:20 UTC, copied read only with its calibration and its saved tag detections. Ten
trays lie touching in two rows of five; an eleventh (tag 27) lies to their left, shifted down by
about half a tray, so it straddles the boundary between the two rows. The same twelve outlines are
in all 41 daytime photos of this layout, 09:40 to 13:20 UTC: one layout, not 41 independent cases.
Scripts and the copied data: `experiments/577-tray-offset-repair/`.

*Method.* The app's own finder (`tray_placement.find_outlines`, commit `6014fb9`) was run offline
on the copied photo with the production calibration, and its outlines compared with the
`tray_reading` rows production had already stored. The left tray's true outline was read by eye on
a full-size crop, repeatable to about 10 px (1 mm at this scale).

*Result (2026-11-27).* The offline run reproduced production exactly: the same twelve outlines.

| Measured | Value |
|---|---|
| Left tray, known outline (by eye, full-size crop) | x 257 to 1746, y 2774 to 4564 px; centre (1001, 3669) |
| The two app outlines covering it, centres off by | 970 px and 835 px, about 196 mm and 169 mm |
| Plant area on the untagged outline | 82.3 mm² |
| Plant area reported for tray 27 | 6.6 mm² |
| Tray 27's twenty cells span | y 2010 to 3382 px, against the tray's real 2774 to 4564 |
| Cells of tray 27 holding any green | 4 of 20 |

So the plants of one tray were counted on an outline with no tray ID, and the named tray reported
a twelfth of the area actually in it. The cause is in `_cells`: the blue rims of touching trays
form one blob, and the blob's rectangle is cut into a uniform grid of tray-sized cells (here
6 x 2 = 12). A tray that does not sit on that grid cannot be represented.

*What the rig said about it.* Nothing that pointed at the fault. Tray 27 carried only "partly
outside the photo", which is false for it: that flag belonged to the whole blue blob, so every one
of the twelve outlines carried it because one tray at the end of the block met the frame. The
untagged outline carried "no tag", which was true but said nothing about its tagged neighbour.

*Options tried, all on copied data.* Scored as in section 20 (a tray is found when its centre lies
within 30 mm of the known centre and the outlines overlap by at least 0.80), on photo 319 and on
the 44 stills with known answers of section 20.

| Option | Photo 319 | The 44 old stills | Time per photo | Verdict |
|---|---|---|---|---|
| A. The app now: blue rim, uniform grid cut | 12 outlines, the left tray split across two | prod 12/12, dev 8/8, hard 11/11 | 0.4 s | Fails on this layout |
| B. Method E of section 20: rectangles fitted to the whole picture, tags off | 7 of 11 trays, 1 false; left tray at (1008, 3680) | not rerun | 26 s | Too slow, loses trays |
| C. Ring fit alone: the tray-sized rectangle whose outer rim loop the blue best covers | 11 trays; left tray at (1006, 3672) | prod 11/12, dev 6/8 | 0.6 s | Worse than A |
| D. A, then repair only the cells the blue rim does not support | 11 trays, one per tray; left tray at (1006, 3672), 1 mm from the known centre | identical to A on all 44, and on the 24 held-out stills of 20.1 | 6 to 9 s | Works here, not adopted |

Option D separates well on this photo: the two bad cells score 0.38 on rim coverage and the ten
regular trays 0.61 to 0.92. Its thresholds (0.45 suspect, 0.60 accept, a minimum move of a quarter
of a tray) are decisions, not measurements, chosen against this one photo.

**Limits of the evidence.** One real failing layout and one photo; the other 40 are repeats of it.
The 44 and 24 stills show that D changes nothing where the app is already right, not that D fixes
anything: none of them has a grid failure. Nothing here shows D works on another offset layout, a
tray turned sideways, two offset trays, or a tray offset along its row. The left tray's known
answer is one reading of one crop by one person, good to about 10 px. The top and bottom plastic
edges of the ten regular trays lie within 6 mm of the app's outlines; their left-right positions
were not measured independently, and A and C differ by 3 to 18 mm there, with no evidence which is
closer. Right-edge trays, partly outside the frame, are the weak spot of any ring fit. Timings are
on the controller with 800 MB free; production is a 4 GB Pi 5 and was not timed.

*What was done (2026-11-27, Aaron).* Option D was **not** adopted: it patches a cut that assumes
touching trays lie on a grid, which this photo shows they do not, and its three thresholds rest on
this one case. Two things were shipped instead, neither of which moves any outline:

1. "Partly outside the photo" is now worked out per tray instead of per blue blob, so only a tray
   that really reaches the frame carries it.
2. A block of touching trays holding both a tag and an outline with no tag — fewer tags than
   outlines, as here, 11 against 12 — warns every tray in the block with **"fewer tags than
   trays"**, not only the untagged outline. Tray 27 would have carried it. A block with no tag at
   all is not warned: nothing there says how many trays it holds, so the count cannot be short,
   and the development rig's 2 x 2 trays were photographed untagged (section 20). That is the
   blind spot of counting tags, and a block whose tags were all missed stays silent.

The way the trays are placed is to change next, to placing each tray from its own tag and letting
the blue account for the rest, measured against this photo and a wider set of production photos
before it goes in (#577).

*Figure.* `docs/figures/55/compare-319.jpg`: photo 319 with the app's twelve outlines (left) and
option D's eleven (right); the left tray is the one split in the left-hand picture. Made by
`experiments/577-tray-offset-repair/scripts/hybrid_319.py` as `compare_319.png` in that folder,
scaled to 2318 px wide and saved as JPEG quality 85 for this section on 2026-11-27.

![Photo 319: the app's twelve outlines against option D's eleven](figures/55/compare-319.jpg)

## 56. Placing each tray from its own tag, against the blue finder (issue #577, method written 2026-11-27, before any still is read)

**Label: development check.** Section 55 showed that cutting one blue blob into a uniform grid of
tray-sized cells cannot represent a tray lying off its neighbours' grid, and what that costs. This
test asks whether placing each tray from its own tag does better, and whether it does any harm on
the layouts the blue finder already gets right. Nothing is changed in the app until this is
answered. Written before any still is read: the stills, the scoring and the result that would
justify a change are all fixed here first.

### 56.1 Methods

| Method | What places the tray | What the blue is used for |
|---|---|---|
| A. The app now (baseline) | the blue rim, cut into a uniform grid of tray-sized cells (`tray_placement.find_outlines`, `name_trays`) | everything; tags only name the outline they lie inside |
| B. Tags alone | each tray tag, offset to its tray's centre | nothing |
| C. Tags anchor, blue explains the rest | each tray tag, as in B, then the outline nudged onto the blue rim beside it | the nudge, and the leftover: blue that no placed tray accounts for, and any overlap between two placed trays, is flagged |

B and C place a tray from its tag using **that tray's own learned tag-to-tray relationship**, not
from the tag's rotation. On a 4 x 5 tray the tag lies in cell A1, so the offset is known by
construction. On a 2 x 2 tray there is no A1: a corner is chosen and stays the same for the whole
experiment, so the offset and the direction of the tray's long side are taken from that tray's
first good photo and carried forward (`tag_on_tray`, `a1_bearing_deg`, as the app already does for
cells). This is stated before the run because `place_trays` today takes the tray's tilt from the
tag's own rotation, and researchers glue tags on at whatever angle they like (#385, section 32.2),
so that path is not used here.

### 56.2 Stills

About 40 stills, read only, copied with their calibration and their stored tag detections; nothing
is written on any rig. Three sources:

| Source | Where | What it contributes |
|---|---|---|
| Old production | the `ac-testing` disk image on the T7 backup, read with `debugfs`, not mounted | several experiments over several days, including the tray-tracking run where trays were deliberately moved |
| Production | `d6-daylight`, read over ssh | experiment 2, including photo 319 of 2026-11-27 13:20 UTC, the one failing layout of section 55 |
| Development | `npec-rig-01`, read over ssh | 2 x 2 trays photographed untagged, and 4 x 5 trays |

Chosen before the methods are run, from contact sheets, to be spread over experiments and days
rather than repeats of one layout, and to hold all four of these:

1. The tray lying off its neighbours' grid (photo 319), the case the change exists for.
2. Stills where leaves cover one or more tags, the case B is expected to fail.
3. Stills of untagged trays, where B places nothing at all.
4. Tidy touching grids that A already gets right, for the no-harm check, which must be the
   largest group.

### 56.3 Truth and scoring, fixed before the results

*Truth.* By Aaron's inspection of each still, outlines drawn in magenta or red (never blue or
cyan: they cannot be seen on blue trays) and numbered, as in section 20.1. For photo 319 the known
outline of section 55 is used as well.

*Scoring, as section 20.* A tray is found when its outline's centre lies within 30 mm of the known
centre and the two outlines overlap by at least 0.80 (intersection over union). Also counted per
still: trays missed, outlines matching no tray, and, where both carry a tray ID, whether the IDs
agree. Reported per source and over the whole set.

*Also measured.* Seconds and peak memory per still, measured on a Pi 5 class device, not on the
controller or on `media-server`. Production is a 4 GB Pi 5 with no accelerator; the app's finder
takes 0.4 s per photo today.

### 56.4 What would justify changing the app, fixed before the results

C replaces A only if **all** of these hold:

1. C finds the off-grid tray of photo 319 within 30 mm of its known centre, which A does not.
2. On the tidy stills C's outlines agree with the known answer at least as often as A's. A result
   where C fixes photo 319 but loses a tray anywhere else is not enough.
3. C places no tray on a still where there is none, and finds nothing in a dark still.
4. C's leftover check flags the stills where it is wrong, rather than being quietly wrong.
5. C's time per still on a Pi 5 is within the budget Aaron sets when the number is known.

B alone is not expected to replace A: it places nothing for an untagged tray and nothing for a
tray whose tag is covered. It is scored to show how much of C's result comes from the tags and how
much from the blue.

### 56.5 Limits of the evidence, stated before the run

The off-grid case rests on one real layout, the one of section 55; the other photos of it are
repeats. Nothing in this set is known to hold a tray turned sideways, two trays offset at once, or
a tray offset along its row, so the result will not cover those. Truth is one person's reading of
each still, good to about 10 px on a full-size crop. The left-right position of a regular tray in
a touching block has never been measured independently (section 55), so a disagreement there
between A and C cannot be judged by this test. Right-edge trays, partly outside the frame, are the
weak spot of any method that fits to the blue. The stills are chosen by eye for variety, not at
random, and the methods are being compared on stills that will also have been looked at while
choosing them.

### 56.6 Result (2026-11-27)

*Stills actually used.* 59, read only: 12 from production `d6-daylight`, 12 from development
`npec-rig-01`, and 35 from the `ac-testing` disk image on the T7 backup, spread over 14 experiment
groups and 2026-10-09 to 2026-11-27. Two more were copied and could not be scored: their tag
search was never stored and their photo is of a scene with no trays. The off-grid layout of
section 55 is in the production set (four photos of it, the same layout). The set does **not**
hold a tray turned sideways, two trays offset at once, or a tray offset along its row, so the
result says nothing about those.

*How the methods compare, by the scoring of 56.3.*

| Set | Stills | A trays | C trays (from tags + from blue) | A's trays matched by C | C's trays matched by A |
|---|---|---|---|---|---|
| Development | 12 | 72 | 73 (47 + 26) | **72 (100%)** | 72 (99%) |
| Production | 12 | 89 | 108 (80 + 28) | 80 (90%) | 80 (74%) |
| Old production (T7) | 35 | 372 | 425 (376 + 49) | 299 (80%) | 299 (70%) |

- **C never comes up empty where A finds trays** (0 of 59 stills), the failure B has by
  construction. Where no tag is read, C falls back to the blue and returns what A returns.
- **C finds fewer trays than A on exactly 4 stills**, and they are the four of the off-grid
  layout: 11 against A's 12. That is the fault of section 55, corrected. On that still C's rim
  coverage is 0.82 to 0.98 per tray, the leftover blue is 0.18 of a tray, and C agrees with A on
  10 of A's 12 outlines, differing on exactly the two A splits wrongly.
- **C finds more trays than A on 21 stills.** This is its main fault and it has one cause: C
  places a tray for every tray tag it sees, including tags that are not on a tray.
- 20 stills have two C trays overlapping, which the leftover check reports.

*Rim coverage, 606 placed trays.* The share of a tray's 9 mm rim band that is blue.

| Trays | Count | Min | 1st decile | Median | 9th decile | Max |
|---|---|---|---|---|---|---|
| Placed from a tag | 503 | 0.08 | 0.48 | 0.76 | 0.95 | 0.99 |
| Found in the leftover blue | 103 | 0.00 | 0.06 | 0.39 | 0.78 | 0.95 |

*A floor on rim coverage, chosen from the spread above and not before it.* Dropping a tag-placed
tray whose rim band is less than a given share blue:

| Floor | Tag trays dropped | Stills where C > A | Stills where C < A | Stills where C = A |
|---|---|---|---|---|
| none | 0 | 21 | 4 | 34 |
| 0.30 | 16 | 18 | 4 | 37 |
| **0.40** | **28** | **16** | **4** | **39** |
| 0.45 | 35 | 15 | 6 | 38 |
| 0.50 | 61 | 12 | 19 | 28 |
| 0.60 | 115 | 8 | 22 | 29 |

0.40 is the knee: it removes the most trays that are not there before it starts removing trays
that are. At 0.45 genuine trays begin to go (C < A rises from 4 to 6) and by 0.50 the method is
losing 19 stills' worth. **The floor is a decision read off this table, not a measurement.**

*Time per still, measured on `ac-testing` (aarch64, 4 cores, 4 GB, the same class as production,
idle, nothing else running).*

| Step | Seconds |
|---|---|
| Decoding the photo at quarter size | 0.6 to 1.1 |
| A, the app's finder | 0.11 to 0.88 |
| C | 0.17 to 1.98 |

Against a budget of one photo per 60 s shared with every other task (Aaron, 2026-11-27), C costs
about 1 to 2 s. **Measured idle: not measured with the camera, scheduler and web server running,
which is the figure that counts.** Two things made that possible and are worth recording: the rim
band is scored only in the tray's own neighbourhood rather than across the whole frame, and the
nudge searches coarsely then finely. Before those, C took 6 to 9 s per still on a much faster
machine and gave the same answer.

*Against the conditions set in 56.4.*

| Condition | Met |
|---|---|
| 1. Finds the off-grid tray of photo 319 | **Yes**, within 1 mm of the known centre of section 55 |
| 2. At least as good as A on the tidy stills | **No.** 100% on development, but C places trays that are not there on 21 stills, 16 after the 0.40 floor |
| 3. Places no tray where there is none | **No**, for the same reason |
| 4. Flags itself when it is wrong rather than being quietly wrong | **Partly.** Overlaps are reported on 20 stills; a tray placed on a tag that is not on a tray is not |
| 5. Within the time budget | **Yes** idle, 1 to 2 s against 60 s; not yet measured under load |

**C is not adopted yet.** It does what it was built for and it never loses a tray, but it invents
trays from tags that are not on trays, and conditions 2 and 3 were written to stop exactly that.

*Two faults found while building the methods, recorded so they are not met again.* A tray tag lies
in one corner cell of its tray, but which corner depends on how the tray was laid down, and the
two readings put the tray's centre about 350 mm apart. The app settles it with the slot layout;
these methods had none and first took one reading always, which put 5 of 11 trays off the table on
the production still. Letting the blue settle it -- the corner whose outline covers more blue --
took the mean rim coverage on that still from 0.25 to 0.93 and the leftover blue from 1.04 trays
to 0.18.

**Covered trays are beyond both methods.** On a production still of about ten trays under clear
propagator lids, the blue is hidden, no tray tag is read, and some trays run out of frame. A finds
4 outlines, one of them turned about 45 degrees to the table, and C returns the same 4 because it
has no tag to anchor on. The rig reports those 4 as trays with only "no tag" against them. On a
still like this the honest answer is that the trays are covered and not measured, and an outline
turned about 45 degrees to the table and to every other tray is not a tray. Neither check exists
(Aaron, 2026-11-27).

### 56.7 The same stills split by which tag the trays carried (2026-11-27, after 56.6)

56.6 scored all 59 stills together, and that understates C. Looking at the sheets, Aaron picked
out an October still where C was far worse than A: eighteen trays against A's twelve, overlapping
and turned at angles. That still is not a hard scene. It is the **20 mm edge tag** layout of 12 to
19 October, where a tag was stuck on the rim of a tray instead of lying in a corner cell. C places
a tray by stepping a fixed distance from the tag's corner cell, so with an edge tag the step is
simply wrong and every tag throws out a tray. Section 20.1 recorded the same failure for every
tag-led method on these stills. Those tags were replaced by the roughly 40 mm cell A1 tags on
2026-10-19 (Aaron, CLAUDE.md), so the layout no longer occurs.

Splitting the 59 stills on that date:

| Stills | Count | A trays | C trays | Extra | C = A on | Mean nudge |
|---|---|---|---|---|---|---|
| Before 2026-10-20, 20 mm edge tags, obsolete | 20 | 240 | 290 | +50 | 6 of 20 | 23 mm |
| 2026-10-20 onward, cell A1 tags, as used now | 39 | 293 | 316 | +23 | 28 of 39 | 11 mm |

The mean nudge tells the same story: on the obsolete stills C moves each tray 23 mm, against its
25 mm limit, because there is nothing for it to settle on; on current stills it moves 11 mm.

*With the 0.40 rim-coverage floor of 56.6, on the 39 current stills only:*

| Floor | Extra trays over A | C > A | C < A | C = A |
|---|---|---|---|---|
| none | +23 | 7 | 4 | 28 |
| **0.40** | **0** | **4** | **4** | **31** |
| 0.50 | -15 | 3 | 14 | 22 |

At 0.40 the net extra trays fall to zero and C matches A on 31 of 39 stills. Of the 8 that differ,
**4 are the off-grid layout where A is wrong and C is right**, and 4 have one extra tray each.

**What this does and does not show.** It does not show C is correct. A is not truth: on the four
off-grid stills A is the method known to be wrong. For the four stills where C has one tray more
than A, nobody has yet looked at which is right. The floor was also read off this same set, so it
is fitted to it. What the split does show is that C's bad behaviour in 56.6 was concentrated in a
tag layout the rig stopped using in October, and that on the layouts in use now C and A agree on
four stills in five.

**A remains better than C on the obsolete stills, and on covered trays**, where C has nothing to
anchor on and falls back to A anyway.

### 56.8 A tray placed in the gangway, and why no rim score rejects it (2026-11-27)

Aaron found the case on the still of 2026-11-09 (old production, current cell A1 tags, grown
plants): the app finds 10 trays, C finds 11, and C's extra one sits in the empty gangway between
the two rows of trays, on bare table. The tray it was placed from is found correctly in the same
run, from the blue, so C reports the same physical tray twice: once in the right place with no
name, and once in the gangway carrying the tag's ID.

*Cause.* A tray tag lies in a corner cell, and stepping from it to the tray's centre has two
readings 350 mm apart (56.6). C chooses between them by which outline covers more blue. In the
gangway the wrong reading's rim band clips the real tray above it and the real tray below it, so
it picks up blue on two of its four sides and wins the vote.

*Does a floor reject it?* No, by either rule. Measured on that still:

| Tray | Whole rim loop | Worst side | Second worst side |
|---|---|---|---|
| The gangway tray | 0.662 | 0.453 | 0.460 |
| Genuine trays, range | 0.362 to 0.867 | 0.155 to 0.624 | 0.157 to 0.815 |

The gangway tray scores **above** the 0.40 floor of 56.6 on the whole loop, and its worst side,
0.453, is higher than the worst side of several genuine trays, the lowest of which is 0.211 (a
tray partly under a calibration sheet). Taking the worst of the four sides instead of the loop as
a whole, which was tried because a tray ought to have blue on all four sides, does not separate
them: the two distributions overlap.

**So rim coverage cannot tell a tray from a well-placed guess.** The quantity that was meant to
make C self-checking does not do it, and no threshold read off this still would. This is the
second case Aaron picked out of the sheets where the app's method is the better of the two, after
the trays under clear lids (56.6).

*Standing.* C fixes the fault of section 55 on the four stills that have it, and on 31 of 39
current stills it agrees with the app. Against that it places trays that are not there, by a
mechanism no measurement in this test rejects. Condition 3 of 56.4 is not met and no fix for it
has been found. **C is not adopted, and no further version of it should be built until there is a
measurement that separates a real tray from a well-placed guess.**

### 56.9 Method D: the app everywhere, tags re-cutting only a block short of tags (2026-11-27)

56.8 closed the line of work where tags place every tray: no measurement separated a real tray
from a well-placed guess, so the method made trays that were not there. D takes the opposite
shape, and it follows from what 56.6 to 56.8 measured.

*The method.* The app runs unchanged. Only a block of touching trays whose grid cut returned more
outlines than the tags read in it -- the signal already shipped as the warning "fewer tags than
trays" (#579) -- is re-cut, by placing one tray per tag inside that block. **Every tray so placed
must have its centre inside that block's own blue**, with 40 mm of slack for a tray at the edge of
the block. Blue in the block that no placed tray covers keeps the app's outline. Everything
outside such a block is the app's own answer, untouched.

That constraint is what rules out the two faults Aaron found in the sheets. The gangway between
two rows of trays is not part of a blue block, so a tray cannot be placed there (56.8). A tag that
is not on a tray is not inside a suspect block, so it places nothing (the still of 2026-11-26 with
23 tray tags).

*Result, on the 69 stills of 56.2 plus the 10 calibration and validation stills of 56.7.*

| Measure | Value |
|---|---|
| Stills where D's tray count equals the app's | **63 of 69** |
| Stills where D re-cut any block at all | 11 |
| Stills where D differs from the app | 6 |
| Of those, the off-grid layout of section 55 | 4, each 12 outlines down to 11, one per tray |
| Of those, 15 October stills with the obsolete 20 mm edge tags | 2 |

On every still taken with the cell A1 tags in use now, D differs from the app **only** on the four
that carry the fault it exists to fix.

*Truth by inspection (Aaron, 2026-11-27).* Ten sheets covering the off-grid layout, grown plants,
pots, empty trays, trays under clear lids, a still with 23 tray tags, production validation,
archive calibration and validation, and a development still with two untagged trays. His verdict:
"The before and after were similar for most and the edge cases were all better on the after with
the exception of" the still of trays under clear lids, which he called "a legitimately hard one to
deal with".

*The one still he excepted is unchanged by D.* Trays under clear propagator lids: the blue is
hidden, no tray tag is read, so no block is suspect and D returns the app's own four outlines, one
of them turned about 45 degrees to the table where there are about ten trays. That is the
pre-existing limit recorded in 56.6, not something D introduces, and it is still open.

*Decision in D, not a measurement.* The 40 mm of slack on the block hull, which lets a tray at the
edge of a block reach past the blue of its neighbours.

*A decision that belongs to C, recorded here because it was measured.* C hands the blue its placed
trays do not cover back to the app's finder, and blanking only the outline leaves each tray's own
rim behind as a strip; two such strips either side of a gangway merge into a tray that is not
there. On the validation still of 2026-10-27, blanking 5 mm beyond each tray removed that false
tray and changed nothing on the other calibration and validation stills. D does not hand anything
back to the finder, so it does not need this.

*Figures.* `docs/figures/56/off-grid-tray-before-after.jpg`: production photo 319, the app's
twelve outlines above and D's eleven below, outlines in yellow and numbered; the tray at the left
is the one the app splits. `docs/figures/56/trays-under-lids-before-after.jpg`: the still Aaron
excepted, where D returns the app's own four outlines for about ten trays under clear lids. Both
made by `experiments/577-tray-from-tags/draw_method_d.py` on 2026-11-27 and scaled to 1400 px
wide. (`draw.py` beside it draws method C, which was not adopted; the figures show D, which was.)

![Photo 319, the app's outlines above and method D's below](figures/56/off-grid-tray-before-after.jpg)

![Trays under clear lids, unchanged by method D](figures/56/trays-under-lids-before-after.jpg)

### 56.10 What was built into the app, measured again (2026-11-27)

`tray_placement.recut_short_blocks` is D with four changes made after a review of the branch, and
it was measured again on the same 69 stills rather than assumed to behave as D did. The changes:
a re-cut tray keeps "partly outside the photo" when it reaches the frame (D dropped it, so a tray
half out of the picture had its area reported as if it were whole); two placed trays may not
overlap by more than `MAX_OVERLAP`, as the grid cut already required, so a spare tag lying on a
tray cannot put the same plants on two trays; which outline a tag belongs to is taken from one
rule shared with `name_trays`, so a block cannot be warned without being re-cut; and the nudge may
leave a tray where its tag put it, which D's search could not.

*Result, scored as 56.3, split on the date the 20 mm edge tags were replaced.*

| Stills | Count | Same tray count as the app | Every app outline reproduced | Differ |
|---|---|---|---|---|
| 2026-10-20 onward, cell A1 tags as used now | 49 | 45 | 45 | **4** |
| Before 2026-10-20, 20 mm edge tags, obsolete | 20 | 20 | 13 | 7 |

On the stills using today's tags the app's answer is reproduced exactly on 45 of 49, and the four
that differ are the off-grid layout: 12 outlines become 11, ten of the app's twelve are kept and
the two that split a tray are replaced by one tray on it. This is better than D, which left 6
stills differing: the overlap guard removed two of them.

**On the obsolete edge-tag stills the tray count never changes but the outlines move**, on 7 of
20, down to 5 of 12 reproduced on the worst. Those tags did not lie in a corner cell, so a tray
placed from one lands wrongly; the block hull keeps it inside the trays' own blue, which is why
the count holds. Neither rig has used that layout since 2026-10-19 and no experiment running now
carries it, but **re-reading a still from before that date would move its trays**. Nothing here
measures which of the two is nearer the truth on those stills; section 20.1 found the tag-led
methods wrong on them and the blue finder right, so the app's own outlines should be preferred
there.

Six stills, all of that obsolete set, gain one more "partly outside the photo" than the app gives.
A tray is never left without the mark where the app set it.

*Where the raw data is.* Scripts in `experiments/577-tray-from-tags/`: `methods.py` holds B, C and
D, `compare.py` scores A, B and C on one still, `run_method_d.py` scores D, and `draw.py` makes the
before-and-after sheet. Each takes a folder of copied stills, so the numbers above can be produced
again from a copy of the same photographs; the photographs themselves are not in the repository
and the per-still output (`cmp.jsonl`, `d.jsonl`) is not either. The sheets Aaron inspected were
served from a scratch folder that is not kept; the two that carry the result are in
`docs/figures/56/`.

## 57. Cell crop export: is the tag-derived cell grid good enough to centre a crop on? (issue #586, written 2026-11-30, after the measurement)

**Label: development check.** The cell crop export (#586) crops each cell of a tray from one
photo, centred where `tray_placement.place_cells` says the cell is. That placement comes from the
tray's outline and tag, with a pitch recorded in `reference/trays.md` as derived, not measured. The
question was whether to centre the crop there, or on the centroid of the cell's own plant mask
instead, and whether the placement drifts across the tray, which would need a pitch correction.

*Data.* Two trays of real plants, read only, nothing moved to take them.

- **4 x 5.** Development (`npec-rig-01`), experiment 18 ("497-dark-pots"), the capture at
  2026-11-18 13:00:53 UTC, trays 1 to 7 (4 present with a plant: tags 4, 5, 6, 7), saved readings
  JSON copied beside the photo. 62 cells hold at least 200 mm² of plant.
- **2 x 2.** The T7 archive drive (`rig01-archive-card`, `CLAUDE.md`'s *Parallel work*), read with
  `debugfs`, nothing mounted: `/home/pi/npec-rig-01-archive-2026-11-12/var-lib-npec-rig/rig.db`,
  13049 captures, tray tags 76 to 87 (the only 2 x 2 trays found on any rig's database; development,
  production and this archive all otherwise hold only 4 x 5 tags 1 to 75). The capture at
  2026-11-06 10:49:45 UTC, 9 trays. Four of them (tags 76, 77, 78, 80) still hold small plants; the
  rest hold mature potatoes sprawling past their own cell.

*Method.* For every cell holding at least 200 mm² of plant, `experiments/586-cell-crops/grid_check.py`
reads the cell's geometric centre (`place_cells`, via the tag and the grid) and the centroid of its
stored plant mask, both mapped into the tray's own upright frame, and reports the offset between
them in millimetres, plus how that offset changes with column and row index (a real pitch error
would grow with distance from the tag).

*Result (2026-11-29).*

| | 4 x 5 (62 cells) | 2 x 2, small plants only (13 cells) | 2 x 2, all nine trays (29 cells) |
|---|---|---|---|
| Offset, cell centre to plant centroid: median | 5.8 mm | 12.8 mm | 28.9 mm |
| mean | 6.5 mm | 14.5 mm | 38.0 mm |
| worst | 18.9 mm | 32.4 mm | 121.9 mm |
| Fixed shift of the whole grid | -2.4 mm across, -0.8 mm down | -8.3 mm across, -1.8 mm down | -7.8 mm across, +13.4 mm down |
| Drift per column step | +0.39 mm (0.56% of the 69.7 mm pitch) | +8.74 mm (6.33% of the 138 mm pitch) | +13.55 mm (9.82%) |
| Drift per row step | +0.06 mm (0.09% of the pitch) | -7.58 mm (-4.61% of the 164.5 mm pitch) | -6.24 mm (-3.79%) |
| Cell opening, for scale | 59.5 mm | 108.93 mm | 108.93 mm |

The grid does not drift with distance from the tag on either tray type once plants are small
enough for a centroid to mean anything: the 2 x 2 column/row drift at 13 cells (6.33%, -4.61%) is
larger than the 4 x 5 figure but still a small fraction of the pitch, and a fixed grid is the
explanation it needs: the same `place_cells` code with a different, less well-exercised grid
(`CELL_GRIDS["2x2"]`), not a growing error. The nine-tray 2 x 2 figures (28.9 mm median, up to
121.9 mm) come from mature potatoes that have grown past their own cell onto a neighbour's, which
moves the plant's centroid, not the cell's geometric one: a poor check of the grid, not a sign it
is wrong.

**Limits of the evidence.** One capture of each tray type. The 2 x 2 figures rest on four trays
with a handful of cells each; no 2 x 2 tray has ever carried a plant through to maturity on any
rig this log has a record of, so whether the grid keeps this accuracy under a sprawling 2 x 2
plant is not tested. A centroid is itself an imperfect reference: a plant growing off-centre in
its own pot, which both figures above show plainly (section 56 and the pictures below), is exactly
what a centroid-only crop would have cut off, which is why this measurement went the other way and
checked the geometry instead.

**What was done (2026-11-29, Aaron).** The cell crop export centres on the cell's own geometric
placement, never the plant mask's centroid: the mask can be wrong (a dark pot read as empty, or a
neighbour's leaves spilling over the cell line) in a way the tag and the grid are not, and this
measurement found no drift large enough to need a pitch correction on either tray type. The crop
window is 89 mm on a 4 x 5 tray and 163 mm on a 2 x 2 one, one and a half cell openings each,
Aaron's choice from the pictures below rather than a figure derived from this table: a decision,
not a measurement.

*Figures.* `docs/figures/57/4x5-offsets.jpg`: trays 1 to 7, the white cross at each cell's
geometric centre, the red dot at its mask centroid, the yellow line the offset between them.
`docs/figures/57/2x2-offsets.jpg`: the same, for all nine 2 x 2 trays of the archived capture,
showing the mature potatoes' centroids pulled well outside their own cell. Both made by
`experiments/586-cell-crops/grid_check.py` against the data above, scaled down and saved as JPEG
quality 85 for this section on 2026-11-30.

![Trays 1 to 7, cell centre against plant centroid](figures/57/4x5-offsets.jpg)

![Nine 2 x 2 trays, cell centre against plant centroid](figures/57/2x2-offsets.jpg)

## 58. Cell crop export: how long does cropping one photo's cells take? (issue #586, written 2026-11-30, after the measurement)

**Label: development check.** Whether `cell_crops.build` can run synchronously inside a web
request, as the Cell crops tab does, rather than as a background job polled for progress the way
the time lapse video and the experiment export are, both of which read an open-ended range of
photos.

*Data.* The controller (`testpi-02`), not a rig: an x86 box, not the Pi the app runs on in
production. One photo, a full-size 9152 x 6944 JPEG, 5 trays, 100 cells, the default 89 mm crop
window, the original photo included in the zip.

*Method.* `/usr/bin/time -v` around one call to `cell_crops.build`.

*Result (2026-11-29).* 0.96 s wall clock, 2.50 s user + 1.86 s system CPU time (453% of one core:
the box's multiple cores, not a measure of work the Pi would do in parallel), 430 MB peak memory.

**Limits of the evidence.** One run, one photo, on hardware faster than any rig. Not timed on a
rig, where `images.py`'s own measured figures put a full 64 MP decode at about 0.6 s and 15 similar
full-size reads under the "One photo per 60 s" budget comfortably; cropping adds perspective warps
and JPEG encodes per cell, not another full decode, so the Pi figure is expected to be closer to a
few seconds than to the 60 s budget, but this is an expectation, not a measurement.

**What was done (2026-11-29, Aaron, from this figure).** `cell_crops.build` runs synchronously
inside the `POST /api/data/cell-crops` request: no job id, no polling screen. Confirmed on
`npec-rig-01` (the development rig) by trying the Cell crops tab for real, not only measured here.

## 59. Production camera fault of 2026-11-30: what happened, and whether the readings after it moved (issue #600, written 2026-12-01, after the evidence was read)

**Label: development check.** A record of one camera fault on production (`d6-daylight`) and a
comparison of the photos taken before and after it. It is not a validation: it adds no area band
and changes none.

*Data.* Read only, from the controller, on 2026-12-01: production's `rig.db` (tables
`camera_events`, `capture`, the tray and cell readings, `app_start`, opened read only), the
thermal log `/var/log/npec-thermal.csv` on the Pi, the git reflog of `~/npec_camera_rig` there,
and `GET /camera/health`. Experiment 2, a photo every 300 s (1460 slots). Nothing was written,
no photo was taken and no service was restarted. The app's own log for 2026-11-30 could not be
read: the systemd journal on production is kept in memory only (`/var/log/journal` is empty), and
the Pi rebooted at 2026-12-01 02:36 UTC (txoof/ansible-npec#21 asks for a persistent journal).

*What happened (UTC, 2026-11-30; lights off about 00:30 to 08:00).*

| Time | Event | Source |
|---|---|---|
| about 05:00 | The Pi booted (thermal log gap 04:59:14 to 05:01:39). Cause not known | thermal log, `app_start` |
| 07:00:50 | Last photo before the fault | `capture` |
| about 07:02:46 | One CPU core goes to 100% (load 0.14 to 1.0), 3.5 min before the capture below | thermal log |
| 07:06:17 | `capture_full_res did not finish within 30 s` (fault id 3, app version 4a43efe, uptime 7539 s, lens locked at 6.0). The app could not end the camera program | `camera_events` |
| 07:06 to 07:42 | 34 rows `cannot_end`, one every 65 s, `reboot_needed` 1. The CPU temperature is 83 to 84.5 C with the soft temperature limit active | `camera_events`, thermal log |
| 07:43:07 | CPU load drops | thermal log |
| 07:43:09 | The camera program restarts without anyone touching it (`restarted`, `recovery_s` 2211.5, same boot) | `camera_events` |
| 07:45:50, 07:50:50 | Photos 1108 and 1109 are taken; both dark, flagged as inside the camera fault window | `capture` |
| about 07:51 to 07:53 | The Pi reboots (thermal gap 07:51:13 to 07:53:28). Aaron did not do it (2026-12-01). Cause not known | thermal log, `app_start` |
| 09:21:12 | Promotion of #598 to production (reflog), app start 09:21:14 | reflog, `app_start` |

Fault 1 (2026-11-25 09:48:05, version 9498c0f) was a different case: the camera program ended
during `capture_array`, no photo was in progress and no experiment was running. The row
numbered 2 is its `restarted` row, 0.45 s later. Nothing else has failed in experiment 2:
1452 of 1460 slots were taken.

*Photos lost.* 8, slots 1068 to 1075 (due 07:05:47 to 07:40:47). The first carries "the camera
stopped responding ... and is being restarted"; the other 7 carry "its program could not be
ended, so the camera cannot be reopened. The Pi needs a restart." The second text was wrong
for this fault: the camera came back by itself after 36 min 52 s (issue #628 corrects the wording).
All 8 slots lay in the dark, before the lights came on at about 08:00, so no photo of the plants
was lost.

*Which part of the code this was.* The call that did not finish is the case the camera program
watchdog was built for (#51, section 8, *Camera-fault window*). The recovery used was its second
path, not the first: the program could not be ended, so the app retried every 65 s until it
could. A third case, in which the camera program answers a call with an error instead of hanging,
raises no fault row and starts no restart. It was not seen here and is not covered by anything
tested.

*Did the readings move?* Lit photos only, no exclusion, all trays. The first row is the
reference (the previous days at the same hours); the two bold rows are the only photos taken
after the fault.

| Window (UTC) | n | Corner tag side, px (mean ± sd) | Tray tag side, px (median) | Corner tag centre x / y, px | Grown area, all trays, mm² | Photo to photo step, sd |
|---|---|---|---|---|---|---|
| 28 Nov 22:00 to 24:00 | 24 | 239.12 ± 0.05 | 194.49 | 4532.72 / 3502.38 | 2195 | 2.7% |
| 29 Nov 08:35 to 09:15 | 9 | 239.12 ± 0.05 | 194.50 | 4532.75 / 3502.60 | 2484 | 2.6% |
| 29 Nov 09:25 to 10:10 | 9 | 239.17 ± 0.04 | 194.56 | 4532.71 / 3503.08 | 2725 | 1.6% |
| 29 Nov 22:00 to 24:00, before the fault | 24 | 239.20 ± 0.04 | 194.60 | 4532.68 / 3502.61 | 2467 | 2.3% |
| **30 Nov 08:35 to 09:15, after the fault and the reboot** | 9 | 239.30 ± 0.04 | 194.71 | 4532.08 / 3501.10 | 2478 | 2.2% |
| **30 Nov 09:25 to 10:10, after the 09:21 restart** | 5 | 239.28 ± 0.07 | 194.64 | 4531.85 / 3501.52 | 2854 | 3.7% |

- Lens position 6.0 and the lock at 6.0 on every photo. Exposure and gain follow the lights the
  same way on both days (5300 then 5144 µs on 29 Nov, 5144 then 5092 µs on 30 Nov, gain 1.0).
- Tag side: about 0.1 px larger than the evening before (+0.04% in length, about +0.08% in
  area). The means of the earlier windows already differ from each other by 0.08 px, so this is
  not distinguishable from the day to day variation.
- Corner tag centres moved about 0.6 px in x and 1.5 px in y (about 0.2 mm) from 08:45 on, and
  stayed there after the 09:21 restart. A shift of the picture does not change an area.
- Grown area per photo on the morning of 30 Nov matches the morning of 29 Nov photo for photo
  (08:35: 2389 against 2348; 09:15: 2695 against 2715 mm²), within the 2 to 3% photo to photo
  noise. The rise between the two morning windows, +6 to +16% per tray, happens on both days.
- Fixed area (green threshold) rose from 1323 to 1725 mm², almost all of it trays 6 and 7; the
  other 9 trays changed by between -12 and +2 mm². Trays were out and moved from 10:15 to 12:30,
  so the afternoon cannot be compared. Trays 6 and 27 read oddly in the visit window 09:20 to
  09:45.

**Result.** No step larger than the photo to photo noise is seen after the fault, the reboot or
the 09:21 restart. The shift after a cold start recorded earlier (-1.73 points of area right after
a power cut, section 8) is not seen.

**Limits of the evidence.**
- One fault, one morning, one rig. It does not show that a fault never shifts readings.
- No lit photo exists between the fault and the two reboots, so their separate effects cannot be
  told apart. The first lit photo was taken about 68 min after the 07:52 reboot, longer than the
  60 minute windows (decisions, not measurements, section 8) the app flags. An effect that wore
  off before then would not show.
- Sharpness was not measured (no pixels were decoded). A fault on 2026-10-06 left the central
  trays about half as sharp at the same reported lens position (section 8.1, run 3g), which
  tag size and area would not show.
- The two photos after the camera came back (07:45, 07:50) are dark and found no trays. They
  are unusable because of the dark, not because of the fault.
- The cause of the hang is not known. The CPU core was busy 3.5 min before the call, the
  temperature was 83 to 84.5 C from 07:09 and the load fell 2 s before the camera came back;
  the temperature before 07:02 was not read for this record. These happen together; which came
  first is not shown, and a cause is not claimed.
- The cause of the three Pi reboots (about 05:00 and 07:51 on 30 Nov, 02:36 on 1 Dec, the last
  with an unclean shutdown: NUL bytes in the thermal log, `EXT4 orphan cleanup`) is not known.
  The app log that might say is gone.

**What was decided (Aaron, 2026-12-01).** No flag or retry change, because the data shows no shift
and the evidence gate for one is not met. The wrong "Pi needs a restart" text is corrected in
issue #628. The persistent journal is txoof/ansible-npec#21. `docs/measurement-trust.md` is not
changed: one fault in the dark does not add to or weaken a step of the case.

*Where the raw data is.* Production: `/var/lib/npec-rig/rig.db` (`camera_events` rows 1 to 38,
failed schedule slots 1068 to 1075, photos 1107 to 1109 around the fault),
`/var/log/npec-thermal.csv`, `~/npec_camera_rig/.git` reflog.

## 60. Production CPU temperature, 25 Nov to 3 Dec 2026: the hot and busy stretches (issue #600, ansible-npec#17, written 2026-12-03, after the evidence was read)

**Label: development check.** A record of every stretch on production (`d6-daylight`, a Pi 5 with
no fan) in which the CPU was hot, busy or throttled, and what the rig was doing at the time. It
adds no area band and changes none. It is the evidence that txoof/ansible-npec#17 (fanless check)
asks for.

*Data.* Read only, on 2026-12-03, from `/var/log/npec-thermal.csv` on production: one sample a
minute of the CPU temperature, `vcgencmd get_throttled`, the CPU clock and the 1 minute load.
11,056 samples from 2026-11-25 14:28:02 to 2026-12-03 08:58:34 UTC, no malformed line after the
NUL padding left by the unclean reboot of 2026-12-01 was stripped. The causes come from
production's `rig.db` (`app_start`, `camera_events`, experiments, captures). All times below are
UTC; the Pi's own clock and the CSV are in CET (+1 h). Since 2026-12-01 21:28:49 UTC the same
reading is also in the journal (`journalctl -t npec-temp`, txoof/ansible-npec#21).

*Method.* A stretch is any sample with temperature of 76 C or more, load of 0.8 or more, a
throttle code other than 0x0, or a clock below 1500 MHz. The 76 C is a search filter chosen to
list every unusual sample, not a limit of the rig. Neighbouring samples are joined into one
stretch.

*Every day.*

| UTC date | Samples | Min / median / max, C | Max load | Throttle codes |
|---|---|---|---|---|
| 25 Nov (from 14:28) | 566 | 52.7 / 56.0 / 59.3 | 0.45 | 0x80000 |
| 26 Nov | 1426 | 50.5 / 57.1 / **83.4** | 0.70 | 0x80000, 0x80008 x4 |
| 27 Nov | 1424 | 51.0 / 59.3 / 75.2 | 0.66 | 0x80000 |
| 28 Nov | 1425 | 53.8 / 59.3 / 74.1 | 0.56 | 0x80000 |
| 29 Nov | 1425 | 53.8 / 58.7 / 75.2 | 0.71 | 0x80000 |
| 30 Nov | 1422 | 52.1 / 58.7 / **84.5** | 1.09 | 0x0, 0x80000, 0x80008 x2, 0xe0008 x31, 0xe0000 x9 |
| 1 Dec | 1422 | 52.7 / 58.7 / 75.7 | 0.66 | 0x0 |
| 2 Dec | 1417 | 52.1 / 58.2 / 74.1 | 0.67 | 0x0 |
| 3 Dec (to 08:58) | 529 | 53.2 / 57.1 / 72.5 | 0.45 | 0x0 |

*The stretches.*

| Stretch (UTC) | Longest | Max temperature, load | What the rig was doing |
|---|---|---|---|
| 26 Nov 13:04:33, 4 samples with 0x80008 | not read | 83.4 C, load 0.63 | Experiment 1 (named "I78 Milestone", 12:37:06 to 13:07:27): one photo a minute, 18 photos from 12:50 to 13:07, each with a capture analysis and a tray reading. No camera event. Experiment 2 began 14:05:47 |
| 30 Nov 05:29:02 to 05:31:02 | 2 min | 77.4 C, load 1.00, clock 2400 MHz | Nothing recorded. Photos at 05:25:50 and 05:30:50 normal. Aaron was not on the device (2026-12-03) |
| 30 Nov 06:39:32 to 06:40:33 | 1 min | 69.7 C, load 0.89 | Nothing recorded. Photos at 06:35:50 and 06:40:50 normal. Aaron was not on the device |
| 30 Nov 07:03:46 to 07:51:13 | 47 min | **84.5 C** at 07:22:03, load 1.09, clock down to 2146 MHz | The camera fault (section 59): `capture_full_res` over its limit at 07:06:17, 34 `cannot_end` rows, the camera back at 07:43:09, a Pi reboot at about 07:51. Codes 0xe0008 x31, 0xe0000 x9 |
| 30 Nov 09:21:41 | 1 sample | 77.4 C, load 1.01 | App start after the promotion of #598 (09:21:13) |
| 30 Nov 10:11:17 | 1 sample | 71.4 C, load 0.81 | Nothing recorded |

No sample after 30 Nov 10:12 meets any of the four conditions. No clock reading is below 1500 MHz
in the whole record (1500 is the idle setting). The sampling gaps are the three Pi reboots:
30 Nov 04:59:14 to 05:01:39, 30 Nov 07:51:13 to 07:53:28, 1 Dec 02:34:57 to 02:37:26.

**Result.**
- On seven of the nine days the maximum is 72.5 to 75.7 C, with a photo every 5 minutes
  and no throttling. The median is 56 to 59 C.
- Two days went higher: 26 Nov (83.4 C) at one photo a minute, and 30 Nov (84.5 C) during the
  camera fault.
- Short stretches at load near 1.0 (05:29, 09:21, 10:11 on 30 Nov) reached 71 to 77 C within one
  or two samples, so one busy core is enough to reach the 70s on this Pi without a fan. That fits
  the heat on 30 Nov following the busy core, not the reverse. It does not show why the core was
  busy.
- The sticky flag 0x80000 ("the soft temperature limit has occurred since boot", from the
  Raspberry Pi documentation of `get_throttled`, not checked on this Pi) was set on the first
  sample and stayed until the reboot at 05:00 on 30 Nov, so the limit was reached at least once
  before the record began.
- By the criteria written into ansible-npec#17 (a temperature past about 75 to 80 C, or a "now"
  throttle bit, or a clock below the top speed under load), two days meet them and seven do not.
  The decision on a fan is Aaron's and is not made here.

**Limits of the evidence.**
- One Pi, nine days, no fan, in a chamber whose own air temperature is not logged. The sensor is
  the CPU's, not the chamber's.
- A sample a minute reads a 1 minute average load, so a burst shorter than that can be missed.
- The cause of the busy core at 05:29, 06:39 and 07:03 on 30 Nov is not known. The 26 Nov peak
  coincides with a test, but whether the minute-by-minute pace, the tray readings or something else
  heated the Pi was not separated.
- The earlier peak that set the 0x80000 flag was not logged.
- The hand-installed logger `npec-thermal-log` is temporary (ansible-npec#17). The journal copy
  from #21 is the permanent one.

*Where the raw data is.* Production: `/var/log/npec-thermal.csv`, `rig.db` (`app_start`,
`camera_events`, experiments 1 and 2, captures), `journalctl -t npec-temp` from 2026-12-01 21:28:49.
