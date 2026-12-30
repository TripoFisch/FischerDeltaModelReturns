"""Reuse the paired random walk, with the existing guard on the control arm."""

import subprocess
import sys
from pathlib import Path

DEST = Path(sys.argv[1])
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REF = HERE.with_name("water_support_20261230")
src = ROOT / "crates/fdmr-compute/src/network"
(DEST / "banks.rs").write_bytes((src / "pool_banks.rs").read_bytes())
body = (REF / "probe.rs").read_text()


def change(old, new):
    global body
    assert body.count(old) == 1
    body = body.replace(old, new)


change(
    "let count = numbers.next().unwrap() as usize;",
    """
    let count = numbers.next().unwrap() as usize;
    let old: Vec<[f64;4]>=(0..count).map(|_| std::array::from_fn(|_| numbers.next().unwrap())).collect();
    let raw=banks::PoolBanks::new(&old).unwrap();
    let count=numbers.next().unwrap() as usize;""",
)
change("Rng(773316326456799)", "Rng(std::env::args().nth(1).unwrap().parse().unwrap())")
change(
    "let clear = banks.clear(pool.lonlat(p.0, p.1), pool.lonlat(x, y));",
    """
    let from=pool.lonlat(p.0,p.1);
    let to=pool.lonlat(x,y);
    let clear=if k==0 { raw.clear(from,to) } else {banks.clear(from,to)};
    if k==1 && clear && !raw.clear(from,to){status|=16;}""",
)
change("if k == 0 || clear {", "if clear {")
pool = (src / "pools.rs").read_text()
(DEST / "case.rs").write_text(
    body
    + "\n"
    + pool[pool.index("pub(super) struct PoolWater") :].replace("pub(super)", "pub")
)
subprocess.run(
    ["rustc", "--edition=2021", "-O", "case.rs", "-o", "pair"], cwd=DEST, check=True
)
