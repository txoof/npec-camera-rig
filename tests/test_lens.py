"""The lens model of a wide-angle lens: read from its file, and used to straighten a photo (#599)."""

import json
from pathlib import Path

import numpy as np
import pytest

from npec_rig import lens

pytestmark = pytest.mark.unit

# A model file as written by a fit: an equisolid lens of focal length 300 px whose centre is the
# middle of a 1200 x 900 photo, straightened onto a 1600 x 1200 image at the same scale (zoom 1)
# with the lens centre at its middle.
MODEL = {
    "version": 1,
    "projection": "equisolid",
    "image_size": [1200, 900],
    "centre_px": [600.0, 450.0],
    "focal_px": 300.0,
    "output": {"size": [1600, 1200], "centre_px": [800.0, 600.0], "zoom": 1.0},
    "residual_px": {"fit_rms": 0.24, "held_out_rms": 0.25},
    "measured_at": "2026-12-11",
    "source": "test",
}


def write_model(folder: Path, name: str = "test-lens", **changes) -> Path:
    data = {**MODEL, **changes}
    path = folder / f"{name}.json"
    path.write_text(json.dumps(data))
    return path


def test_a_model_file_is_read_with_its_numbers(tmp_path: Path) -> None:
    model = lens.load_model(write_model(tmp_path))

    assert model.id == "test-lens"
    assert model.projection == "equisolid"
    assert model.centre_px == (600.0, 450.0)
    assert model.focal_px == 300.0
    assert model.output_size == (1600, 1200)


def _without(key: str) -> dict:
    return {k: v for k, v in MODEL.items() if k != key}


@pytest.mark.parametrize(
    "data",
    [
        _without("focal_px"),
        _without("centre_px"),
        _without("output"),
        {**MODEL, "projection": "equidistant"},  # a kind this code does not draw
        {**MODEL, "version": 2},  # written by newer code
        {**MODEL, "focal_px": 0},
        {**MODEL, "focal_px": float("nan")},  # json.dumps writes NaN, and json.loads reads it back
        {**MODEL, "output": {**MODEL["output"], "zoom": float("inf")}},
        {**MODEL, "residual_px": {"fit_rms": float("nan"), "held_out_rms": 0.25}},
        {**MODEL, "version": True},  # True == 1 in Python
    ],
    ids=["no focal length", "no centre", "no output", "unknown projection", "newer version", "zero focal length",
         "focal length NaN", "infinite zoom", "residual NaN", "version true"],
)
def test_a_model_this_code_cannot_use_is_refused(tmp_path: Path, data: dict) -> None:
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(data))

    with pytest.raises(lens.LensModelError):
        lens.load_model(path)


@pytest.mark.parametrize("text", ["[]", "null", "5", '"equisolid"'])
def test_a_file_that_is_not_a_model_object_is_refused(tmp_path: Path, text: str) -> None:
    """Review of #599: valid JSON that is not an object raised AttributeError, and the Setup page
    then lost its whole Rig settings tab."""
    path = tmp_path / "not-an-object.json"
    path.write_text(text)

    with pytest.raises(lens.LensModelError):
        lens.load_model(path)


def test_a_missing_or_unreadable_file_is_refused(tmp_path: Path) -> None:
    (tmp_path / "garbled.json").write_text("{not json")

    with pytest.raises(lens.LensModelError):
        lens.load_model(tmp_path / "absent.json")
    with pytest.raises(lens.LensModelError):
        lens.load_model(tmp_path / "garbled.json")


# Worked by hand for the model above (equisolid, f = 300 px). In the photo a point at angle theta
# from the lens axis lies r_d = 2 f sin(theta / 2) from the centre; straightened, r_u = f tan(theta).
#   theta = 45 deg: r_d = 600 sin(22.5 deg) = 229.610, r_u = 300 tan(45 deg) = 300.000
#   theta = 60 deg: r_d = 600 sin(30 deg)   = 300.000, r_u = 300 tan(60 deg) = 519.615
# The photo centre (600, 450) lands on the output centre (800, 600).
WORKED_POINTS = [
    ((600.0, 450.0), (800.0, 600.0)),  # the lens centre stays the centre
    ((829.610, 450.0), (1100.0, 600.0)),  # 45 deg, to the right
    ((600.0, 679.610), (800.0, 900.0)),  # 45 deg, down: catches x and y swapped
    # 60 deg towards up-right, direction (0.6, -0.8): photo 600 + 0.6 * 300, 450 - 0.8 * 300;
    # straightened 800 + 0.6 * 519.615, 600 - 0.8 * 519.615
    ((780.0, 210.0), (1111.769, 184.308)),
]


def test_points_land_where_the_worked_example_puts_them(tmp_path: Path) -> None:
    model = lens.load_model(write_model(tmp_path))

    straightened = lens.straighten_points(model, [photo for photo, _ in WORKED_POINTS])

    assert straightened == pytest.approx(np.array([out for _, out in WORKED_POINTS]), abs=0.01)


def test_zoom_scales_the_distance_from_the_output_centre(tmp_path: Path) -> None:
    model = lens.load_model(write_model(tmp_path, output={"size": [800, 600], "centre_px": [400.0, 300.0], "zoom": 0.5}))

    # 45 deg to the right: 300 px straightened at zoom 1, so 150 px at zoom 0.5.
    assert lens.straighten_points(model, [(829.610, 450.0)]) == pytest.approx(np.array([(550.0, 300.0)]), abs=0.01)


def _dots(size: tuple[int, int], centres, sigma: float = 2.0) -> np.ndarray:
    """A black colour image of the given (width, height) with a soft white dot at each centre."""
    w, h = size
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    image = np.zeros((h, w))
    for x, y in centres:
        image += np.exp(-((xs - x) ** 2 + (ys - y) ** 2) / (2 * sigma**2))
    grey = np.clip(image * 255, 0, 255).astype(np.uint8)
    return np.dstack([grey, grey, grey])


def _dot_centre(image: np.ndarray, near: tuple[float, float], reach: int = 40) -> tuple[float, float]:
    """Brightness-weighted centre of the dot within `reach` px of `near`."""
    x0, y0 = int(round(near[0])) - reach, int(round(near[1])) - reach
    window = image[max(y0, 0):y0 + 2 * reach, max(x0, 0):x0 + 2 * reach, 0].astype(float)
    assert window.sum() > 0, f"no dot near {near}"
    ys, xs = np.mgrid[0:window.shape[0], 0:window.shape[1]]
    return (max(x0, 0) + (xs * window).sum() / window.sum(), max(y0, 0) + (ys * window).sum() / window.sum())


def test_a_straightened_photo_has_the_output_size_and_the_dots_where_the_worked_example_puts_them(tmp_path: Path) -> None:
    model = lens.load_model(write_model(tmp_path))
    photo = _dots(model.image_size, [p for p, _ in WORKED_POINTS])

    straightened = lens.straighten(model, photo)

    assert straightened.shape == (1200, 1600, 3)
    for _, expected in WORKED_POINTS:
        assert _dot_centre(straightened, expected) == pytest.approx(expected, abs=0.5)


def test_a_live_view_frame_is_straightened_at_its_own_scale(tmp_path: Path) -> None:
    """Compared with the full photo straightened, not with the worked positions: these dots are
    wide enough to survive halving, and the lens stretches a wide dot unevenly, which moves its
    centre (1.1 px at 60 deg) the same way at both sizes."""
    import cv2

    model = lens.load_model(write_model(tmp_path))
    photo = _dots(model.image_size, [p for p, _ in WORKED_POINTS], sigma=4.0)
    frame = cv2.resize(photo, (600, 450), interpolation=cv2.INTER_AREA)  # the photo at half size

    full = lens.straighten(model, photo)
    half = lens.straighten(model, frame)

    assert half.shape == (600, 800, 3)
    for _, expected in WORKED_POINTS:
        x, y = _dot_centre(full, expected)
        # Half of the full-size position, counted between pixel centres: (x + 0.5) / 2 - 0.5.
        halved = ((x + 0.5) / 2 - 0.5, (y + 0.5) / 2 - 0.5)
        assert _dot_centre(half, halved, reach=20) == pytest.approx(halved, abs=0.1)


def test_a_frame_of_another_shape_is_refused(tmp_path: Path) -> None:
    """A cropped sensor mode shows a different part of the view: scaling would straighten it wrongly."""
    model = lens.load_model(write_model(tmp_path))

    with pytest.raises(lens.LensModelError):
        lens.straighten(model, np.zeros((320, 600, 3), np.uint8))
