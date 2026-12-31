"""Build only local research artifacts, from a new, byte-pinned copy of the Rust tree."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

PINS = {
    "Cargo.toml":"d38d62cc1ccc5da868e9e492c91f5a9aff25361555c4d6f1eac6e9c2b623df38",
    "Cargo.lock":"5074e8b5fc3773ff5ce84803faf9f36afc3a0d4b037d7cefbb05e8920a40c411",
    "crates/fdmr-math/src/saint_venant/mod.rs":"a16fa947449c9bd01a2439774f1d5a51bfbdaa8834d2d40b962111d4b6555f7e",
    "crates/fdmr-math/src/saint_venant/gate.rs":"c531e6794930907131208c2f1cb1848e70fa1bd1cebede26c905db7e5c47c7de",
}


def sha(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def snapshot(source,destination):
    assert not destination.exists() and destination.resolve().parent!=source.resolve()
    for part,pin in PINS.items():
        assert sha(source/part)==pin
    files = ["Cargo.toml","Cargo.lock"]
    for p in (source/"crates").rglob("*"):
        assert not p.is_symlink()
        if p.is_file() and p.suffix in (".rs",".toml"):
            files.append(str(p.relative_to(source)))
    files.sort()
    manifest = {}
    for part in files:
        a,b = source/part,destination/part
        b.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        assert not b.exists()
        shutil.copyfile(a,b)
        manifest[part] = sha(b)
        assert sha(a)==manifest[part]
    receipt = json.dumps(manifest,sort_keys=True,indent=2)+"\n"
    (destination.parent/"snapshot.json").write_text(receipt)
    return sha(destination.parent/"snapshot.json")


def build(basedir,area,mode):
    assert mode in ("baseline","diagnostic")
    area = area.resolve()
    destination = area/"src"
    assert not (area/mode).exists()
    if mode=="baseline":
        signature = snapshot(basedir.resolve(),destination)
    else:
        from inject import patch
        signature = sha(area/"snapshot.json")
        assert signature==json.loads((area/"baseline.json").read_text())["sources"]
        old = json.loads((area/"snapshot.json").read_text())
        assert all(sha(destination/part)==pin for part,pin in old.items())
        patch(destination)
    proc = dict(os.environ,PATH=str(Path.home()/".cargo/bin")+os.pathsep+os.environ["PATH"],
                PYO3_PYTHON=sys.executable,CARGO_TARGET_DIR=str(area/"target"),
                CARGO_BUILD_JOBS="1",CARGO_NET_OFFLINE="true")
    start = time.perf_counter()
    def run(*args):
        return subprocess.check_output(args,cwd=destination,env=proc,text=True).strip()
    cargo = run("cargo","--version")
    compiler = run("rustc","--version")
    args = ["--offline","--locked","--release","--jobs=1"]
    run("cargo","build","-q",*args,"-p","fdmr-py")
    elapsed = time.perf_counter()-start
    target = area/mode/"fdmr_py.so"
    target.parent.mkdir(mode=0o700)
    shutil.copyfile(area/"target/release/libfdmr_py.so",target)
    test = run("cargo","test","-q",*args,"-p","fdmr-math","--lib","saint_venant","--","--test-threads=1")
    passed = next(t for t in test.splitlines() if t.startswith("test result: ok."))
    assert " 0 passed" not in passed
    record = dict(mode=mode,build_s=elapsed,cargo=cargo,rustc=compiler,sources=signature,
                  binary=sha(target),tests=passed)
    (area/(mode+".json")).write_text(json.dumps(record,indent=2)+"\n")
    print(record,flush=True)


if __name__=="__main__":
    build(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
