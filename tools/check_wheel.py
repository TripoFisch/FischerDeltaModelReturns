"""Check that the installable runner contains each Python source module.

Run after building with pip wheel --no-deps ./python. The native bindings
are a separate distribution and have their own import test.
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path


def check(source: Path, wheel: Path) -> list[str]:
    """Report omitted or stale modules, including nested plug-in packages."""
    modules = {p.relative_to(source).as_posix(): p for p in source.glob("fdmr_*/**/*.py")}
    if not modules:
        return [f"No runner sources found under {source}"]
    with zipfile.ZipFile(wheel) as archive:
        names = set(archive.namelist())
        issues = [f"Missing {name}" for name in sorted(modules.keys() - names)]
        for name in sorted(modules.keys() & names):
            if archive.read(name) != modules[name].read_bytes():
                issues.append(f"Stale {name}")
        return issues


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python tools/check_wheel.py PATH_TO_FDMR_WHEEL")
    problems = check(Path(__file__).resolve().parents[1] / "python", Path(sys.argv[1]))
    if problems:
        sys.exit("\n".join(problems))
    print("All runner modules match the wheel.")
