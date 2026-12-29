"""Temporary Rust workspace for isolated numerical experiments. Never patch source in place."""

import os
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path

from mouth_grid import LAB, ROOT, digest, read

DEPENDENCIES = ("fdmr-compute", "fdmr-format", "fdmr-math")


@contextmanager
def sandbox(driver):
    recorded = read("roundtrip")["crates"]
    with tempfile.TemporaryDirectory(dir=LAB) as td:
        out = Path(td)
        workspace = (ROOT / "Cargo.toml").read_text().splitlines()
        assert workspace[2].startswith("members = ")
        workspace[2] = (
            'members = ["crates/fdmr-math", "crates/fdmr-format", "crates/fdmr-compute", "trial"]'
        )
        (out / "Cargo.toml").write_text("\n".join(workspace) + "\n")
        for name in DEPENDENCIES:
            base = ROOT / "crates" / name
            for f in [base / "Cargo.toml", *sorted(base.rglob("*.rs"))]:
                rel = f.relative_to(ROOT)
                assert f.is_file() and not f.is_symlink()
                if f.suffix == ".rs":
                    assert digest(f) == recorded[rel.as_posix()]
                target = out / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(f.read_bytes())
        engine = out / "trial"
        (engine / "src").mkdir(parents=True)
        (engine / "Cargo.toml").write_text(
            '[package]\nname="passage-experiment"\nversion="0.0.1"\nedition="2021"\n[dependencies]\n'
            'fdmr-compute={path="../crates/fdmr-compute"}\nfdmr-format={path="../crates/fdmr-format"}\n'
        )
        (engine / "src/main.rs").write_text(driver)
        yield out


def command(tmp, args, params=""):
    assert tmp.resolve().parent == LAB.resolve() and args[0] in ("test", "run", "build")
    proc = subprocess.run(
        [
            "cargo",
            args[0],
            "--release",
            "--offline",
            "--jobs",
            "1",
            "--target-dir",
            str(tmp / "target"),
            *args[1:],
        ],
        cwd=tmp,
        check=False,
        capture_output=True,
        input=params,
        text=True,
        env={**os.environ, "CARGO_NET_OFFLINE": "true"},
    )
    if proc.returncode:
        print(proc.stderr[-1800:])
        print(proc.stdout[-950:])
        proc.check_returncode()
    return proc.stdout


def execute(tmp, inputs):
    return command(tmp, ["run", "--package", "passage-experiment"], inputs)


def validate(tmp):
    suite = command(
        tmp, ["test", "--package", "fdmr-compute", "--lib", "--", "--test-threads=1"]
    )
    result = next(s for s in suite.splitlines() if s.startswith("test result:"))
    assert "ok." in result and "0 failed" in result
    return {
        "summary": result.split("finished in")[0].strip(),
        "reverse": sum(
            "back" in s and s.endswith(" ... ok") for s in suite.splitlines()
        ),
        "region": sum(
            "region::" in s and s.endswith(" ... ok") for s in suite.splitlines()
        ),
    }


def rewrite(text, start, replacement, count=1):
    assert text.count(start) == count, start
    return text.replace(start, replacement)
