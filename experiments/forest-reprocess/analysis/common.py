"""Shared loaders and helpers for the forest analysis (method.md in the parent folder)."""
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent                         # experiments/forest-reprocess
REPO = EXP.parents[1]
DATA = Path(os.environ.get("FOREST_DATA", EXP / "data"))
OUT = Path(os.environ.get("FOREST_OUT", EXP / "out"))     # figures and tables are written here (not committed)
W, H = 9152, 6944
sys.path.insert(0, str(REPO / "experiments/663-segmentation-plans/harness"))
import names as N  # noqa: E402  (plain method names and colours)

GROW_NAME = N.name("grow")      # Grow from leaf cores (app's current method)
FOREST_NAME = N.name("p2v1")    # Pixel forest
C_GROW, C_FOREST = N.color("grow"), N.color("p2v1")

# one colour per soil group, from 63.1
SOILS = ["+C", "-C", "Fl43", "Fl55", "Gld12", "Ze96"]
SOIL_COL = dict(zip(SOILS, ["#2a7bde", "#e8702a", "#00a884", "#e6a800", "#e377a8", "#0a8a0a"]))
SOIL_LS = dict(zip(SOILS, ["-", "--", ":", "-.", (0, (5, 1, 1, 1, 1, 1)), (0, (1, 1))]))
SOIL_MK = dict(zip(SOILS, ["o", "s", "^", "D", "v", "P"]))
# D6 prefixes: FL43 / ZE96 take Fl43's / Ze96's colour (assumes the same soils), MC is new
D6_PREF = ["FL43", "MC", "ZE96"]
D6_COL = {"FL43": SOIL_COL["Fl43"], "MC": "#7b3fa0", "ZE96": SOIL_COL["Ze96"]}
D6_LS = {"FL43": ":", "MC": "-", "ZE96": (0, (1, 1))}
D6_MK = {"FL43": "^", "MC": "o", "ZE96": "P"}


def cells(exp):
    """The combined cell table of one experiment (make_cell_tables.py): forest and grow area, one row per photo and cell."""
    d = pd.read_csv(DATA / f"{exp}_cells.csv.gz")
    d["t"] = pd.to_datetime(d.taken_at_utc, format="ISO8601", utc=True)
    return d.rename(columns={"photo_id": "capture_id", "tray": "tray_id", "area_mm2": "forest_mm2"})


def series(cells, group_col, day_col, d0):
    """cells: one row per (cell id, photo) with value columns. Returns tidy series per value column."""
    raise NotImplementedError


def hourly(df, vcol, gcol, key, d0):
    """each cell within each UTC hour, then group mean / SD (ddof 1) / n across cells."""
    df = df.copy()
    df["hour"] = ((df.t - d0).dt.total_seconds() // 3600).astype(int)
    ch = df.groupby([gcol, *key, "hour"])[vcol].mean().reset_index()
    s = (ch.groupby([gcol, "hour"])[vcol]
         .agg(mean="mean", std=lambda v: v.std(ddof=1) if len(v) > 1 else np.nan, n="size").reset_index())
    s["day"] = (s.hour + 0.5) / 24
    s["time_utc"] = [(d0 + pd.Timedelta(hours=int(h))).strftime("%Y-%m-%d %H:%M") for h in s.hour]
    return s


# ---------------------------------------------------------------------------------------------------
def welch_table(df, gcol, vcol, labels):
    """log 61 statistics on ln r. df has gcol and vcol = r (positive)."""
    from scipy import stats
    df = df[df[vcol] > 0].copy()
    df["lr"] = np.log(df[vcol])
    groups = [g for g in labels if (df[gcol] == g).sum() > 1]
    k = len(groups)
    alpha = 0.05 / k
    arrs = [df.loc[df[gcol] == g, "lr"].values for g in groups]
    F, pF = stats.f_oneway(*arrs)
    H_, pH = stats.kruskal(*arrs)
    rows = []
    for g in groups:
        a = df.loc[df[gcol] == g, "lr"].values
        b = df.loc[df[gcol] != g, "lr"].values
        d = a.mean() - b.mean()
        va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
        se = np.sqrt(va + vb)
        dof = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
        tcrit = stats.t.ppf(1 - alpha / 2, dof)
        p = 2 * stats.t.sf(abs(d / se), dof)
        rows.append(dict(group=g, n=len(a), median_r=float(np.median(np.exp(a))), mean_r=float(np.exp(a).mean()),
                         pct_vs_others=100 * (np.exp(d) - 1), lo=100 * (np.exp(d - tcrit * se) - 1),
                         hi=100 * (np.exp(d + tcrit * se) - 1), welch_p=p, excludes0=bool(d - tcrit * se > 0 or d + tcrit * se < 0)))
    meta = dict(n=len(df), k=k, level=100 * (1 - alpha), F=F, pF=pF, H=H_, pH=pH,
                overall_median_r=float(np.median(df[vcol])))
    return pd.DataFrame(rows), meta


def boot_median_ci(x, level, nb=10000, seed=1):
    rng = np.random.default_rng(seed)
    x = np.asarray(x)
    m = np.median(rng.choice(x, size=(nb, len(x)), replace=True), axis=1)
    a = (100 - level) / 2
    return np.percentile(m, [a, 100 - a])
