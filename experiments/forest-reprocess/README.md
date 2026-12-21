# Forest reprocess: the pixel forest over experiment 18 and production experiment 2 (issue #720, metrology log 67)

Research only. Nothing in `src/` changes and nothing here is deployed (`.gitattributes` leaves `experiments/` out of
release archives). Method, results and limits are written up in `docs/metrology-log.md`, section 67. Figures are in
`docs/figures/67/`.

What it did: the frozen pixel forest (log 64.13, 65.17; model `experiments/663-segmentation-plans/plan2/models/p2_v1_interim.joblib`,
sha256 617fed41..., probability threshold 0.4, smallest kept piece 0.5 mm2 in the worker, `reprocess/frozen_v1.json`) was run over one photo
per 15 minutes of experiment 18 (2006 photos) and of experiment 2 on production, d6-daylight (1389 photos), on three
machines with GNU parallel. The cell areas were then grouped by treatment, plotted beside the app's grow from leaf cores,
and compared with Helios.

## Layout
- `reprocess/`: the scripts that made the photo lists and ran the forest. They ran from one folder, `$FOREST_ROOT` (default
  `/home/txoof/temp.nobackup/forest-reprocess` on media-server), laid out as follows (the repository keeps the files flat):
  `code/` holds `unit.py`, `cellrule.py`, `run_unit.sh`, `build_*.py`, `check_results.py`; `code/model/` holds `frozen_v1.json` (here in
  `reprocess/`) and `p2_v1_interim.joblib` (`experiments/663-segmentation-plans/plan2/models/`); `code/src/npec_rig/segmentation.py`,
  `code/plan1/common.py`, `code/plan2/p2method.py` and `code/plan2/features.py` are unmodified copies of the repository files at commit 175bd33;
  `run_slice.sh`, `queue.sh`, `start_queue.sh`, `status.sh`, `stop.sh` sit at the top, with `tools/parallel` (GNU parallel 20261122, not copied).
  The scripts are kept as they ran, with the paths made configurable (`FOREST_ROOT`, `EXP18_APP_DIR`). Not run again for this commit.
  - `build_manifest.py [d6]`: the photo list (rule: the first photo within 5 minutes after each UTC quarter hour).
  - `build_bundles.py IDS [d6]`: each photo's tray geometry from `rig.db` (read only) as `in/<id>.json`.
  - `make_d6_lists.py MANIFEST OUT`: the D6 id list and the file list `prod/d6_files.txt` that `copy_d6.sh` uses (experiment 18's
    `exp18_rest_ids.txt` is its lit, not excluded ids minus the 100 ids of `manifest/slice100_ids.txt`).
  - `copy_d6.sh`: copies the D6 photos from production, read only (sudo rsync as sender), checks sha256.
  - `run_slice.sh IDS NAME RESULTS IN`: the GNU parallel driver over three hosts; run it again to resume.
  - `check_results.py IDS RESULTS_DIR [in|in_d6]`: completeness against the bundles.
  - `stop.sh`: clean stop; removes photos a killed run left on the Pis (the fault of log 67.2).
- `analysis/`: `make_cell_tables.py`, `make_bias_inputs.py` (made the files in `data/` from the run), `growth.py` (growth curves),
  `bias.py` (against Helios), `common.py`, `method.md` (the method, written before any number was computed).
- `data/`:
  - `exp18_cells.csv.gz`, `d6_cells.csv.gz`: one row per photo and plant cell: photo id, capture time (UTC), tray, cell,
    forest mask pixels and area (mm2), the tray mask's sha256, the host that processed it, the app's grow area (mm2) for
    the same cell and `corner_outside` (1 when a cell corner lay outside the photo). Areas are rounded to 10 significant digits. Rows of trays whose scale was the placeholder 0.0408 mm2/px are recomputed from the app's grown scale or dropped (metrology log 67.3).
  - `run_info_*.json`: what repeats on every row of a run (model sha256, worker sha256, Python, scikit-learn, numpy versions)
    and photos per host.
  - `manifests/`: the photo lists (every 15-minute photo with its exclusion), and the ids processed.
  - `inputs/`: the small inputs of `bias.py` (Helios comparison of log 66, the D6 layout and the tag to Helios tray map).
  - `results/`: group series, per-plant table (`exp18_bias_input.csv`), bias tables (`bias_*.csv`, `bias_tables.md`) and `growth_log.txt`.
- Experiment 18's treatment sheet is `experiments/645-exp18-group-bias/data/treatment.csv` (not copied).

## Rerun the analysis
```
cd experiments/forest-reprocess
python -I analysis/growth.py     # growth curves, series and growth_log.txt
python -I analysis/bias.py       # forest and grow against Helios
```
Needs numpy, pandas, scipy and matplotlib. Output goes to `out/` (not committed; `FOREST_OUT` changes it,
`FOREST_DATA` changes where `data/` is read). Rerun on 2026-12-21 from these files: every table and series CSV equals the
original run; the two log lines about forest-only and grow-only rows were reworded because the tables now carry both areas.

## Where the raw photos are
Not in the repository. Experiment 18's photos: the 444 reprocess copy of experiment 18 on media-server and the T7 backup.
Experiment 2's photos: production `d6-daylight:/var/lib/npec-rig/rig/`, and a verified copy (17 GB) on media-server in
`forest-reprocess/prod/photos`. Per-photo results (one CSV per photo, 3395 files) are on media-server in
`forest-reprocess/results/`; the combined tables in `data/` hold the same rows.
