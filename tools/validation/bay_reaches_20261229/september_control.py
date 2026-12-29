"""Repeat the public independent-hour water calculation without overlays."""

from pathlib import Path
import hashlib, json, os
import numpy as np
import sys

D = Path(__file__).resolve().parent
A = D.parent / "bay_cadence_20261227"
sys.path.insert(0, str(A))
import advance

p = Path(os.environ["POOL"]) / "frozen-20261204"
r = json.loads((A / "cadence-sep18.json").read_bytes())
w, src, g, first, last, initial, prep = advance.driver.own_water(
    p / "region",
    p / "run",
    p / "run/qual_ec.inp",
    21,
    r["start"],
    end=r["end"],
    warmup_days=7,
    dsstool=p / "runtime/dsstool",
)
actual = advance.water_receipt(w)
fields = {k: v == r["water"][k] for k, v in actual.items()}
print(first, last, fields, flush=True)
i = advance.qd.record_of(g, r["start"])
_, _, tr, _ = advance.qd.run(w, src, g, first, i, [], every=last + 1, start=initial)
state = advance.driver.state_digest(tr)
info = dict(
    water=actual,
    checks=fields,
    start=first,
    end=last,
    origin=i,
    free_origin=state,
    match=state == r["free_origin"],
)
(D / "september-control.json").write_text(json.dumps(info, indent=2) + "\n")
print(state, info["match"])
