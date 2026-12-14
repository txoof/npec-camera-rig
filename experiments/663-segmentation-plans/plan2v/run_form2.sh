#!/bin/bash
# one scale and fold per GPU-lock hold
E=~/temp.nobackup/npec-406-nn/env-sam/bin/python
for sc in s10 s15; do for k in 6 1 2 3 4 5; do
  [ -f ~/temp.nobackup/segmentation-plans/runs/plan2v/cv/form2_${sc}_f${k}.csv ] && continue
  flock ~/temp.nobackup/segmentation-plans/runs/gpu.lock $E form2.py $sc $k >> ~/temp.nobackup/segmentation-plans/runs/plan2v/form2.log 2>&1
done; done
