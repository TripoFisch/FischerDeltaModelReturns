"""Rebuild both variants with the same current, locally built native extension."""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import study

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = ROOT / "python/fdmr_plugins"
BASE = "1194c3aae"


def previous(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def write(path, values):
    path.write_text(json.dumps(values, allow_nan=False, indent=2) + "\n")


def main(out):
    out.mkdir(exist_ok=True)
    digests = {}

    def capture(key, path):
        digests[key] = hashlib.sha256(path.read_bytes()).hexdigest()

    for p in [
        HERE / "study.py",
        SRC / "transport/basin.py",
        SRC / "transport/state.py",
        SRC / "transport/reach.py",
        ROOT / "crates/fdmr-math/src/shallow2d.rs",
        ROOT / "crates/fdmr-math/src/saint_venant/flooded.rs",
        ROOT / "crates/fdmr-math/src/saint_venant/mod.rs",
    ]:
        capture(p.relative_to(ROOT).as_posix(), p)
    with tempfile.TemporaryDirectory() as tmp:
        for attr, folder in [("tr", "transport"), ("river", "tidal_network")]:
            source = SRC / folder / "__init__.py"
            path = Path(tmp) / (folder + ".py")
            path.write_bytes(
                subprocess.check_output(
                    ["git", "show", BASE + ":" + source.relative_to(ROOT).as_posix()],
                    cwd=ROOT,
                )
            )
            capture("control-" + folder, path)
            capture("candidate-" + folder, source)
        for label in ("new", "old"):
            if label == "old":
                study.tr = previous(Path(tmp) / "transport.py", "old_transport")
                study.river = previous(Path(tmp) / "tidal_network.py", "old_river")
            write(out / (label + "-cells.json"), study.examples())
            study.audit(out / (label + "-steps.json"))
            study.coupled(out / (label + "-river.json"))
            if label == "new":
                study.particles(out / "parcels.json")
            else:
                source = (Path(tmp) / "transport.py").read_text()
                start = source.index("def _basin_step")
                stop = source.index("def _implicit_channel", start)
                # Change the padded volume only, keeping substep counts fixed.
                test = (
                    source[:start]
                    + source[start:stop].replace("MIN_VOLUME", "1.e-9")
                    + source[stop:]
                )
                path = Path(tmp) / "smaller.py"
                path.write_text(test)
                study.tr = previous(path, "smaller")
                write(out / "smaller.json", study.examples())
    write(out / "sources.json", digests)


if __name__ == "__main__":
    assert __debug__
    main(Path(sys.argv[1]))
