"""Recompute the two fixed thermometer groups and forecast criteria."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from audit_pondchannels import check_capture, load, tally


def verify(results, key):
    def better(v):
        return bool(v and v[key] < min(v["channel"], v["hold"]))

    a = results["all"]
    cells = {
        "mean": better(a["equal"]),
        "starts": sum(better(v) for v in a["start"].values()) >= 5,
        "sites": sum(better(v) for v in a["site"].values()) * 2 > len(a["site"]),
        "omitted_start": all(better(v) for v in a["omit_start"].values()),
        "omitted_site": all(better(v) for v in a["omit_site"].values()),
        "changes": better(results["changes"]["equal"]),
        "week": better(results["days_8_14"]["equal"]),
    }
    if key == "half":
        cells["local"] = a["equal"][key] < a["equal"]["local"]
    return {"criteria": cells, "passes": all(cells.values())}


def inspect(folder, study="thermfront"):
    f = check_capture(folder, study)
    m = load(ROOT / "pondchannels.json")
    meta = m["details"]
    groups = {"additional": {}, "earlier": {}}
    counts = {"additional": 0, "earlier": 0}
    for d, v in f["issues"].items():
        old = m["issues"][d]
        assert v["issue"] == old["issue"] and v["certified"] == old["certified"]
        assert v["stations"].keys() == {
            s for s, r in meta.items() if r["eligible"] or r["original"]
        }
        for site, row in v["stations"].items():
            peers = row["peers"]
            assert (
                len(set(peers)) == len(peers) >= 3
                and meta[site]["channel"] not in peers
            )
            group = "earlier" if meta[site]["original"] else "additional"
            if group == "additional":
                source = old["stations"][site]
                assert ("bands" in row) == ("bands" in source)
                if "bands" in row:
                    for k, u in source["bands"].items():
                        a = row["bands"][k]
                        if u is None:
                            assert a is None
                        else:
                            assert a["n"] == u["n"]
                            assert a["rmse"]["hold"] == u["rmse"]["hold"]
                            assert a["rmse"]["channel"] == u["rmse"]["control"]
            if "bands" not in row:
                continue
            assert 0 <= row["lag_s"] <= 14400 and row["days"] >= 7 and row["n"] >= 168
            counts[group] += int(row["observed_cycle"])
            groups[group][d, site] = row["bands"]
    out = {}
    for k, r in groups.items():
        fields = next(iter(r.values())).keys()
        stats = {q: tally({key: v[q] for key, v in r.items() if v[q]}) for q in fields}
        out[k] = {
            "complete": counts[k],
            "results": stats,
            "tests": {
                q: verify(stats, q) for q in ("half", "local", "shared", "equilibrium")
            },
        }
    return out


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    f = inspect(ROOT)
    assert f == load(ROOT / "thermfront-checks.json")
    print(
        "Shared trajectory",
        {k: [s for s, t in v["tests"].items() if t["passes"]] for k, v in f.items()},
    )
