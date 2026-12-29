"""Historical outflow estimate. Only pre-cutoff residuals are exposed to predictions."""

import json
from collections import Counter
from datetime import datetime, timedelta
from urllib.parse import parse_qs, urlsplit

import numpy as np
from admittance import astronomy
from cutoff import digest
from frozen import CUTS
from launches import DATES, ROOT, VAL, read, save

GAUGES = ("11455420", "11337080", "11337190", "11313433")
NAMES = (
    "Sacramento River at Rio Vista",
    "Threemile Slough near Rio Vista",
    "San Joaquin River at Jersey Point",
    "Dutch Slough below Jersey Island Road",
)
CFS = 0.3048**3
DAY = 96
W = 3 * DAY
K = np.convolve(np.convolve(np.ones(96) / 96, np.ones(96) / 96), np.ones(100) / 100)
assert (
    len(K) == 290
    and np.isclose(K.sum(), 1.0)
    and np.isclose(K @ np.arange(290) / 4.0, 36.125)
)


def when(s):
    t = datetime.fromisoformat(s)
    assert t.utcoffset() == timedelta()
    return int(t.timestamp())


def usgs():
    reference = VAL / "bay_reaches_20261229" / "discharge-archive-2026.json"
    hours = read("launches.json")["receipts"]
    allowed = set()
    for q in hours.values():
        allowed.update(range(q["issue"] - 604800, q["issue"] + 900 * (q["n"] + 1), 900))
    manifest = read(reference)
    data = {}
    report = {}
    for key, name in zip(GAUGES, NAMES, strict=True):
        assert manifest[key]["name"] == name
        hits = {}
        conflict = set()
        files = []
        duplicate = 0
        for src in manifest[key]["sources"]:
            if src["file"] not in {
                key + "_2026-" + date + ".json" for date in ("08-04", "09-18", "11-02")
            }:
                continue
            path = ROOT / "build/bay/discharge" / src["file"]
            assert digest(path) == src["sha256"]
            u = urlsplit(src["url"])
            arg = parse_qs(u.query)
            assert u.hostname == "api.waterdata.usgs.gov" and u.scheme == "https"
            assert arg["monitoring_location_id"] == ["USGS-" + key] and arg[
                "parameter_code"
            ] == ["00060"]
            files.append(src["file"])
            d = json.loads(path.read_text())
            assert (
                d["type"] == "FeatureCollection" and len(d["features"]) == src["rows"]
            )
            for row in d["features"]:
                p = row["properties"]
                t = when(p["time"])
                if t not in allowed:
                    continue
                assert (
                    t % 900 == 0
                    and p["monitoring_location_id"] == "USGS-" + key
                    and p["unit_of_measure"] == "ft^3/s"
                )
                assert p["parameter_code"] == "00060" and p["statistic_id"] == "00011"
                rev = when(p["last_modified"]) if p.get("last_modified") else None
                obj = (p["value"], p["approval_status"], str(p["qualifier"] or ""), rev)
                if t in hits:
                    duplicate += 1
                    if obj[:3] != hits[t][:3]:
                        conflict.add(t)
                hits[t] = obj
        assert len(files) == 3
        for t in conflict:
            hits.pop(t)
        status = Counter()
        marks = Counter()
        valid = {}
        for t, (v, state, flag, rev) in hits.items():
            status[state] += 1
            marks[flag or "clear"] += 1
            if flag or v is None or state not in ("Approved", "Provisional"):
                continue
            z = float(v) * CFS
            if np.isfinite(z):
                valid[t] = (z, state == "Approved", rev)
        report[key] = {
            "name": name,
            "files": files,
            "count": len(hits),
            "kept": len(valid),
            "status": dict(status),
            "flags": dict(marks),
            "conflicts": len(conflict),
            "duplicates": duplicate,
        }
        data[key] = valid
    return data, {"reference": digest(reference), "sites": report}


def filtered(v):
    return float(K @ v) if len(v) == 290 and np.isfinite(v).all() else None


def residual(data, end, strict=False):
    t = end - 900 * np.arange(289, -1, -1)
    az = astronomy(t[-W:])
    A = np.column_stack([np.ones(W), az.real, az.imag])
    q = []
    count = []
    godin = []
    edits = []
    for k in GAUGES:
        raw = [data[k].get(int(stamp), (np.nan, False, None)) for stamp in t]
        samples = np.array(
            [value if approved or not strict else np.nan for value, approved, _ in raw]
        )
        v = samples[-W:]
        ok = np.isfinite(v)
        count.append(int(ok.sum()))
        edits.append(
            int(
                sum(
                    rev is not None and rev > end
                    for value, approved, rev in raw[-W:]
                    if approved or not strict
                )
            )
        )
        godin.append(filtered(samples))
        co, _, rank, _ = np.linalg.lstsq(A[ok], v[ok], rcond=None)
        q.append(float(co[0]) if count[-1] >= 0.8 * W and rank == 5 else None)

    def total(v):
        return None if None in v else sum(v)

    return {
        "n": count,
        "edited_after_end": edits,
        "filtered": total(godin),
        "net": total(q),
        "stations": q,
        "through": int(end),
    }


def history_only(data, issue, stop):
    assert issue - 86400 <= stop <= issue
    return {
        key: {t: v for t, v in db.items() if issue - 604800 <= t <= stop}
        for key, db in data.items()
    }


def pair(data, start, strict):
    a = residual(data, start - 900 * W, strict)
    b = residual(data, start, strict)

    def difference(k):
        return None if a[k] is None or b[k] is None else b[k] - a[k]

    return {
        "early": a,
        "recent": b,
        "change": difference("net"),
        "godin_change": difference("filtered"),
    }


def main():
    data, meta = usgs()
    receipt = read("launches.json")
    before = {}
    for c in DATES:
        before[c] = {}
        for cut, n in CUTS.items():
            start = receipt["receipts"][c]["issue"] - n * 900
            earlier = history_only(data, receipt["receipts"][c]["issue"], start)
            before[c][cut] = {
                "clear": pair(earlier, start, False),
                "approved": pair(earlier, start, True),
            }
    save("discharge", {"sources": meta, "history": before})


if __name__ == "__main__":
    main()
