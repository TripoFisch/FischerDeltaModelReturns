"""Run the offline tests on Windows hosts without the symlink privilege.
Only temporary pytest directories may use a directory junction instead.
"""

import os
import sys
import tempfile
from pathlib import Path


def junction(directory, target, link="latest"):
    import _winapi

    root = Path(directory).resolve()
    assert root.is_relative_to(Path(tempfile.gettempdir()).resolve())
    assert any(part.startswith("pytest-") for part in root.parts)
    assert Path(link).name == link and Path(target).name == target and target != ".."
    source = (root / target).resolve()
    assert source.is_dir() and source.parent == root
    path = root / link
    if path.is_junction():
        assert path.resolve().parent == root
        path.rmdir()
    _winapi.CreateJunction(str(source), str(path))


if __name__ == "__main__":
    import pytest

    if os.name == "nt":
        from fdmr_runner import writer

        writer.swap_link = junction
    sys.exit(pytest.main(sys.argv[1:]))
