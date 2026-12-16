Research scripts for issue #663: plant segmentation methods compared on hand outlines (plans of 2026-12-13).
Not deployed (`.gitattributes`); they may import `src/npec_rig/`, never the reverse.
The write-up, with every method, test set, result and label, is `docs/metrology-log.md` section 64.
One folder per plan or test: `harness/` (shared scoring code, `names.py` has the plain method names), `plan1` to `plan4`,
`exp5`, `exp18test`, `bias18`, `speck`, `final`, and so on. Raw data and run logs are not in the repo: they are in
`~/temp.nobackup/segmentation-plans/runs/` on media-server.
Run a script from its own folder with `PYTHONPATH=<worktree>/src` and the python in `~/temp.nobackup/npec-406-nn/env/bin/`
(the SAM and GPU scripts also need the GPU lock). Plot scripts only read results and write a picture.
