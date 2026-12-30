"""Run the mapped pool movement audit with the real Rust and browser helpers."""

import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[2]
cache = Path(sys.argv[1]).resolve()
sources = root / "crates/fdmr-compute/src/network"
subprocess.run([sys.executable, str(here / "pin.py"), str(cache / "data")], check=True)
(cache / "banks.rs").write_bytes((sources / "pool_banks.rs").read_bytes())
pool = (sources / "pools.rs").read_text()
start = pool.index("pub(super) struct PoolWater")
(cache / "case.rs").write_text(
    (here / "probe.rs").read_text() + "\n" + pool[start:].replace("pub(super)", "pub")
)
subprocess.run(
    ["rustc", "--edition=2021", "-O", "case.rs", "-o", "probe"], cwd=cache, check=True
)
subprocess.run(
    [
        "node",
        "--experimental-strip-types",
        str(here / "probe.mjs"),
        str(root),
        str(cache),
        *sys.argv[2:],
    ],
    cwd=root,
    check=True,
)
