"""Identify bundles and public scope only. Never open any graded observation."""

import hashlib, json, os
from pathlib import Path
from sherman import save

pool = Path(os.environ["POOL"])
data = {}
for item in sorted(pool.iterdir()):
    if item.is_dir() and "package" in item.name:
        p = item / "manifest.json"
        raw = p.read_bytes()
        m = json.loads(raw)
        data[item.name] = dict(
            sha256=hashlib.sha256(raw).hexdigest(),
            kind=m["kind"],
            run=m["source_run"],
            inputs=len(m["files"]),
            disclosure=m["interpretation"],
        )
assert set(data) == {"package-20261204", "nov19-package"}
save("closure-audit.json", data)
