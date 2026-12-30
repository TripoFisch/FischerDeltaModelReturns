"""Run the actual Rust module in both revisions and retain comparable ledgers."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
from bench import HERE, run
from measure import SOURCE, digest

PRIOR = "56b8b13896ddc5b40bf8c04afe7a7e73bbb8ba1b2eb50340e4116275023292ae"
COLUMNS = (
    "seconds",
    "start_m3",
    "prescribed_m3s",
    "available_transfer_m3",
    "passed_m3",
    "storage_delta_m3",
    "summed_faces_m3",
    "first_face_m3",
    "second_face_m3",
    "steps",
)


def compile_driver(folder, name, source):
    # Place the exact source beside the driver so relative imports are reproducible.
    (folder / "subject.rs").write_bytes(source.read_bytes())
    text = (HERE / (name + ".rs")).read_text()
    old = "../../../crates/fdmr-math/src/shallow2d.rs"
    assert text.count(old) == 1
    driver = folder / (name + ".rs")
    driver.write_text(text.replace(old, "subject.rs"))
    binary = folder / (name + "_test")
    subprocess.run(
        ["rustc", "--edition", "2021", "-O", str(driver), "-o", str(binary)],
        check=True,
        timeout=120,
    )
    return binary


def ledger(binary):
    stream = subprocess.check_output([str(binary)], text=True, timeout=50)
    rows = []
    for line in stream.splitlines():
        scheme, bed, forcing, *values = line.split()
        d = dict(zip(COLUMNS, map(float, values), strict=True))
        d.update(scheme=scheme, bed=bed, forcing=forcing)
        rows.append(d)
    assert len(rows) == 100
    return rows


def save(out, name, data):
    raw = json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"
    target = out / (name + ".json")
    if target.exists():
        assert target.read_text() == raw, target
    else:
        with target.open("x") as f:
            f.write(raw)


def main(cache, reference, out):
    assert __debug__ and digest(reference) == PRIOR
    ports = {}
    with tempfile.TemporaryDirectory() as tmp:
        for label, src in [("original", reference), ("corrected", SOURCE)]:
            path = Path(tmp)
            rows = ledger(compile_driver(path, "flux", src))
            ports[label] = dict(source=digest(src), cases=rows)
            lab = run(compile_driver(path, "native", src), cache, src, reference)
            save(out, "bench" if label == "original" else "corrected", lab)
            print(
                label,
                len(rows),
                "port checks and",
                len(lab["results"]) * 6,
                "lab runs",
                flush=True,
            )
    save(out, "transfers", ports)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
