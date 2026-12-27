"""Trace the authored catchments against the frozen, post-issue driver inventory."""

from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import median
import sys
import tomllib

from snapshot import JUNCTIONS, DAY, requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HASH = "4244441b84e310eae62fbd91882243b2ee7da9ce4946092d28af5de8119c4262"


def save(name, out):
    p = HERE / (name + ".json")
    if p.exists():
        assert json.loads(p.read_bytes()) == out
    else:
        with p.open("xb") as f:
            f.write((json.dumps(out, allow_nan=False, indent=2, ensure_ascii=False) + "\n").encode())


def load(path):
    blob = path.read_bytes()
    assert hashlib.sha256(blob).hexdigest() == HASH
    return json.loads(gzip.decompress(blob))


def describe(vals):
    v = [x for x in vals if x is not None and math.isfinite(x)]
    return (
        dict(
            n=len(v),
            missing=len(vals) - len(v),
            low=min(v),
            median=median(v),
            high=max(v),
            exact_zeros=v.count(0),
        )
        if v
        else dict(n=0, missing=len(vals))
    )


def inventory(capture):
    rows = {}
    evidence = []
    wanted = {(src, site, q + suffix) for src, site, q, _ in requests() for suffix in ("", "_forecast")}
    for r in capture["drivers"]:
        source, site, q = [r[k] for k in ("source", "site", "quantity")]
        key = source, site, q
        assert key not in rows and key in wanted
        vals = r["readings"]
        rows[key] = vals
        cutoff = capture["captured"]
        end = cutoff + 2 * DAY if q.endswith("_forecast") else cutoff
        assert all(t <= end and f <= cutoff for t, v, f, _, _ in vals)
        item = dict(source=source, site=site, quantity=q, **describe([v[1] for v in vals]))
        if vals:
            times, values, fetch, qual, unit = zip(*vals)
            assert list(times) == sorted(set(times))
            item.update(
                time=[times[0], times[-1]],
                fetched=[min(fetch), max(fetch)],
                units=sorted(set(unit)),
                qualifiers=dict(Counter(v or "unlabelled" for v in qual)),
                max_gap=max((b - a for a, b in zip(times, times[1:])), default=None),
                sha256=hashlib.sha256(json.dumps(vals, separators=(",", ":")).encode()).hexdigest(),
            )
        evidence.append(item)
    assert set(rows) == wanted
    return rows, evidence


def inspect(capture):
    drivers, summary = inventory(capture)
    regions = {}
    for slug in (
        "sf-bay-delta",
        "ny-harbor",
        "puget-sound",
        "columbia",
        "humboldt-bay",
        "mississippi-atchafalaya",
        "venice-lagoon",
        "bosporus",
        "rhine-meuse",
    ):
        path = ROOT / "regions" / slug
        if slug == "sf-bay-delta":
            regions[slug] = dict(kind="separate")
            continue
        cfg = tomllib.loads((path / "tidal.toml").read_text("utf8"))
        reg = tomllib.loads((path / "region.toml").read_text("utf8"))
        # Preserve the original tidal catchment tables after a source change.
        saved = json.loads((HERE / "original.json").read_bytes()).get(slug, {}).get("inputs", {})
        inputs = {}
        for j in cfg["junctions"]:
            sources = saved.get(j["id"], j.get("inflow", []))
            for s in sources if isinstance(sources, list) else [sources]:
                if "catchment" in s:
                    assert j["id"] not in inputs
                    inputs[j["id"]] = s
        assert {j: s["site"] for j, s in inputs.items()} == JUNCTIONS.get(slug, {})
        if not inputs:
            regions[slug] = dict(kind="no tidal catchment")
            continue
        issue = capture["issued"][slug]
        now = issue["now"]
        out = {k: v for k, v in issue.items() if k != "rows"}
        times = [t for t, row in issue["rows"]]
        out.update(complete_grid=times == list(range(now - DAY + 900, now + 2 * DAY + 1, 900)), junctions={})
        for node, s in inputs.items():
            site = s["site"]
            source = s["source"]
            readers = [r for r in reg.get("stations", []) + reg.get("gauges", []) if r["site"] == site]
            route = next((r["catchment"] for r in readers if "catchment" in r), None)
            flow = drivers[source, site, "discharge"]
            future = drivers[source, site, "discharge_forecast"]
            rain = drivers[source, site, "precipitation"]
            base = s["catchment"]["baseflow_m3_s"]
            route_in_window = [v for t, v, *rest in future if now < t <= now + 2 * DAY]
            before = describe([row.get(node) for t, row in issue["rows"] if t <= now])
            after = describe([row.get(node) for t, row in issue["rows"] if t > now])
            noted = any(site in a["how"] and "baseflow (0.0 m3/s)" in a["how"] for a in issue["notes"])
            # Large Rhine flows set the compact file's quantisation interval.
            # Only call a literal zero where the decoded values are exactly zero.
            literal = after["n"] == 192 and after["exact_zeros"] == 192
            item = dict(
                site=site,
                source=source,
                scale=s.get("scale", 1.0),
                tidal_assumptions=s["catchment"],
                routed_assumptions=route,
                source_mismatch=route is not None and route != s["catchment"],
                historical_discharge_rows=len(flow),
                rain_rows=len(rain),
                after_issue_routed=describe(route_in_window),
                before=before,
                after=after,
                zero_baseflow_note=noted,
                literal_zero=literal,
                disconnected=noted and not rain and base > 0 and literal,
                proxy=source == "rws",
            )
            out["junctions"][node] = item
        regions[slug] = out
    return dict(captured=capture["captured"], sha256=HASH, regions=regions, drivers=summary)


if __name__ == "__main__":
    audit = inspect(load(Path(sys.argv[1])))
    save("inventory", audit)
    for slug, region in audit["regions"].items():
        for name, item in region.get("junctions", {}).items():
            print(
                slug,
                name,
                region["complete_grid"],
                item["source_mismatch"],
                item["zero_baseflow_note"],
                item["after"]["median"],
                item["after_issue_routed"].get("median"),
            )
