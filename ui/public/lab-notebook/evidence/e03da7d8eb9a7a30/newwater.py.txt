"""Check source and geographic independence before viewing forecast error."""

import json
import os
import tomllib
from collections import Counter
from contextlib import closing
from pathlib import Path

import shapely as sh
from chainage import UTM, points
from pondchannels import ARCHIVE, connect, digest
from pondsites import stations

ROOT = Path(__file__).resolve().parent
REGION = ROOT.parents[2] / "regions/sf-bay-delta"
PRIOR = ROOT.parent / "heat216_weather_20261230"
EARLY = ROOT.parent / "heat216_residence_20261230"
SKY = json.loads((PRIOR / "skyspan.json").read_bytes())["issues"]
LAYOUT = json.loads((EARLY / "pondchannels.json").read_bytes())["details"]


def screened(conn, key, first, last):
    rows = list(
        conn.execute(
            """
        SELECT o.t,o.value,o.qualifier,s.unit,o.fetched_at
        FROM obs o JOIN series s ON s.id=o.series_id
        WHERE s.source=? AND s.site=? AND s.parameter='water_temperature'
        AND o.t BETWEEN ? AND ? ORDER BY o.t
        """,
            (*key, int(first), int(last)),
        )
    )
    times = Counter(r[0] for r in rows)
    valid = {}
    invalid = Counter()
    for t, y, flag, unit, fetch in rows:
        if unit != "degC":
            raise ValueError("Unexpected units")
        if times[t] != 1:
            invalid["duplicate"] += 1
        elif flag or y is None or not -2 <= y <= 45:
            invalid["flag_or_range"] += 1
        elif t % 900:
            invalid["off_grid"] += 1
        else:
            valid[t] = (float(y), fetch)
    return valid, {"raw": len(rows), "valid": len(valid), "excluded": dict(invalid)}


def flags(conn, key, clock):
    t = clock["issue"]
    before, p0 = screened(conn, key, t - 7 * 86400 + 900, t)
    after, p1 = screened(conn, key, t + 900, t + clock["common_s"])
    latest = max(before) if before else None
    age = t - latest if latest is not None else None
    n_days = len({h // 86400 for h in after})
    earlier_hours = len({(t - h) // 3600 for h in before})
    return {
        "prior": p0,
        "later": p1,
        "age": age,
        "prior_hours": earlier_hours,
        "verified_latest_receipt": bool(
            latest and before[latest][1] and before[latest][1] <= t
        ),
        "dates": n_days,
        "usable": bool(
            age is not None and age <= 14400 and len(after) >= 168 and n_days >= 7
        ),
    }


def run():
    gauges = Path(os.environ["REF"])
    assert digest(gauges) == ARCHIVE
    metadata = tomllib.loads((REGION / "dsm2.toml").read_text())
    boundary = {(r["source"], r["site"]) for r in metadata["temperature"]["water"]}
    previous = {r["channel"] for r in LAYOUT.values()}
    direct, structures = stations()
    db_archive = Path(os.environ["OPTICS_MAP"])
    axes, lengths = points(db_archive)
    refs = {"thermometers": ARCHIVE, "geometry": digest(db_archive)}
    refs.update(
        {s: digest(REGION / s) for s in ("region.toml", "overlays.toml", "dsm2.toml")}
    )
    counts = Counter()
    evidence = {}
    names = {}
    for tab in ("region.toml", "overlays.toml"):
        cfg = tomllib.loads((REGION / tab).read_text())
        for r in cfg["stations"]:
            source = r.get("source", cfg.get("default_source"))
            names[source, r["site"]] = r.get("name", "")
    with closing(connect(gauges)) as conn:
        keys = conn.execute(
            "SELECT DISTINCT source,site FROM series WHERE parameter='water_temperature' AND unit='degC' ORDER BY source,site"
        ).fetchall()
        for k in keys:
            label = ":".join(k)
            if k[0] == "cdec" and k[1] in LAYOUT:
                counts["prior"] += 1
                continue
            if k not in direct:
                counts["structure_only" if k in structures else "unlocated"] += 1
                continue
            if len(direct[k]) != 1:
                counts["conflict"] += 1
                continue
            p = next(iter(direct[k]))
            gauge = sh.Point(*UTM(*p))
            (a, code), (b, other) = sorted(
                (path.distance(gauge), i) for i, path in axes.items()
            )[:2]
            axis = axes[code]
            along = axis.project(gauge)
            reason = []
            if a > 100:
                reason.append("distance")
            if b - a < 100:
                reason.append("competing")
            if min(along, axis.length - along) < 100:
                reason.append("junction")
            if code in previous:
                reason.append("prior_channel")
            if k in boundary:
                reason.append("driver")
            # The two archives at Freeport describe the same river inlet.
            if k == ("usgs", "11447650") and ("cdec", "FPT") in boundary:
                reason.append("driver_location")
            data = {
                "site": names.get(k, ""),
                "xy": p,
                "channel": code,
                "along": along,
                "length": float(axis.length),
                "hydraulic_m": along / axis.length * lengths[code],
                "distance": float(a),
                "other": other,
                "runner_up": float(b),
                "reasons": reason,
            }
            evidence[label] = data
            if reason:
                counts["screened_out"] += 1
                continue
            counts["candidate"] += 1
            data["starts"] = {d: flags(conn, k, clock) for d, clock in SKY.items()}
    info = {
        "sources": refs,
        "total": len(keys),
        "counts": dict(counts),
        "previous": sorted(previous),
        "boundaries": sorted(":".join(k) for k in boundary),
        "locations": evidence,
    }
    (Path(os.environ["U"]) / "newwater.json").write_text(
        json.dumps(info, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    run()
