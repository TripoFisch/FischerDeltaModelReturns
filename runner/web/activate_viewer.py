"""Check the source once after a build, then follow the same artifact through activation."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import require_main as guard  # noqa: E402
from web.retire_viewers import retire  # noqa: E402


def switch(app, target):
    """Publish a relative link with a single rename on the destination filesystem."""
    temp = app / f".viewer-{os.getpid()}"
    temp.symlink_to(target)
    try:
        os.replace(temp, app / "current")
    finally:
        temp.unlink(missing_ok=True)


def activate(root, app, commit, *, built=False):
    # update.sh checks every tracked byte before installation and holds the
    # same lock throughout. A standalone deployment must also pass this check.
    receipt = guard.verify_source(root, commit)
    dist = root / "ui/dist"
    if dist.is_symlink() or (dist / ".release.json").is_symlink():
        raise ValueError("Viewer directory and manifest must be local")
    if built:
        guard.write_viewer_manifest(dist, receipt)
        digest = hashlib.sha256((dist / ".release.json").read_bytes()).hexdigest()
    else:
        digest = guard.verify_viewer_manifest(dist, commit)

    app.mkdir(parents=True, exist_ok=True)
    current = app / "current"
    previous = os.readlink(current) if current.is_symlink() else None
    if previous is None and current.exists():
        raise ValueError("Existing viewer is not a deployment symlink")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    stage = app / stamp
    stage.mkdir()  # Never merge with an existing release, even within a second.
    try:
        subprocess.run(["cp", "-R", "--reflink=auto", "--", str(dist) + "/.", str(stage)], check=True)
        subprocess.run(["chmod", "-R", "a+rX", "--", str(stage)], check=True)
        if guard.verify_viewer_manifest(stage, commit) != digest:
            raise ValueError("Staged viewer manifest changed during copy")
        switch(app, stamp)
        try:
            if os.readlink(current) != stamp or guard.verify_viewer_manifest(current, commit) != digest:
                raise ValueError("Live viewer differs from staged build")
        except BaseException:
            if current.is_symlink() and os.readlink(current) == stamp:
                if previous is None:
                    current.unlink()
                else:
                    switch(app, previous)
            raise
    except BaseException:
        # Never delete a release if rollback failed and it is still in use.
        if current.resolve() != stage.resolve():
            shutil.rmtree(stage)
        raise
    retire(app, stamp)
    print(json.dumps({**receipt, "viewer_manifest_sha256": digest}, sort_keys=True))
    print(f"app {stamp} is live")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("app", type=Path)
    parser.add_argument("commit")
    parser.add_argument("--built", action="store_true")
    args = parser.parse_args()
    activate(args.root, args.app, args.commit, built=args.built)
