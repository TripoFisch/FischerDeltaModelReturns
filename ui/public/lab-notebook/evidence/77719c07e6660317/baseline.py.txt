"""Earlier control with the same visibility rules. Exclude tied land/water cells."""

import json
import numpy as np
from imagery import HERE, labels, transitions, digest
from catalog import cache, root, scenes, url, autumn

assert autumn
report = dict(catalog=url, catalog_sha256=digest(cache), earlier=[], transition={})
selected = None
for item in sorted(scenes, key=lambda s: s["properties"]["datetime"]):
    row, value = labels(item, untied=True)
    report["earlier"].append(row)
    if row["sufficient"]:
        selected = row["acquisition"][:10], value

original = json.loads((HERE / "imagery.json").read_bytes())
current = json.loads((root / "catalog.json").read_bytes())["features"]
rows = {}
for item in current:
    day = item["properties"]["datetime"][:10]
    row, value = labels(item, untied=True)
    assert row in original["scenes"]
    rows[day] = value

if selected is not None:
    early_day, early = selected
    report["control"] = early_day
    for mid in [original["dates"]["after_breach"], "1986-03-21"]:
        for name, array in [
            (early_day, early),
            ("1986-02-01 partial only", rows["1986-02-01"]),
        ]:
            a = np.stack([array, rows[mid], rows[original["dates"]["late"]]])
            key = name + " to " + mid + " to " + original["dates"]["late"]
            report["transition"][key] = transitions(a)
            print(key, report["transition"][key])
(HERE / "baseline.json").write_text(
    json.dumps(report, indent=2, allow_nan=False) + "\n"
)
