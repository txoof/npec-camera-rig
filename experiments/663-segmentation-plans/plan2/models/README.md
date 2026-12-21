# The pixel forest model (plan 2 v1), frozen in log 64.13

`p2_v1_interim.joblib` is the trained pixel forest of `docs/metrology-log.md` 64.13 ("the frozen log 64.13
version"), and `../frozen_v1.json` holds its settings (threshold 0.4, smallest kept piece 0.5 mm², the
training sample counts). It is the model used for every pixel forest result in logs 64.13 to 64.16, 65 and 66
(`experiments/668-iphonotype/rig_forest.py`). Since log 64.15 the forest keeps pieces of 4 mm² or more:
set that value in the script you run, not here.

| File | sha256 | Bytes |
|---|---|---|
| `models/p2_v1_interim.joblib` | `617fed41a2c7246725fea09ce172e45a69f0ab6d10cc42a87f10a609ee2330cd` | 8,339,877 |
| `frozen_v1.json` | `05b25aa2d125c64afd932c53e3676b781627c2e5caf5b0697c71244c5f80445d` | 188 |

Check before a run: `sha256sum models/p2_v1_interim.joblib ../frozen_v1.json` from this folder.

## Where it came from

It was made by `../fit_v1.py` on 2026-12-14 and kept only in `~/temp.nobackup/segmentation-plans/runs/plan2/`
on media-server, which was deleted on 2026-12-19 at about 21:27 UTC. These copies come from the controller,
`testpi-02:/home/pi/timing-665-4gb/bundle/plan2/`: the bundle built on 2026-12-17 for log 65.12's timing run.
That bundle's `SHA256SUMS` lists both hashes above. The model hash also equals `model_sha256` in
`experiments/d6-hybrid-repro/forest-d6/run.json` and the "617fed41..." quoted in logs 65.6 to 65.12. Restored
on 2026-12-20 (#713, metrology log 65.17).

The scripts read these files from `~/temp.nobackup/segmentation-plans/runs/plan2/` (`RUN` in
`final/methods_final.py`, `L.RUN` in `harness/loaders.py`). To run them, copy both files back there, keeping
the same layout:

```bash
runs=~/temp.nobackup/segmentation-plans/runs/plan2
mkdir -p "$runs/models"
cp models/p2_v1_interim.joblib "$runs/models/" && cp ../frozen_v1.json "$runs/"
```

The forest was saved with scikit-learn 1.10.0 and joblib 1.6.0 (log 65.8.1). Load it with the same versions.

## What was not rescued

These were only in the deleted folders. The models among them can be made again only by retraining:

- the out-of-fold fold models of `../../final/oof_p2v1.py`;
- the models retrained for log 64.14 (option 2, `runs/models/p2v1.joblib`);
- the training samples built by `../build_samples.py` and `../build_corr_samples.py` (made from the photos and
  the hand outlines, not hand-made themselves);
- every other run output under `segmentation-plans/runs/` that was not committed.

The hand outlines themselves were recovered from the disk on 2026-12-20 and are committed in `../../outlines/`
(#715, log 65.18): with log 61's and log 33's outlines, already committed, every hand label this model was
trained on is in the repo, so the training samples and the fold models can be rebuilt from them and the photos.
