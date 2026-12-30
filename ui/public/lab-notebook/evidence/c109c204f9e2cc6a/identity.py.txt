"""Reader audit and independent geometric closure controls."""

import json
import sys
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path

import numpy as np
from bounded import season
from development import event
from discharge import SITE, rows
from fdmr_adapters import usgs
from fdmr_store import Store
from fetch import digest
from paired import combined
from precision import halfstep
from sections import FT

D = Path(__file__).resolve().parent
PRIOR = D.parent / "delta_flood_onset_20261230"
KEY = ("usgs", "11453000")


def write(p, data):
    p.write_text(json.dumps(data, indent=2, allow_nan=False, sort_keys=True) + "\n")


def verify(cache):
    checks = json.loads((PRIOR / "verified.json").read_bytes())["sha256"]
    for name in [
        "inputs.json",
        "discharge.py",
        "development.py",
        "paired.py",
        "bounded.py",
        "simultaneous.py",
        "overflow.py",
        "precision.py",
        "rating.py",
    ]:
        assert checks[name] == digest(PRIOR / name)
    s = json.loads((PRIOR / "inputs.json").read_bytes())["sources"]
    for name in ("height", "sections", "flow"):
        assert digest(cache / (name + ".json")) == s[name]["sha256"]
    return s


class Pages:
    def __init__(self, pages):
        self.given = list(pages)

    def get_json(self, url):
        assert SITE in url
        return {
            "features": self.given.pop(0),
            "links": [{"rel": "next", "href": SITE}] if self.given else [],
        }


def audit(cache, out):
    source = verify(cache)
    raw = json.loads((cache / "sections.json").read_bytes())["features"]
    by_id = {r["id"]: r["properties"] for r in raw}
    assert len(by_id) == len(raw) == 76
    links = {event(r) for r in rows(cache, "flow")}
    assert len(links) == 69 and links == {event(r) for r in rows(cache, "height")} == {
        event(r) for r in rows(cache, "sections")
    }
    visits = len({k[0] for k in links})
    assert visits == 66
    reports = {}
    expected = None
    for label, pages in [
        ("forward", [raw]),
        ("reversed", [raw[::-1]]),
        ("overlap", [raw[:42], raw[35:]]),
    ]:
        db = Store()
        try:
            k = usgs.UsgsAdapter(db, Pages(pages)).fetch_channel_measurements(KEY[1])
            sections = db.channel_components(*KEY)
            assert (
                k
                == len(sections)
                == len(raw)
                == len(db.channel_components(*KEY, history=True))
            )
            assert {r.feature_id for r in sections} == by_id.keys()
            for r in sections:
                p = by_id[r.feature_id]
                assert r.field_visit_id == p["field_visit_id"]
                assert r.measurement_number == str(p["measurement_number"])
                assert r.channel_name == p["channel_name"]
                assert r.observed_utc == datetime.fromisoformat(p["time"]).astimezone(
                    UTC
                ).isoformat(timespec="microseconds")
                assert r.direction == p["channel_location_direction"]
                if p["channel_location_distance"] not in (None, ""):
                    assert p["channel_location_distance_unit"] == "ft"
                    assert r.offset_m == float(p["channel_location_distance"]) * FT
                else:
                    assert r.offset_m is None
                for field, power in [
                    ("flow", 3),
                    ("area", 2),
                    ("width", 1),
                    ("velocity", 1),
                ]:
                    assert getattr(r, field) == float(p["channel_" + field]) * FT**power
            cal = db.channel_measurements(*KEY)
            flagged = db.ambiguous_channel_times(*KEY)
            assert len(flagged) == 7 and len(cal) == 62
            assert {r.t for r in cal}.isdisjoint(flagged)
            state = sections, cal, flagged
            if expected is None:
                expected = state
            assert state == expected
            reports[label] = {
                "incoming": sum(map(len, pages)),
                "retained": k,
                "flags": len(flagged),
                "calibration_count": len(cal),
            }
        finally:
            db.close()
    write(
        out / "reader.json",
        {
            "inputs": source,
            "visits": visits,
            "exact_links": len(links),
            "imports": reports,
        },
    )
    print(reports)


def summarize(pairs):
    def mean(k):
        return float(np.mean([abs(row[k]) for row in pairs]))

    if not pairs:
        return {"n": 0}
    return {
        "n": len(pairs),
        "width_falls": sum(r["dw"] < 0 for r in pairs),
        "area_falls": sum(r["da"] < 0 for r in pairs),
        "mae_hold": mean("da"),
        "mae_integrated": mean("residual"),
        "mean_equiv_m": mean("equivalent_m"),
        **{
            f"in_{k}": sum(r[k] for r in pairs)
            for k in ("envelope", "rounding", "decimetre")
        },
    }


def assess(cache, out):
    verify(cache)
    data = combined(cache)
    channels = {
        (r["measurement_number"], r["channel_name"]): r for r in rows(cache, "sections")
    }
    level = {r["time"]: r for r in rows(cache, "height")}
    result = {}
    for j, label in enumerate(["main", "overflow"]):
        cuts = []
        for i, r in data.items():
            if r["components"] != 2:
                continue
            b = r["parts"][j]
            v = channels[(i, b["name"])]
            cuts.append(
                {
                    "key": i,
                    "date": r["time"][:10],
                    "year": season(r),
                    "rating": r["rating"],
                    "pos": b["position"],
                    "h": r["level"],
                    "w": b["width"],
                    "a": b["area"],
                    "bed": r["level"] - b["area"] / b["width"],
                    "eh": halfstep(level[r["time"]]["value"]) * FT,
                    "ew": halfstep(v["channel_width"]) * FT,
                    "ea": halfstep(v["channel_area"]) * FT**2,
                }
            )
        pairs = []
        for l, r in combinations(sorted(cuts, key=lambda v: v["h"]), 2):
            dh = r["h"] - l["h"]
            dw = r["w"] - l["w"]
            da = r["a"] - l["a"]
            assert dh > 0
            mean_w = (l["w"] + r["w"]) * 0.5
            residual = da - dh * mean_w

            def possible(extra, rounding, dw=dw, da=da, dh=dh, l=l, r=r):
                # Necessary conditions for a fixed submerged cross section.
                # Require a nondecreasing wet width and overlap of area ranges.
                if dw + rounding * (l["ew"] + r["ew"]) < 0:
                    return False
                eh = extra + rounding * (l["eh"] + r["eh"])
                ea = rounding * (l["ea"] + r["ea"])
                lo = max(0.0, dh - eh) * (l["w"] - rounding * l["ew"])
                hi = (dh + eh) * (r["w"] + rounding * r["ew"])
                return da + ea >= lo and da - ea <= hi

            same = bool(l["pos"][0] not in (None, "") and l["pos"] == r["pos"])
            pairs.append(
                {
                    "ends": [l["key"], r["key"]],
                    "dh": dh,
                    "da": da,
                    "dw": dw,
                    "residual": residual,
                    "equivalent_m": residual / mean_w,
                    "same_year": l["year"] == r["year"],
                    "same_position": same,
                    "good": "Poor" not in (l["rating"], r["rating"]),
                    "envelope": possible(0, 0),
                    "rounding": possible(0, 1),
                    "decimetre": possible(0.1, 1),
                }
            )
        groups = {"all": pairs}
        for kind in ("good", "same_position", "same_year"):
            groups[kind] = [r for r in pairs if r[kind]]
        groups["includes_poor"] = [r for r in pairs if not r["good"]]
        scores = {k: summarize(v) for k, v in groups.items()}
        print(label, scores)
        result[label] = {"cuts": cuts, "pairs": pairs, "metrics": scores}
    write(out / "identity.json", result)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    cache, out = map(Path, sys.argv[1:])
    audit(cache, out)
    assess(cache, out)
