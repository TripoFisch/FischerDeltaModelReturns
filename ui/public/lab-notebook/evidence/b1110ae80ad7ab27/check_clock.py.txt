"""Run all configured tidal publishers against frozen station series."""

import json
import sys
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import fdmr_py
from fdmr_runner import network_run as run
from fdmr_store import Store, Value
from routes import ROOT


def check(p, readings, scratch):
    store = Store()
    for src, site, q, u, rows in readings:
        store.put_values(
            src,
            site,
            q,
            u,
            [Value(t=t, value=v, qualifier=k or "") for t, v, k in rows],
        )
    # Inspect the written files directly. Windows test accounts may lack link privileges.
    with patch.object(run.writer, "swap_link"):
        pub = run.run(p, store, scratch)
    entry = json.loads((pub / "reach.json").read_bytes())
    prev = None
    counts = []
    for day in entry["time"]["days"]:
        clock = None
        for suffix in ("", ".quality", ".nodes", ".links"):
            path = pub / "tidal" / (day + suffix + ".fdf")
            if not path.exists() and suffix == ".links":
                continue
            _, _, _, _, n, t, dt, _ = fdmr_py.read_field_file(str(path))
            if suffix:
                if (t, n, dt) != clock:
                    raise ValueError(path)
            else:
                if t % 900 or dt != 900 or (prev and t != prev) or n > 96:
                    raise ValueError(path)
                prev = t + n * dt
                clock = (t, n, dt)
                counts.append(n)
    if set(counts[1:-1]) != {96} or sum(counts) != len(entry["certainty"]):
        raise ValueError(counts)
    store.close()
    return {
        "records": sum(counts),
        "full_days": len(counts) - 2,
        "dt": entry["run"]["dt_s"],
        "first": counts[0],
        "last": counts[-1],
    }


if __name__ == "__main__":
    results = {}
    with zipfile.ZipFile(sys.argv[1]) as z:
        for f in z.namelist():
            reg = Path(f).stem
            with TemporaryDirectory() as temp:
                results[reg] = check(
                    ROOT / "regions" / reg, json.loads(z.read(f)), Path(temp)
                )
                print(reg, results[reg], flush=True)
    Path(sys.argv[2]).write_text(json.dumps(results, indent=2) + "\n", encoding="utf8")
