"""Reproduce the full counting study in a temporary Rust source tree."""

import hashlib
import subprocess
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def make(d, recipe, here):
    p = d / "network/routing.rs"
    code = p.read_text()
    if recipe in ("exp", "clock"):
        base = "self.rng.uniform() >= (out * left / v).min(1.0)"
        assert base in code
        code = code.replace(base, "self.rng.uniform() >= -(-out * left / v).exp_m1()")
        if recipe == "clock":
            start = code.index("                    if out <= 0.0 || v <= 0.0")
            end = code.index("                    let (u1, u2)", start)
            code = (
                code[:start]
                + """                    if out<=0. || v<=0. || left<=0. {return place;}
                    let delay = -(-self.rng.uniform()).ln_1p()*v/out;
                    if delay>=left{return place;}
                    left-=delay;
"""
                + code[end:]
            )
            code = (
                code.replace("left = 0.0;", "")
                .replace("Some(Place::Pool(q)) if q == p => return place,", "")
                .replace("for _ in 0..8 {", "for _ in 0..64 {")
            )
        p.write_text(code)
    driver = (here / "driver.rs").read_text()
    if recipe == "moving":
        driver = driver.replace(
            "// INSERT_MOTION", "pool_motion: vec![(start,0.);n],"
        ).replace("// SET_MOTION", "state.pool_motion.fill((start+rate*end,rate));")
    with (d / "network/mod.rs").open("a") as f:
        f.write("\n" + driver + "\n")
    with (d / "lib.rs").open("a") as f:
        f.write("\nfn main(){network::compare()}\n")


def run(out):
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work)
        args = ["rustc", "--edition", "2021"]
        extern = []
        for module in ("math", "format"):
            name = "fdmr_" + module
            library = tmp / ("lib" + name + ".rlib")
            subprocess.run(
                args
                + [
                    "--crate-type",
                    "rlib",
                    "--crate-name",
                    name,
                    "-C",
                    "opt-level=1",
                    ROOT / "crates" / ("fdmr-" + module) / "src/lib.rs",
                    "-o",
                    library,
                ],
                check=True,
                timeout=100,
            )
            extern += ["--extern", name + "=" + str(library)]
        hashes = {}
        for mode in ("old", "exp", "clock", "moving"):
            d = tmp / mode / "src"
            source = ROOT / "crates/fdmr-compute/src"
            shutil.copytree(source, d)
            if mode != "moving":
                for filename in (
                    "mod.rs",
                    "routing.rs",
                    "backward.rs",
                    "pools.rs",
                ):
                    rel = "network/" + filename
                    key = (source / rel).relative_to(ROOT).as_posix()
                    (d / rel).write_bytes(
                        subprocess.check_output(
                            ["git", "show", "1194c3aae:" + key], cwd=ROOT
                        )
                    )
            make(d, mode, HERE)
            hashes[mode] = hashlib.sha256(
                (d / "network/routing.rs").read_bytes()
            ).hexdigest()
            binary = tmp / mode / "trial"
            subprocess.run(
                args + ["-C", "opt-level=2", *extern, d / "lib.rs", "-o", binary],
                check=True,
                timeout=100,
            )
            data = subprocess.check_output([binary], timeout=100)
            assert data == subprocess.check_output([binary], timeout=100)
            (out / (mode + ".txt")).write_bytes(data)
        print(hashes)


if __name__ == "__main__":
    assert __debug__
    run(Path(sys.argv[1]))
