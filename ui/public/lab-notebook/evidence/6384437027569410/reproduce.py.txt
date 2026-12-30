"""Compile both field readers with the same compiler and controlled data."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SERIES = "crates/fdmr-compute/src/series.rs"


def run(dest):
    with tempfile.TemporaryDirectory() as scratch:
        d = Path(scratch)
        shutil.copyfile(HERE / "survey.rs", d / "survey.rs")
        args = []
        for name in ("fdmr-format", "fdmr-math"):
            module = name.replace("-", "_")
            path = d / f"lib{module}.rlib"
            subprocess.run(
                [
                    "rustc",
                    "--edition=2021",
                    "--crate-name",
                    module,
                    "--crate-type=lib",
                    str(ROOT / "crates" / name / "src/lib.rs"),
                    "-o",
                    str(path),
                ],
                check=True,
            )
            args += ["--extern", f"{module}={path}"]
        for label in ("before", "after"):
            if label == "before":
                data = subprocess.check_output(
                    ["git", "show", "dd07eb2f8:" + SERIES], cwd=ROOT
                )
            else:
                data = (ROOT / SERIES).read_bytes()
            (d / "series.rs").write_bytes(data)
            subprocess.run(
                [
                    "rustc",
                    "--edition=2021",
                    *args,
                    str(d / "survey.rs"),
                    "-o",
                    str(d / "survey"),
                ],
                check=True,
            )
            output = subprocess.check_output([str(d / "survey")])
            (dest / (label + ".txt")).write_bytes(output)
            print(label, output.decode().strip(), sep="\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
