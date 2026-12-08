"""Start a command only if rig.db is not newer than this checkout's code (#347).

Usage: python schema_guard.py COMMAND [ARGS...]

An older app meeting a rig.db that a newer app has migrated refuses to start, and systemd used to
start it again every 5 s without end. Fixing the app cannot help, because the failing code is the
old code. So systemd runs this guard first. It is installed outside the checkout
(/usr/local/lib/npec-rig/), so it works whatever version is checked out. ansible-npec keeps a copy
(roles/npec_rig/files/schema_guard.py) that must stay identical to this file.

When rig.db is newer, it prints why and exits 78 (EX_CONFIG), which `RestartPreventExitStatus=78`
in npec-rig.service turns into a stop. Otherwise it replaces itself with COMMAND (same PID).
Any doubt (code not importable, no file, unreadable file) starts the command. rig.db is only
ever opened read-only.
"""

import os
import sqlite3
import subprocess
import sys

EX_CONFIG = 78


def _commit() -> str:
    try:
        out = subprocess.run(
            ["git", "-C", os.getcwd(), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=5, check=True,
        )
        return out.stdout.strip()
    except Exception:
        return ""


def main(argv: list[str]) -> None:
    command = argv[1:]
    if not command:
        print("usage: schema_guard.py COMMAND [ARGS...]", file=sys.stderr)
        sys.exit(2)
    path = os.environ.get("NPEC_RIG_DB_PATH") or "/var/lib/npec-rig/rig.db"
    try:
        from npec_rig.database import SCHEMA_VERSION

        if os.path.exists(path):
            conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
            try:
                db_version = conn.execute("PRAGMA user_version").fetchone()[0]
            finally:
                conn.close()
            if db_version > SCHEMA_VERSION:
                commit = _commit()
                code = f"this code ({commit})" if commit else "this code"
                print(
                    f"npec-rig not started: rig.db ({path}) is at schema version {db_version}, "
                    f"and {code} knows up to {SCHEMA_VERSION}. The database is left untouched. "
                    "Restarting cannot fix this: put code at least as new as the database back "
                    "on the rig. Steps: deploy/README.md, section "
                    "'The app stops: rig.db is newer than the code'.",
                    file=sys.stderr,
                )
                sys.exit(EX_CONFIG)
    except Exception as error:  # fail open: a guard that breaks must not stop the rig
        print(f"schema_guard: check skipped ({error!r}); starting anyway", file=sys.stderr)
    os.execvp(command[0], command)


if __name__ == "__main__":
    main(sys.argv)
