"""Compile the registered driver with the required Rust exponent syntax.

The original build failed on a Python-style literal before any tracer ran.
Keep its frozen bytes intact. Correct that token in the temporary build only.
"""

from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import regional
from mouth_grid import LAB, freeze


def corrected(text):
    old = "if worst > 1.e - 9 {"
    assert text.count(old) == 1
    return text.replace(old, "if worst > 1.0e-9 {")


def main():
    freeze("literal")
    source = corrected(Path("regional.rs").read_text())
    original = regional.run

    def run(params):
        with TemporaryDirectory(dir=LAB) as tmp, chdir(tmp):
            Path("regional.rs").write_text(source)
            return original(params)

    with patch.object(regional, "run", run):
        regional.main()


if __name__ == "__main__":
    main()
