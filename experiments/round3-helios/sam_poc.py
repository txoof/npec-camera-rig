"""Proof of concept: SAM2, prompted with one point per cell, as a candidate segmenter (#589).

Not the rig's or Helios's own colour rule -- an object-boundary model, prompted at the cell
centre (the same point already used to centre every crop in this folder) and asked for the
object there. Multiple candidate masks come back with SAM's own confidence score; this script
also reports each candidate's green fraction, since "the object at this point" and "the green
thing at this point" are not guaranteed to be the same object (a candidate could be the whole
cell, the pot, or the plant). One plant, one camera, one image, to see whether this is worth
running over the full 9-plant, 4-image-set comparison before spending the GPU time on that.

An optional negative point (a pixel known to be mat, not plant) is the standard SAM fix for
exactly this ambiguity -- telling it explicitly to exclude the cell, rather than hoping a
plant-only candidate is among the 3 it returns on a bare positive point (tried first: worked on
one capture, missed entirely on another of the same cell 30 minutes apart).

Run under the #406 SAM environment (CUDA, SAM2 hiera checkpoints), read-only:
    ~/temp.nobackup/npec-406-nn/env-sam/bin/python3 sam_poc.py <image> <point_x> <point_y> \
        <out_prefix> [neg_x] [neg_y]
"""
import sys
import os

import numpy as np
import cv2
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SAM_ROOT = os.path.expanduser('~/temp.nobackup/npec-406-nn')
CHECKPOINT = f'{SAM_ROOT}/models/sam2/sam2.1_hiera_base_plus.pt'
CONFIG = 'configs/sam2.1/sam2.1_hiera_b+.yaml'  # relative to the sam2 package, Hydra-style

IMG, PX, PY, OUT_PREFIX = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
NEG = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else None


def green_fraction(rgb, mask):
    r, g, b = (rgb[..., i].astype(np.float32) for i in range(3))
    exg = (2 * g - r - b) / (r + g + b + 1e-6)
    greenish = (exg > 0.0) & (g > r)
    inside = mask.astype(bool)
    return float(greenish[inside].mean()) if inside.sum() else 0.0


def main():
    from sam2.build_sam import build_sam2
    from sam2.sam2_image_predictor import SAM2ImagePredictor

    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f'device: {device}')
    model = build_sam2(CONFIG, CHECKPOINT, device=device)
    predictor = SAM2ImagePredictor(model)

    bgr = cv2.imread(IMG)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    predictor.set_image(rgb)

    if NEG is not None:
        point = np.array([[PX, PY], [NEG[0], NEG[1]]])
        label = np.array([1, 0])
    else:
        point = np.array([[PX, PY]])
        label = np.array([1])
    masks, scores, _ = predictor.predict(point_coords=point, point_labels=label, multimask_output=True)

    order = np.argsort(-scores)
    for rank, i in enumerate(order):
        mask = masks[i].astype(bool)
        gfrac = green_fraction(rgb, mask)
        print(f'candidate {rank}: sam_score {scores[i]:.3f}  plant_px {mask.sum()}  '
              f'green_fraction_inside {gfrac:.3f}')
        vis = bgr.copy()
        overlay = vis.copy()
        overlay[mask] = (0, 255, 0)
        vis = cv2.addWeighted(overlay, 0.45, vis, 0.55, 0)
        cv2.circle(vis, (int(PX), int(PY)), 14, (0, 0, 255), 3)
        if NEG is not None:
            cv2.drawMarker(vis, (int(NEG[0]), int(NEG[1])), (0, 0, 255), cv2.MARKER_TILTED_CROSS, 24, 3)
        # crop a viewing window around the point so the written figure isn't the full 64MP photo
        half = 600
        x0, y0 = max(0, int(PX - half)), max(0, int(PY - half))
        x1, y1 = min(vis.shape[1], int(PX + half)), min(vis.shape[0], int(PY + half))
        crop = vis[y0:y1, x0:x1]
        cv2.imwrite(f'{OUT_PREFIX}_candidate{rank}_score{scores[i]:.2f}.png', crop)
    print(f'wrote {OUT_PREFIX}_candidate*.png')


if __name__ == '__main__':
    main()
