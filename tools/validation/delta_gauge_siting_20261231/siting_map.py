"""Project declared Delta conductivity locations onto frozen hydraulic paths."""

import csv
from collections import defaultdict
from heapq import heappop, heappush
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np
from pyproj import Transformer
from shapely.geometry import LineString, Point, shape
from shapely.ops import transform

HERE = Path(__file__).resolve().parent
PROJECT = Transformer.from_crs(4326, 26910, always_xy=True)
PRIMARY = ("MDM", "VCU")
EC = "specific_conductance"


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def require(test, message):
    if not test:
        raise ValueError(message)


def turn(line, s, d):
    """Absolute heading change on this path alone. No extrapolation at ends."""
    if s < d or line.length - s < d:
        return None
    a, b, c = (line.interpolate(s + h) for h in (-d, 0, d))
    u, v = b.x - a.x, b.y - a.y
    w, z = c.x - b.x, c.y - b.y
    if min(hypot(u, v), hypot(w, z)) < 1e-6:
        return None
    return round(degrees(atan2(abs(u * z - w * v), u * w + v * z)), 3)


def closest_branch(neighbors):
    """Dijkstra from all forks. Parallel edges are distinct drawn waterways."""
    costs = {}
    queue = [(0.0, n, n) for n in sorted(neighbors) if len(neighbors[n]) >= 3]
    while queue:
        distance, fork, node = heappop(queue)
        if node in costs:
            continue
        costs[node] = (distance, fork)
        for other, length in neighbors[node]:
            heappush(queue, (distance + length, fork, other))
    return costs


class Network:
    def __init__(self, geo, display):
        self.nodes = {
            e["id"]: Point(*PROJECT.transform(e["lon"], e["lat"])) for e in geo["nodes"]
        }
        self.elem = {e["id"]: e for e in geo["elements"]}
        require(len(self.elem) == len(geo["elements"]), "Repeated channel ID")
        self.lines = {}
        self.slots = {}
        self.joins = defaultdict(list)
        self.slips = {}
        neighbors = defaultdict(list)
        for slot, (e, raw) in enumerate(
            zip(geo["elements"], geo["lines"], strict=True)
        ):
            j = e["id"]
            path = transform(PROJECT.transform, LineString(raw))
            require(path.length > 0 and e["end_m"] > e["start_m"], "Empty channel")
            self.lines[j], self.slots[j] = path, slot
            a, b = e["up"], e["down"]
            slip = max(
                path.interpolate(s).distance(self.nodes[n])
                for n, s in ((a, 0), (b, path.length))
            )
            if slip > 1:
                self.slips[j] = round(slip, 2)
            for frm, to in ((a, b), (b, a)):
                self.joins[frm].append(j)
                neighbors[frm].append((to, path.length))
        self.branches = closest_branch(neighbors)
        self.devices = {}
        for key in ("gates", "exports"):
            self.devices[key] = {
                item["name"]: item["node"] for item in geo[key] if "node" in item
            }
        # Only the base display water polygons. Exclude the local marsh projections.
        polys = [f for f in display["geojson"]["features"] if not f["properties"]]
        require(
            len(polys) == 1 and display["scope"] == "display-only",
            "Unexpected map source",
        )
        self.water = transform(PROJECT.transform, shape(polys[0]["geometry"]))

    def branch(self, j, s):
        e, path = self.elem[j], self.lines[j]
        candidates = []
        for node, extra in ((e["up"], s), (e["down"], path.length - s)):
            if node in self.branches:
                cost, fork = self.branches[node]
                candidates.append((cost + extra, fork))
        return min(candidates, default=(None, None))

    def nearest(self, p, skip=None):
        return min((path.distance(p), j) for j, path in self.lines.items() if j != skip)

    def describe(self, site, source, p, j, marker, registration=None):
        e, line = self.elem[j], self.lines[j]
        s = line.project(p)
        offset = line.distance(p)
        ds, alt = self.nearest(p, skip=j)
        branch, fork = self.branch(j, s)
        margin = self.water.boundary.distance(p) * (1 if self.water.covers(p) else -1)
        r = {
            "site": site,
            "source": source,
            "channel": j,
            "slot": self.slots[j],
            "marker_delta_m": round(p.distance(marker), 2),
            "upstream_node": e["up"],
            "downstream_node": e["down"],
            "path_vertices": len(line.coords),
            "path_m": round(line.length, 2),
            "model_length_m": round(e["end_m"] - e["start_m"], 2),
            "model_width_m": e["width_m"],
            "axis_offset_m": round(offset, 2),
            "from_start_m": round(s, 2),
            "to_end_m": round(line.length - s, 2),
            "from_middle_m": round(abs(s - line.length / 2), 2),
            "closest": min((offset, j), (ds, alt))[1],
            "alternative": alt,
            "alternative_m": round(ds, 2),
            "mapped_margin_m": round(margin, 2),
            "branch_node": fork,
            "branch_m": round(branch, 2) if branch is not None else None,
            "register_offset_m": None,
            "register_from_start_m": None,
        }
        if registration is not None:
            require(registration["channel"] == j, "Registration uses another channel")
            fraction = registration["distance"] * 0.3048 / (e["end_m"] - e["start_m"])
            require(0 <= fraction <= 1, "Invalid registered location")
            register = line.interpolate(fraction, normalized=True)
            r["register_offset_m"] = round(p.distance(register), 2)
            r["register_from_start_m"] = round(fraction * line.length, 2)
        for k in [100, 250, 500]:
            r[f"turn_{k}_degrees"] = turn(line, s, k)
        for kind in ("gates", "exports"):
            d, name = min(
                (p.distance(self.nodes[node]), name)
                for name, node in self.devices[kind].items()
            )
            r[kind[:-1]] = name
            r[kind[:-1] + "_m"] = round(d, 2)
        return r


def compare(rows):
    """Use the original controls even when checking an alternative marker."""
    cohort = {r["site"]: r for r in rows if r["source"] == "overlay"}
    controls = [r for name, r in cohort.items() if name not in PRIMARY]
    out = {}
    for measure in [
        "branch_m",
        "turn_100_degrees",
        "turn_250_degrees",
        "turn_500_degrees",
    ]:
        sample = [r[measure] for r in controls if r[measure] is not None]
        low = measure == "branch_m"
        boundary = (
            float(np.quantile(sample, 0.25 if low else 0.75, method="linear"))
            if len(sample) >= 2
            else None
        )

        def flag(value, b=boundary, small=low):
            if b is None or value is None:
                return None
            return value <= b if small else value > 0 and value >= b

        cases = {
            r["site"] + "." + r["source"]: flag(r[measure])
            for r in rows
            if r["site"] in PRIMARY
        }
        out[measure] = {
            "controls": len(sample),
            "quartile": boundary,
            "exposed": cases,
            "both_overlays_exposed": all(
                cases[s + ".overlay"] is True for s in PRIMARY
            ),
        }
    return out


def map_stations(network, prior, overlays, dsm, models):
    # Frozen ledger identities come from the prior mapping study. No observed values.
    records = [r for r in read_csv(prior / "scorecard.csv") if r["parameter"] == EC]
    stations = {r["site"]: r for r in overlays["stations"]}
    coords = {r["site"]: r for r in read_csv(prior / "coordinates.csv")}
    active = {
        (r["kind"], r["site"]): r
        for r in read_csv(prior / "points.csv")
        if r["parameter"] == EC
    }
    history = read_csv(prior / "history.csv")
    require(len(records) == len({r["site"] for r in records}) == 23, "Cohort changed")
    require(not dsm["assimilation"]["use"], "Recheck configuration")
    register = {
        r["site"]: r
        for k in ("stations", "held_out")
        for r in dsm["assimilation"][k]
        if r["parameter"] == EC
    }
    rows = []
    points = {}
    audit = []
    for r in records:
        site, j, slot = r["site"], int(r["current_channel"]), int(r["current_slot"])
        marker = stations[site]
        require(
            network.slots[j] == slot and int(r["starts"]) == 24,
            "Wrong archive or channel order",
        )
        if site in coords:
            require(
                all(float(coords[site][k]) == marker[k] for k in ("lat", "lon")),
                "Marker changed",
            )
        if "model_channel" in marker:
            require(
                marker["model_channel"] == {"reach": "delta", "id": j}, "Unexpected pin"
            )
        a = {
            "site": site,
            "scorecard_slot": int(r["slot"]),
            "inferred_scorecard_id": int(r["channel_if_same_order"]),
            "current_slot": slot,
            "current_channel": j,
            "metadata_checked": int(site in coords),
        }
        for kind, model in models.items():
            row = active[(kind, site)]
            require(
                row["overlay_reproduced"] == "1"
                and int(row["slot"]) == slot
                and int(row["channel"]) == j,
                "Verifier disagrees with overlay",
            )
            require(
                model["elements"][slot]["id"] == j
                and model["elements"][int(r["slot"])]["id"]
                == a["inferred_scorecard_id"],
                "Ordering changed",
            )
            path = transform(PROJECT.transform, LineString(model["lines"][slot]))
            require(
                path.equals_exact(network.lines[j], tolerance=0.01),
                "Drawn path changed",
            )
            group = [
                h
                for h in history
                if h["site"] == site and h["parameter"] == EC and h["kind"] == kind
            ]
            a[kind + "_issues"] = sum(int(h["issues"]) for h in group)
            a[kind + "_slots"] = " ".join(sorted({h["slot"] for h in group}))
        audit.append(a)
        p = Point(*PROJECT.transform(marker["lon"], marker["lat"]))
        points[(site, "overlay")] = (p, j)
        ref = register.get(site)
        if ref and ref["channel"] != j:
            # A disabled historical entry is not an active mapping.
            ref = None
        rows.append(network.describe(site, "overlay", p, j, p, ref))
    for loc in read_csv(HERE / "public.csv"):
        site, key = loc["site"], loc["kind"]
        xy = (float(loc["x"]), float(loc["y"]))
        project = Transformer.from_crs(int(loc["crs"]), 26910, always_xy=True)
        p = Point(*project.transform(*xy))
        if key == "ccwd-intake":
            node = network.devices["exports"][site]
            marker = network.nodes[node]
            _, j = network.nearest(p)
        else:
            marker, j = points[(site, "overlay")]
        require((site, key) not in points, "Conflicting locations")
        points[(site, key)] = (p, j)
        ref = register.get(site)
        rows.append(
            network.describe(
                site, key, p, j, marker, ref if ref and ref["channel"] == j else None
            )
        )
    return rows, points, audit
