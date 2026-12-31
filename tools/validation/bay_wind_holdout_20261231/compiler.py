from pathlib import Path
import os
import subprocess


def compile_solver(work):
    """Build outside the source checkout from its own offline path dependencies."""
    here = Path(__file__).resolve()
    crate = here.parents[3]/"crates"/"fdmr-compute"
    work = work.resolve()
    work.mkdir(mode=0o700, parents=True, exist_ok=True)
    spec = f"""[package]
name="wind-tracks"
version="0.0.0"
edition="2024"
[workspace]
[dependencies]
fdmr-compute={{path="{crate}"}}
[[bin]]
name="wind-tracks"
path="{here.parent/'tracks.rs'}"
"""
    cargo = work/"Cargo.toml"
    if not cargo.exists():
        with cargo.open("x", encoding="utf8") as stream:
            stream.write(spec)
    if cargo.read_text() != spec:
        raise ValueError("Build directory already belongs to another study")
    env = os.environ.copy()
    env["PATH"] = str(Path.home()/".cargo"/"bin") + ":" + env["PATH"]
    subprocess.run(["cargo", "build", "--release", "--offline", "-j", "2"],
                   cwd=work, env=env, check=True)
    return work/"target"/"release"/"wind-tracks"
