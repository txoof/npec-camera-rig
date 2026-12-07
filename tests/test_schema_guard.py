"""deploy/schema_guard.py: stop with exit 78 when rig.db is newer than the code (#347).

The guard is run as systemd runs it: a subprocess with a stand-in command. The expected exit
status 78 is EX_CONFIG from sysexits.h, the status `RestartPreventExitStatus=` names.
"""

import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from npec_rig.database import SCHEMA_VERSION

pytestmark = pytest.mark.unit

ROOT = Path(__file__).resolve().parent.parent
GUARD = ROOT / "deploy" / "schema_guard.py"
STAND_IN = [sys.executable, "-c", "print('started')"]


def _run(db: Path, command=STAND_IN, pythonpath=str(ROOT / "src")):
    env = {**os.environ, "NPEC_RIG_DB_PATH": str(db), "PYTHONPATH": pythonpath}
    return subprocess.run(
        [sys.executable, str(GUARD), *command], env=env, capture_output=True, text=True, cwd=ROOT
    )


def _db_with_version(path: Path, version: int) -> Path:
    conn = sqlite3.connect(path)
    conn.execute(f"PRAGMA user_version = {version}")
    conn.execute("CREATE TABLE t (x)")
    conn.commit()
    conn.close()
    return path


def test_db_newer_than_code_stops_with_78_and_leaves_db_alone(tmp_path):
    db = _db_with_version(tmp_path / "rig.db", 10000)
    before = db.read_bytes()
    result = _run(db)
    assert result.returncode == 78
    assert "10000" in result.stderr
    assert f"knows up to {SCHEMA_VERSION}." in result.stderr
    assert "started" not in result.stdout
    assert db.read_bytes() == before


def test_db_at_code_version_starts_the_command(tmp_path):
    db = _db_with_version(tmp_path / "rig.db", SCHEMA_VERSION)
    result = _run(db)
    assert result.returncode == 0
    assert "started" in result.stdout


def test_missing_db_starts_the_command_and_is_not_created(tmp_path):
    db = tmp_path / "rig.db"
    result = _run(db)
    assert result.returncode == 0
    assert "started" in result.stdout
    assert not db.exists()


def test_code_not_importable_starts_the_command_with_a_warning(tmp_path):
    db = _db_with_version(tmp_path / "rig.db", 10000)
    # -S keeps the venv's editable install out; no PYTHONPATH, run from an empty folder.
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env["NPEC_RIG_DB_PATH"] = str(db)
    result = subprocess.run(
        [sys.executable, "-S", str(GUARD), *STAND_IN],
        env=env, capture_output=True, text=True, cwd=tmp_path,
    )
    assert result.returncode == 0
    assert "started" in result.stdout
    assert "check skipped" in result.stderr


def test_command_exit_status_passes_through(tmp_path):
    db = _db_with_version(tmp_path / "rig.db", SCHEMA_VERSION)
    result = _run(db, [sys.executable, "-c", "import sys; sys.exit(5)"])
    assert result.returncode == 5


def test_no_command_is_a_usage_error(tmp_path):
    assert _run(tmp_path / "rig.db", []).returncode == 2
