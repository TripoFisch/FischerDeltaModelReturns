"""November budget overlap. Read in memory, with no changes to either archived source."""

from __future__ import annotations

import hashlib
import json
import sys
import tarfile
from collections import Counter
from contextlib import closing
from datetime import datetime
from pathlib import Path

import numpy as np
from agency_window import CHECKSUM, DATA, EXTRA
from fdmr_adapters.cdec import to_utc
from source_case import connect, digest, epoch, issues, output, source_keys

ORIGIN = issues()["11-19"]
END = int(datetime.fromisoformat("2026-12-01T08:00:00+00:00").timestamp())
CFS = 0.028316846592
USGS = ("11390500", "11424000", "11425500", "11446500", "11447650")
DIRECT = (*USGS, "FSB")
ADDED = ("GRL", "11421000")
OPERATIONS = ("CDR", "RCS", "FWB")
BASE = {"11390500": -1, "FSB": -1, "11424000": -1, "11425500": 1}
CHANGES = {"CDR": -1, "RCS": 1, "FWB": 1}
HEAD = {"FSB": 1, "GRL": -1, "11421000": -1}
FOOT = {"11425500": -1, "11446500": -1, "11447650": 1}


def archive_rows(rows, site):
    """Strict identities. Reject repeated conflicting knots and preserve all gaps."""
    us = site in USGS
    series = set()
    observed = {}
    conflict = set()
    flags = Counter()
    statuses = Counter()
    invalid = 0
    for r in rows:
        if us:
            reading = datetime.fromisoformat(r["time"])
            if reading.tzinfo is None:
                raise ValueError("Timezone missing")
            t = reading.timestamp()
        else:
            t = to_utc(r["date"])
        if not ORIGIN <= t <= END:
            continue
        if t != int(t):
            raise ValueError("Unexpected subsecond record")
        if us:
            if (
                r["monitoring_location_id"],
                r["parameter_code"],
                r["statistic_id"],
                r["unit_of_measure"],
            ) != ("USGS-" + site, "00060", "00011", "ft^3/s"):
                raise ValueError("USGS series identity")
            series.add(r.get("time_series_id"))
            flag = r.get("qualifier")
            statuses[str(r.get("approval_status"))] += 1
        else:
            if (r["stationId"], r["SENSOR_NUM"], r["units"], r["durCode"]) != (
                site,
                20,
                "CFS",
                "E",
            ):
                raise ValueError("CDEC identity")
            flag = r.get("dataFlag")
        flags[str(flag)] += 1
        try:
            v = float(r["value"])
        except (ValueError, TypeError):
            v = np.nan
        if (
            not (
                flag is None
                or flag == []
                or (isinstance(flag, str) and not flag.strip())
            )
            or not np.isfinite(v)
            or v in (-9999.0, -9998.0, -9997.0)
        ):
            invalid += 1
            v = None
        else:
            v *= CFS
        if t in observed and observed[t] != v:
            conflict.add(t)
        observed[int(t)] = v
    if len(series) > 1:
        raise ValueError("Multiple USGS instruments")
    values = {t: v for t, v in observed.items() if v is not None and t not in conflict}
    return values, {
        "raw": sum(flags.values()),
        "flags": flags,
        "status": statuses,
        "conflict": len(conflict),
        "invalid": invalid,
        "valid": len(values),
        "negative": sum(v < 0 for v in values.values()),
        "off_quarter": sum(t % 900 != 0 for t in values),
    }


def archived():
    if hashlib.sha256(DATA.read_bytes()).hexdigest() != CHECKSUM:
        raise ValueError("Archived snapshot changed")
    raw = {}
    info = {}
    with tarfile.open(DATA) as tar:
        meta = json.load(tar.extractfile("observations/manifest.json"))
        for site in DIRECT + EXTRA:
            key = "november:" + site + (":0" if site in USGS else "")
            matches = [r for r in meta if r["logical_name"] == key]
            if len(matches) != 1:
                raise ValueError("Missing source")
            r = matches[0]
            buf = tar.extractfile("observations/" + r["path"]).read()
            if hashlib.sha256(buf).hexdigest() != r["sha256"]:
                raise ValueError("Archived response mismatch")
            response = json.loads(buf)
            rows = (
                [f["properties"] for f in response["features"]]
                if site in USGS
                else response
            )
            raw[site], info[site] = archive_rows(rows, site)
            info[site].update(sha256=r["sha256"], fetched=r["fetched_at_utc"])
    return raw, info


def gauge_copy(path):
    specs = source_keys()
    values = {}
    info = {}
    with closing(connect(Path(path))) as db:
        for k in DIRECT + ADDED:
            spec = specs[k]
            rows = list(
                db.execute(
                    "SELECT o.t,o.value,o.qualifier,o.fetched_at,s.unit FROM obs o JOIN series s ON o.series_id=s.id WHERE s.site=? AND s.source=? AND s.parameter=? AND o.t BETWEEN ? AND ? ORDER BY o.t",
                    (k, spec["source"], spec["parameter"], ORIGIN, END),
                )
            )
            if len({r[0] for r in rows}) != len(rows) or any(
                r[-1] != "m3/s" for r in rows
            ):
                raise ValueError("Unsupported duplicate or unit")
            values[k] = {t: v for t, v, *_ in rows if v is not None and np.isfinite(v)}
            fetches = [v[3] for v in rows]
            info[k] = {
                "valid": len(values[k]),
                "rows": len(rows),
                "sha256": digest(rows),
                "flags": Counter(str(v[2]) for v in rows),
                "earliest_fetch": epoch(min(fetches)) if rows else None,
                "latest_fetch": epoch(max(fetches)) if rows else None,
            }
    return values, info


def same(a, b):
    shared = sorted(set(a) & set(b))
    delta = np.array([a[t] - b[t] for t in shared])
    return {
        "shared": len(shared),
        "archive_only": len(b) - len(shared),
        "gauge_only": len(a) - len(shared),
        "any_difference": int(np.count_nonzero(delta)),
        "over_one_litre_per_second": int(np.sum(abs(delta) > 0.001)),
        "mean_difference": np.mean(delta) if shared else None,
        "max_abs_difference": np.max(abs(delta)) if shared else None,
    }


def net(signs, series):
    return sum(series[k] * factor for k, factor in signs.items())


def describe(signs, series, step):
    x = net(signs, series)
    radius = 0.05 * sum(np.mean(abs(series[k])) for k in signs)
    return {
        "mean": x.mean(),
        "volume_Mm3": x.sum() * step * 1.0e-6,
        "absolute_rate": abs(x).mean(),
        "opposed_5pct": [x.mean() - radius, x.mean() + radius],
    }


def knots(data, t):
    return np.array([data.get(int(s), np.nan) for s in t])


def mean_pair(x):
    return (x[:-1] + x[1:]) * 0.5


def cases(series, step):
    totals = {
        "above": describe(HEAD, series, step),
        "below": describe(FOOT, series, step),
    }
    for spec, change in (("direct", {}), ("expanded", CHANGES)):
        middle = {**BASE, **change}
        upper = {k: v for k, v in {**middle, **HEAD}.items() if k != "FSB"}
        outer = {k: v for k, v in {**upper, **FOOT}.items() if k != "11425500"}
        a = net(HEAD, series) + net(middle, series)
        b = a + net(FOOT, series)
        err = max(
            np.max(abs(a - net(upper, series))), np.max(abs(b - net(outer, series)))
        )
        if err > 1.0e-9:
            raise ValueError("Interior flow counted twice")
        totals[spec] = {
            "middle": describe(middle, series, step),
            "through_verona": describe(upper, series, step),
            "through_freeport": describe(outer, series, step),
            "closure_max_m3s": err,
        }
    return totals


def run(a, b, step):
    t = np.arange(ORIGIN, END + 1, step)
    inp = {**a, **{k: b[k] for k in OPERATIONS}}
    old = {**inp, **{k: b[k] for k in DIRECT}}
    rows = [
        {k: mean_pair(knots(v, t)) for k, v in panel.items()} for panel in (inp, old)
    ]
    mask = np.isfinite(np.array([v for panel in rows for v in panel.values()])).all(
        axis=0
    )
    fre = np.isfinite(mean_pair(knots(b["FRE"], t)))
    result = {
        "possible": len(mask),
        "common": int(mask.sum()),
        "hours": mask.sum() * step / 3600.0,
        "with_crest": int(np.sum(mask & fre)),
    }
    if not mask.any():
        return result
    low = knots(b["FWB"], t)
    small = (low >= 0) & (low <= 500 * CFS)
    stress = [
        mean_pair(np.where(small, force, low))[mask] for force in (0.0, 500 * CFS)
    ]
    for label, panel in zip(("gauges", "bypass_copy"), rows, strict=True):
        q = {k: v[mask] for k, v in panel.items()}
        result[label] = cases(q, step)
        result[label]["fwb_0_500_cfs_stress"] = [
            net({**BASE, **CHANGES}, {**q, "FWB": values}).mean() for values in stress
        ]
    result["signed_expansion_m3s"] = {
        k: factor * rows[0][k][mask].mean() for k, factor in CHANGES.items()
    }
    return result


def compare(path):
    a, current = gauge_copy(path)
    b, historical = archived()
    return {
        "start": epoch(ORIGIN),
        "end": epoch(END),
        "archive": CHECKSUM,
        "gauge_input": current,
        "other_input": historical,
        "difference": {k: same(a[k], b[k]) for k in DIRECT},
        "quarter": run(a, b, 900),
        "hour": run(a, b, 3600),
    }


if __name__ == "__main__":
    data = compare(sys.argv[1])
    output(data, sys.argv[2])
    for k, r in data["difference"].items():
        print(k, r)
    for name in ("quarter", "hour"):
        r = data[name]
        print(name, r["hours"], r["with_crest"], r.get("signed_expansion_m3s"))
        if "gauges" not in r:
            continue
        for label in ("gauges", "bypass_copy"):
            v = r[label]
            print(
                label,
                v["above"]["mean"],
                v["below"]["mean"],
                v["direct"]["middle"]["mean"],
                v["expanded"]["middle"],
                v["expanded"]["through_verona"]["mean"],
                v["expanded"]["through_freeport"]["mean"],
                v["fwb_0_500_cfs_stress"],
            )
