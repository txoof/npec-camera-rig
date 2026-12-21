"""The app's cell rule as the harness counts it: FlatScale and CellPieces copied verbatim from
experiments/663-segmentation-plans/harness/score.py (repo commit 175bd33) so a worker needs neither the repo
nor the harness's other imports. `cell_pieces_for` as there; trays are objects with .cells and .outline."""
import math
import cv2
import numpy as np
import npec_rig.segmentation as seg
class FlatScale:
    """Pixel counts only: measure_cells wants a scale field, the harness counts pixels."""

    @staticmethod
    def mm_per_px(x, y):
        return 1.0


class CellPieces:
    """`segmentation.measure_cells`'s pieces rebuilt, to give the pixels of one cell, not only the
    count: the 8-connected pieces of `mask` inside the tray outline, each counted wholly for the cell
    holding most of its pixels (ties to the first listed), none for a piece in no cell, pieces
    followed half a cell side beyond the outer cells. Same code path as `measure_cells`, which is
    called once per tray and its counts asserted equal for every cell (`assert_matches`)."""

    def __init__(self, mask, cells, outline_px):
        self.cells = cells
        self.outline_px = outline_px
        self.mask = mask
        h, w = mask.shape
        corners = np.asarray([c for cell in cells for c in cell.corners], float)
        reach = max(math.dist(cell.corners[0], cell.corners[1]) for cell in cells) / 2
        x0, y0 = np.clip(np.floor(corners.min(axis=0) - reach).astype(int), 0, [w, h])
        x1, y1 = np.clip(np.ceil(corners.max(axis=0) + reach).astype(int) + 1, 0, [w, h])
        self.region = (int(x0), int(y0), int(x1), int(y1))
        self.n = 0
        if x1 <= x0 or y1 <= y0:
            self.owner = np.full(1, -1)
            self.labels = None
            return
        plant = np.ascontiguousarray(mask[y0:y1, x0:x1], dtype=np.uint8)
        within = np.zeros(plant.shape, np.uint8)
        cv2.fillPoly(within, [np.round(np.asarray(outline_px, float) - [x0, y0]).astype(np.int32).reshape(-1, 1, 2)], 1)
        plant &= within
        n, labels, stats, _ = cv2.connectedComponentsWithStats(plant, connectivity=8)
        counts = np.zeros((n, len(cells)), np.int64)
        for k, cell in enumerate(cells):
            box = seg._box(mask, cell.corners)
            if box is None:
                continue
            bx0, by0, bx1, by1 = box
            inside = seg._inside(box, cell.corners)
            part = labels[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0][inside]
            counts[:, k] = np.bincount(part, minlength=n)
        counts[0] = 0
        held = counts.sum(axis=1) > 0
        self.owner = np.where(held, counts.argmax(axis=1), -1)
        self.labels, self.stats, self.n = labels, stats, n

    def count(self, k):
        if self.labels is None:
            return 0
        pieces = np.flatnonzero(self.owner == k)
        return int(self.stats[pieces, cv2.CC_STAT_AREA].sum()) if len(pieces) else 0

    def pixels(self, k):
        """(bool array over `region`, x0, y0) of cell k's pixels, or None when it has none."""
        if self.labels is None:
            return None
        pieces = np.flatnonzero(self.owner == k)
        if len(pieces) == 0:
            return None
        return np.isin(self.labels, pieces), self.region[0], self.region[1]

    def assert_matches(self):
        """The rebuilt counts equal `measure_cells(...)[k].plant_px` for every cell."""
        ref = seg.measure_cells(self.mask, self.cells, FlatScale, outline_px=self.outline_px)
        mine = [self.count(k) for k in range(len(self.cells))]
        theirs = [r.plant_px for r in ref]
        assert mine == theirs, f"cell_pixels differs from measure_cells: {mine} vs {theirs}"
        return theirs


def cell_pieces_for(mask, trays):
    out = {}
    for t in trays:
        if not t.cells:
            continue
        cp = CellPieces(mask, t.cells, t.outline)
        cp.assert_matches()
        out[t.tray_id] = cp
    return out
