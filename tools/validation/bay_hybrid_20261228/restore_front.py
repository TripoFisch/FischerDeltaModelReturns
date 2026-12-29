"""Recover the subcell trial under an unambiguous output name.

The saved station scores existed before the code for a different branch
wrote a series under the same short name. Compare every original score
after renaming the key, and preserve the receipt for this recovery.
"""

import hashlib
import json
import os
from pathlib import Path
from common_screen import screen, HERE, save
from score_check import compare, CASES


def verify():
    folder = Path(os.environ["RESEARCH"]) / "build"
    files = ["subcell-" + k + ".json" for k in ("effects", "scores", "paired")]
    source = {f: (folder / f).read_bytes() for f in files}
    old = {
        f: json.loads(v.replace(b'"spread"', b'"frontspread"'))
        for f, v in source.items()
    }
    cases = old["subcell-effects.json"]
    screen("subcell", list(cases), 51)
    for name, expected in old.items():
        compare(json.loads((HERE / name).read_bytes()), expected)
    target = Path(os.environ["RESEARCH"]) / "hypothesis"
    replay = {}
    for c in CASES:
        oldlog = [
            s
            for s in (target / (c + "-firstfronts.log")).read_text().splitlines()
            if s.startswith(c + " spread ")
        ]
        now = (target / (c + "-rebuildfront.log")).read_text().strip()
        if oldlog:
            assert oldlog[0].replace(" spread ", " frontspread ") == now
        replay[c] = dict(original=oldlog, restored=now)
    save(
        "subcell-audit.json",
        dict(
            previous={f: hashlib.sha256(v).hexdigest() for f, v in source.items()},
            recovered=replay,
            checks=files,
            tolerance="1e-9 absolute plus 1e-12 relative",
        ),
    )


if __name__ == "__main__":
    verify()
