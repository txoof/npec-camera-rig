# Round 3: plant area against a Helios scan (issue #411)

Method and results: `docs/metrology-log.md` section 35. Read that first. This folder holds the
scripts and the small outputs; the photographs are too large for the repository and their
locations are given below.

**Label: reference comparison.** Helios is a second instrument, not a known answer
(metrology log 35). The known answer is a person's outline on each photo.

## Order of work (metrology log 35, *Order*)

1. the scan — done, 6 and 12 November 2026;
2. the plants are chosen and two crops made per plant — **this folder, done**;
3. a person outlines each crop in ImageJ from nothing, before seeing any mask, area or ratio;
4. the comparison is run only after the outlines are saved.

Step 3 has not been done. **Nothing in this folder shows a mask, an area or a ratio**, on
purpose: an outline drawn after seeing one is pulled toward it.

## Where the raw data is

| What | Where |
|---|---|
| Helios export | `wout_potato_RGB2_4.7z`, from the lab, 26 November 2026. 14 scans: 7 trays on each of 2 dates, each as `_Original` and `_FishEyeCorrected`, 4112 x 3006 px PNG. Not in the repository |
| Rig photos and `rig.db` | the old production Pi `ac-testing`, recovered with `ddrescue` to `ac-testing-rootfs.img` on the `NPEC_DATA` drive. Read with `debugfs`, never mounted and never written |
| The 20 crops for the outlines | `crops/manifest.json` here names every one; the images themselves are on the scratch viewer, `411-helios/crops/` |

## The scripts

Each takes its inputs as arguments and writes next to them. They need `opencv`, `numpy` and
Python's `sqlite3`; they import nothing from `src/npec_rig/`.

| Script | What it does |
|---|---|
| `detect_tag.py` | lists the AprilTags in any photo, with each tag's side in pixels. Used to match the Helios tray numbers to the rig's tray tags |
| `pair.py` | for each scan, the rig photo it pairs with: the last lit, not excluded photo before the tray's tag stops being seen. Writes `pairs.json` |
| `cellframe.py` | each cell's centre in its tray tag's own frame, measured from a rig photo. Gives the cell spacing in tag sides |
| `helios_grid.py` | places the 4 x 5 cell grid on a Helios tray photo from its tag, and draws it for checking |
| `make_crops.py` | the crop pairs for the outlines, one from each camera per plant, with `crops/manifest.json` |
| `blind.py` | gives every crop a blind name in a recorded shuffled order and writes `crops/blind_key.csv` |
| `compare.py` | step 4: the outlines against each other and against the rig's two segmenters |
| `spread.py` | the rig's own area for each cell over the 30 minutes before its paired photo |
| `summary.py` | the headline numbers, with the known-area square kept separate |
| `overlay.py` | draws each saved outline back on its crop, for the figures, turning the Helios panel a quarter turn so the two lie the same way up |
| `plot_areas.py` | the figure of Helios area against rig area, and the same points as a ratio |
| `view_angles.py` | how far each tray's cell grid is turned in one camera against the other |
| `bracket.py` | the two rig photos that bracket each Helios scan, before the tray leaves and after it returns |
| `camera_compare.py` | the rig's own segmenters, unchanged, over both cameras (metrology log 35.3). Its declared ratios are **not** reported: see the 35.3 results |
| `white_balance.py` | puts a Helios picture on the rig's colour response, fitted on the tag's black and the mat. Tried and found not to work (35.3 results) |
| `exg_probe.py`, `exg_after_wb.py` | the excess green of leaf against mat in each camera, from the hand outlines, before and after that colour fit |
| `mask_look.py`, `fig_transfer.py`, `colour_probe.py` | what each method marks on each camera, and the tag and mat colours behind it |
| `diagnose.py` | checks the cell mapping between the cameras: the green pattern over a tray's 19 cells, under all four ways the grid can sit on the tag, beside the rotation `helios_grid.py` actually chose |
| `find_square.py`, `show_7c3.py` | locate the known-area square and show cell C3 of tray 7 from both cameras |

## The handoff for the outlines (step 3)

`handoff/README.md` is what goes to the person doing the outlining: what counts as plant, the zoom
for each camera, and the output to send back. With the 20 images it is `npec-411-outlines.zip` on
the scratch viewer, under `411-helios/`.

The crops are named `plant01.png` to `plant20.png` in a shuffled order (`blind.py`, seed 411), with
the two crops of one plant at least five places apart, so the person cannot tell which crops are
pairs. **`crops/blind_key.csv` holds the mapping. Do not open it until the outlines are saved**; it
is in the repository so the comparison can be checked afterwards, not so it can be read before.

## Running them

```bash
python detect_tag.py <photo> [<photo> ...]
python pair.py rig.db > pairs.json
python cellframe.py rig.db <rig photo> <capture id> cellframe.json
python helios_grid.py <helios photo> grid.json check.png
python make_crops.py rig.db <helios folder> <rig photo folder> crops/
```

## The 35.3 run: why its numbers are not reported

`camera_compare.csv` holds all 2,394 rows and is kept, but the ratios section 35.3 declared are
not given. The rig's segmenters do not transfer to a Helios picture: on one, the blue mat is
greener than the leaves by excess green, so the fixed cutoff marks the whole mat and grow from
leaf cores marks almost nothing, and no re-tuned cutoff lies in between. Putting the Helios
pictures on the rig's colour makes it worse. The evidence is in the 35.3 results; the next step is
the mirror run, the researcher's method on the rig's photos, issue #589.

The rig side of that run does reproduce the app exactly (495 of 495 cells for the fixed cutoff),
which is how the fault was placed on the Helios side. One trap found doing it: the app takes a
photo's scale from the **rebuilt twin** of its calibration, not the one named on the photo
(`calibration_store.twin_of`, #286); using the named one makes every rig area 2.8% large.

## What is still open

- The rim-to-tag-face depth, so the height difference between the tag and the leaves can be
  turned into a figure (Aaron is measuring it).
- The leaf dry weight from the researcher, and whether a known dry weight to area conversion
  exists (issue #411).
- Plant height. This export holds no point cloud and none will come: Helios's height scan runs
  parallel to the soil and these plants stand too low over the tray to be scanned meaningfully
  (Aaron, from the lab, 2026-11-29). Section 35 was written expecting one. A height for these
  plants needs a different instrument.
