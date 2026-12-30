"""Validate the newly permitted steps against the combined wet geometry."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from merge import HERE as BANK

folder = Path(sys.argv[1])
results = json.loads((folder / "receipt.json").read_bytes())
historical = json.loads(
    (BANK.with_name("water_support_20261230") / "pool-hull.json").read_bytes()
)
previous = json.loads((BANK / "safety.json").read_bytes())
out = {}
for name, item in results.items():
    mask = sh.from_wkb((folder.parent / (name + ".wkb")).read_bytes())
    sh.prepare(mask)
    opens = []
    for seed, run in item["runs"].items():
        lines = folder / f"{name}-{seed}.bin"
        assert hashlib.sha256(lines.read_bytes()).hexdigest() == run["new_steps_sha256"]
        steps = np.fromfile(lines, dtype="<f8").reshape(-1, 2, 2)
        assert len(steps) == sum(x["more"] for x in run["rows"])
        inside = sh.contains_properly(mask, sh.linestrings(steps))
        opens.append({"freed": len(steps), "outside": int((~inside).sum())})
        if seed == "773316326456799":
            for row, label in zip(run["rows"], ["diagnostic", "check"], strict=True):
                old = historical[name][label]
                assert [
                    row["starts"],
                    row["dryStarts"],
                    row["moves"][0],
                    row["stuck"][0],
                ] == [
                    old["starts"],
                    old["dryStarts"],
                    old["guardedMoves"],
                    old["guardedStuck"],
                ]
    file = folder / (name + ".packet")
    assert hashlib.sha256(file.read_bytes()).hexdigest() == item["target"]
    txt = folder.parent / (name + ".txt")
    result = subprocess.check_output([sys.argv[2], file, txt]).splitlines()
    digest = hashlib.sha256(np.asarray(result) == b"true").hexdigest()
    assert digest == previous[name]["candidates"]["exposed"]["outcomes_sha256"]
    out[name] = {"replayed_crossings": len(result), "new_paths": opens}
    print(name, opens)
(folder / "independent.json").write_text(json.dumps(out, indent=1) + "\n")
