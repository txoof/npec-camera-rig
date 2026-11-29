"""Where a capture's tray readings come from: rig.db, or a saved readings JSON.

The grown-plant photos kept under `rig-copies/` have their readings beside them as JSON in the
same shape `database.tray_readings` returns, which is the only way to work with later images from
experiment 18 without going near a rig (#586).
"""
import json
from pathlib import Path


def load(source: str) -> dict:
    """The readings for a capture. `source` is either a path to a saved readings JSON or a
    capture's path inside rig.db."""
    if source.endswith(".json"):
        readings = json.loads(Path(source).read_text())
        if readings.get("status") != "read":
            raise SystemExit(f"{source}: status is {readings.get('status')!r}, not 'read'")
        return readings
    from npec_rig import database
    record = database.captures_by_path([source]).get(source)
    if record is None:
        raise SystemExit(f"{source} has no row in rig.db")
    readings = database.tray_readings(record["id"], history=False)
    if readings is None or readings["status"] != "read":
        raise SystemExit(f"{source} has no tray readings")
    readings["taken_at"] = record["taken_at"]
    return readings


def taken_at(readings: dict, source: str) -> str:
    """The capture's UTC time. A saved readings JSON is named <day>_<HHMMSS>_<micro>.json."""
    if "taken_at" in readings:
        return readings["taken_at"]
    day, _, clock = Path(source).stem.partition("_")
    hhmmss, _, micro = clock.partition("_")
    return f"{day}T{hhmmss[:2]}:{hhmmss[2:4]}:{hhmmss[4:6]}.{micro}+00:00"
