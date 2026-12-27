"""Remove superseded Sturgeon viewer builds under the deployment lock."""
import json
from pathlib import Path
import re
import shutil
import sys


def stamped_build(folder):
    return (re.fullmatch(r"[0-9]{8}T[0-9]{6}Z", folder.name)
            and folder.is_dir() and not folder.is_symlink()
            and not folder.is_mount() and folder.resolve() == folder)


def retire(app, expected):
    app = app.resolve(strict=True)
    link = app / "current"
    live = app / expected
    if (live.parent != app or not stamped_build(live)
            or not link.is_symlink() or link.resolve(strict=True) != live):
        raise ValueError("The selected viewer is not the active build")
    # Never sweep a directory by age or by a broad filename prefix. Limit
    # retirement to other self-contained viewers with a deployment manifest.
    for old in sorted(app.iterdir()):
        if old == live or not stamped_build(old):
            continue
        manifest = old / ".release.json"
        if not manifest.is_file() or manifest.is_symlink():
            continue
        try:
            record = json.loads(manifest.read_bytes())
        except (ValueError, OSError):
            continue
        if (not isinstance(record, dict) or record.get("schema") != 1
                or not isinstance(record.get("files"), dict)
                or "index.html" not in record["files"] or not (old / "index.html").is_file()):
            continue
        if link.resolve(strict=True) != live:
            raise RuntimeError("Active viewer changed during retirement")
        shutil.rmtree(old)
        print("Retired viewer", old.name)


if __name__ == "__main__":
    retire(Path(sys.argv[1]), sys.argv[2])
