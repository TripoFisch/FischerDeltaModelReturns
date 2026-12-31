"""Reconstruct each report from the inputs in a temporary, offline directory."""
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent
PARTS = ("contrast", "pressure", "front", "banks", "horizon", "gauges", "delta", "bounds")


def repeat(data):
    # Copy only code. Each step reads results just created by the previous
    # steps rather than any saved JSON in this study folder.
    env = os.environ.copy()
    env.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", RAYON_NUM_THREADS="1")
    with TemporaryDirectory(prefix="bay-buoyancy-") as tmp:
        p = Path(tmp)/ROOT.name
        p.mkdir()
        prev = ROOT.parent/"bay_current_layers_20261231"
        sibling = p.parent/prev.name
        sibling.mkdir()
        for key in ("sections", "flowpack", "split"):
            shutil.copyfile(prev/(key+".json"), sibling/(key+".json"))
        for script in ROOT.glob("*.py"):
            shutil.copyfile(script, p/script.name)
        env["PYTHONPATH"] = os.pathsep.join([str(p), str(prev), env.get("PYTHONPATH", "")])
        for part in PARTS:
            path = p/(part+".json")
            subprocess.run([sys.executable, "-BPs", str(p/(part+".py")), str(data), str(path)],
                           env=env, check=True)
            digest = sha256(path.read_bytes()).hexdigest()
            if digest != sha256((ROOT/path.name).read_bytes()).hexdigest():
                raise ValueError(f"Reproduction differs for {part}")
            print(part, digest, flush=True)
        subprocess.run([sys.executable, "-BPs", str(p/"checks.py")], env=env, check=True)
        print("Reconstructed all eight reports exactly", flush=True)


if __name__ == "__main__":
    repeat(Path(sys.argv[1]))
