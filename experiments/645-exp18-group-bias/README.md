# Experiment 18: rig area by treatment group against hand outlines (#645)

Write-up: `docs/metrology-log.md` section 61. Method, written before the analysis ran: `method.md`.

| Path | What |
|---|---|
| `method.md` | The analysis method, unchanged since before the run |
| `code/roi.py` | Reads ImageJ ROI files and fills them to pixel counts |
| `code/run.py`, `code/stats.py` | Pilot, first pass: the #589 rig outlines joined to rig.db (fixed cutoff) |
| `code/pilot_grown.py` | Pilot: the same outlines against grow from leaf cores, the spread that set the sample size |
| `code/make_pkg.py`, `code/make_pkg2.py` | Cut the blind crops gb01-gb38 and gb39-gb56 from the 12 Nov rig photos |
| `code/analysis_run.py`, `code/analysis_run60.py` | The analysis on 42 plants, then on all 60 |
| `code/figure61.py` | Figure 61 of the log, from `results/results_60.csv` |
| `data/key.csv`, `data/key2.csv` | Blind name to group, tray, cell, capture and crop origin (seeds 18589, 185892) |
| `data/treatment.csv` | The researcher's layout file (`Exp_treatment_and_position.xlsx`) as CSV |
| `outlines/` | Aaron's returned outlines: ROI zips and ImageJ CSVs, batch 1 (38) and batch 2 (18) |
| `results/` | `pilot_results.csv`, `pilot_grown_results.csv`, `results_42.csv` and `stats_42.txt`, `results_60.csv` and `stats_60.txt` |

The scripts' paths point at the working folder `~/temp.nobackup/exp18-group-bias-work/` on
media-server, with rig.db at `~/temp.nobackup/444-reprocess-app/rig.db` (opened read only) and the
rig photos at `~/temp.nobackup/helios-411/rigphotos/`. The crops are not kept here; the make_pkg
scripts cut them again (they read `data/`, and write the crops next to themselves).
