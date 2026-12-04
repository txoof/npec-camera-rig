# Leaf dry weight against the rig's area (#411)

Write-up: `docs/metrology-log.md` section 35.22.

| Path | What |
|---|---|
| `data/DWs.xlsx` | The researcher's dry weights, trays 4 to 7, harvest of 23 Nov 2026 (received 2026-12-03) |
| `data/dws.csv` | The same as CSV (`code/xlsx_to_csv.py`) |
| `code/pair_dw.py` | Picks the last photo before the harvest, pairs each plant with its grow from leaf cores area, fits, groups, figure 35.22 |
| `code/pair_dw_check.py` | The same with other photo choices (run after pair_dw.py); its pairing B is set aside in 35.22 |
| `code/pair_dw_morning.py` | Each tray from its own last usable photo (run after pair_dw.py) |
| `code/join_table.py` | Dry weight beside the 6 and 12 Nov rig and Helios areas of `../round3-helios/all_plants.csv` |
| `results/` | `dw_area.csv`, `dw_stats.txt`, `dw_morning_check.txt`, `dw_table.csv` |

rig.db is read from `~/temp.nobackup/444-reprocess-app/rig.db` on media-server (read only).
