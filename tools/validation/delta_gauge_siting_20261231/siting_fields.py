"""Use just the already-issued model fields. No gauge values, rerun or scoring."""

import json
from datetime import UTC, datetime

import fdmr_py
import numpy as np

from siting_map import require

START = datetime(2026, 12, 31, 7, tzinfo=UTC)
HOURS = np.arange(24) * 3600 + int(START.timestamp())
DAYS = ("2026-12-31", "2027-01-01")
EXPORTS = {"ccw": 191, "cccoldr": 80}


def time_label(epoch):
    return datetime.fromtimestamp(int(epoch), UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def fields(folder, suffix, expected, cols):
    """Sample a full 24-hour common UTC axis only. Check shape, units and order."""
    names = {
        "flow_up": "m3/s",
        "flow_down": "m3/s",
        "area": "m2",
        "level": "m",
        "ec": "uS/cm",
        "export": "m3/s",
        "inflow": "m3/s",
        "withdrawal": "m3/s",
    }
    pieces = {k: [] for k in cols}
    clock = []
    for day in DAYS:
        arr = fdmr_py.read_field_file(str(folder / "delta" / f"{day}{suffix}.fdf"))
        reach, dims, n, layers, count, t, step, items = arr
        require(
            (reach, dims, n, layers, count, step)
            == ("delta" + suffix.replace(".", ":"), 1, expected, 1, 96, 900),
            "Unexpected field file layout",
        )
        order = np.arange(count) * step + t
        take = np.isin(order, HOURS)
        clock.extend(order[take])
        for key, unit, data in items:
            if key in cols:
                require(unit == names[key], "Unexpected field unit")
                pieces[key].append(np.asarray(data).reshape((count, n))[take])
        del arr, items, data
    require(np.array_equal(clock, HOURS), "Incomplete 24-hour issue")
    require(all(len(p) == len(DAYS) for p in pieces.values()), "Missing field")
    return {k: np.vstack(v) for k, v in pieces.items()}


def numbers(a):
    require(len(a) == 24 and np.isfinite(a).all(), "Missing channel sample")
    return [round(float(f(a)), 5) for f in (np.min, np.median, np.max)]


def flow_budget(arrays, geo, node):
    """Net channel influx. Positive while outside water leaves the node."""
    q = np.zeros(len(HOURS))
    matches = []
    for i, e in enumerate(geo["elements"]):
        if node == e["up"]:
            q -= arrays["flow_up"][:, i]
            matches.append(e["id"])
        if node == e["down"]:
            q += arrays["flow_down"][:, i]
            matches.append(e["id"])
    require(len(matches) > 0, "Disconnected export")
    return {"channels": matches, "net_in_m3s": numbers(q)}, q


def node_audit(previous):
    geo = json.loads((previous / "geometry/delta.json").read_bytes())
    idx = json.loads((previous / "index.json").read_bytes())
    require(
        idx["cycle"] == "2026-12-31T01:15Z"
        and idx["version"] == "ours"
        and datetime.fromisoformat(idx["created"]) < START,
        "Wrong earlier cycle",
    )
    slot = {r["id"]: i for i, r in enumerate(geo["nodes"])}
    names = {r["name"]: r["node"] for r in geo["exports"] if r.get("name") in EXPORTS}
    require(names == EXPORTS and len(slot) == len(geo["nodes"]), "Export mismatch")
    water = fields(previous, "", len(geo["elements"]), ["flow_up", "flow_down"])
    aux = fields(
        previous,
        ".nodes",
        len(slot) + len(geo["pools"]),
        ["inflow", "export", "withdrawal"],
    )
    report = {}
    for node in (78, 79, 80, 191, 192):
        record, q = flow_budget(water, geo, node)
        withdrawals = {k: a[:, slot[node]] for k, a in aux.items()}
        for k, data in withdrawals.items():
            record[k + "_m3s"] = numbers(data)
        net = withdrawals["export"] + withdrawals["withdrawal"] - withdrawals["inflow"]
        record["export_hours"] = int((withdrawals["export"] > 0).sum())
        record["unallocated_m3s"] = numbers(q - net)
        report[node] = record
    return {"cycle": idx["cycle"], "created": idx["created"], "nodes": report}


def first_day(issued, net, geo, rows, profiles):
    idx = json.loads((issued / "index.json").read_bytes())
    src = json.loads((issued / "source.json").read_bytes())
    delta = next(r for r in idx["reaches"] if r["id"] == "delta")
    require(
        idx["cycle"] == "2026-12-31T04:45Z"
        and idx["version"] == "ours"
        and int(datetime.fromisoformat(idx["cycle"]).timestamp()) == src["issue"]
        and src["published"] < HOURS[0] <= src["published"] + 3600,
        "Wrong later forecast or publication clock",
    )
    expected = len(net.elem)
    data = fields(issued, "", expected, ["flow_up", "flow_down", "area", "level"])
    ec = fields(issued, ".quality", expected, ["ec"])["ec"]
    budgets = {node: flow_budget(data, geo, node)[0] for node in EXPORTS.values()}
    candidates = {
        (r["site"], r["channel"], r["alternative"]): {"nearest other"}
        for r in rows
        if r["source"] == "overlay"
    }
    for r in profiles:
        if r["source"] == "overlay" and r["shared_with"] is not None:
            k = (r["site"], r["channel"], r["shared_with"])
            candidates.setdefault(k, set()).add("shares section")
    # Both channels at each modeled side intake. Their contrast is not a gauge estimate.
    for name, node in EXPORTS.items():
        a, b = sorted(net.joins[node])
        candidates[(name, a, b)] = {"faces export"}
    records = []
    for (site, j, k), reason in sorted(candidates.items()):
        a, b = net.slots[j], net.slots[k]
        d = ec[:, b] - ec[:, a]
        row = {
            "site": site,
            "channel": j,
            "other": k,
            "reason": " + ".join(sorted(reason)),
            "samples": len(d),
            "median_abs_ec_uScm": numbers(abs(d))[1],
            "max_abs_ec_uScm": numbers(abs(d))[2],
            "median_other_minus_ec_uScm": numbers(d)[1],
        }
        for label, i in [("assigned", a), ("other", b)]:
            q = 0.5 * (data["flow_up"][:, i] + data["flow_down"][:, i])
            x = numbers(ec[:, i])
            row[label + "_min_ec_uScm"], row[label + "_max_ec_uScm"] = x[0], x[2]
            row[label + "_median_area_m2"] = numbers(data["area"][:, i])[1]
            for key, value in zip(("min", "median", "max"), numbers(q), strict=True):
                row[label + "_" + key + "_q_m3s"] = value
        records.append(row)
    # Signed channel flows at junction 121. Positive means away from the junction.
    junction = {}
    for j in net.joins[121]:
        q = (
            data["flow_up"][:, net.slots[j]]
            if net.elem[j]["up"] == 121
            else -data["flow_down"][:, net.slots[j]]
        )
        junction[j] = q
    both = (junction[144] > 0) & (junction[145] > 0)
    split = both & (junction[258] < 0)
    info = {
        "cycle": idx["cycle"],
        "published": time_label(src["published"]),
        "release": idx["release"],
        "version": idx["version"],
        "model_version": idx["model_version"],
        "from": time_label(HOURS[0]),
        "through": time_label(HOURS[-1]),
        "outlet_budget": budgets,
        "channel_flow_away_from_121_m3s": {j: numbers(q) for j, q in junction.items()},
        "both_144_and_145_away_hours": int(both.sum()),
        "both_away_and_258_toward_121_hours": int(split.sum()),
        "opposed_144_145_hours": int((junction[144] * junction[145] < 0).sum()),
        "local_setup": [
            r
            for r in delta["assumptions"]
            if r["input"] in ("starting conductivity", "conductivity at the split")
        ],
    }
    return info, records
