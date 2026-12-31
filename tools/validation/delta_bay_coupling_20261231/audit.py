"""Check two forecasts as delivered. No live lookups and no historical substitutions."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from fdmr_plugins.fvcom.flux import edge_normals
from fdmr_runner.bay import crossings
from fdmr_runner.coast import join_parts
from fdmr_runner.native.fields import layout


def require(condition, why):
    if not condition:
        raise ValueError(why)


def utc(t):
    return datetime.fromtimestamp(int(t), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def epoch(stamp):
    return int(datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, report):
    path.write_text(json.dumps(report, indent=2, allow_nan=False, ensure_ascii=False) + "\n")


def stat(x):
    z = np.asarray(x, dtype=float)
    require(z.size and np.isfinite(z).all(), "empty or invalid sample")
    return dict(n=z.size, mean=float(z.mean()), rms=float(np.sqrt(np.mean(z*z))),
                max_abs=float(abs(z).max()), low=float(z.min()), high=float(z.max()))


def volume_diff(t, q):
    used = np.diff(t)
    require(np.all(used > 0), "unordered signal")
    return float(np.sum((q[1:] + q[:-1]) * 0.5 * np.where(used <= 3600, used, 0)))


def plane(g):
    return SimpleNamespace(x=np.asarray(g["x"], float), y=np.asarray(g["y"], float),
                           depth=np.asarray(g["depth_m"], float),
                           tri=np.asarray(g["triangles"], int),
                           edges=g["edges"])


def day(raw):
    d = layout(BytesIO(raw))
    require(d.size == len(raw), "truncated or oversized FDF")
    return d


def read(root):
    return json.loads(root.read_bytes())


class Edition:
    def __init__(self, root):
        self.root = Path(root)
        self.index = read(self.root / "index.json")
        self.reaches = {e["id"]: e for e in self.index["reaches"]}
        self.geometry = {k: read(self.root / "geometry" / (k+".json"))
                         for k in ["delta", "bay", "coast"]}
        self.mesh = {k: plane(self.geometry[k]) for k in ["bay", "coast"]}
        join, = [j for j in self.index["handoffs"] if (j["from"], j["to"]) == ("delta", "bay")]
        require(not join.get("unsupported"), "unsupported crossing")
        self.cuts = crossings(join)
        network = self.geometry["delta"]["elements"]
        self.ids = [network[c["element"]]["id"] for c in self.cuts]
        require(len(set(self.ids)) == len(self.ids), "ambiguous physical channel")
        self.grid = self.mesh["bay"]
        self.seg = segments(self.grid, self.cuts)
        self.receipts = {}

    def series(self, k, fields, family=""):
        times, blocks, files = [], [], {}
        idx = self.reaches[k]
        days = idx["time"]["days"] if family in ("", "quality") else idx[family]["days"]
        stride = idx["time"]["step_s"]
        for name in days:
            filename = name + ("."+family if family else "") + ".fdf"
            raw = (self.root / k / filename).read_bytes()
            d = day(raw)
            require(d.stride == stride and d.elements == idx["elements"] and
                    d.reach == k + (":"+family if family else ""), "wrong FDF")
            require(d.layers == (1 if family in ("", "quality") else len(idx[family]["names"])), "wrong layer count")
            values = []
            for field, unit in fields.items():
                col = d.column(field)
                require(col.unit == unit, "wrong physical unit")
                values.append(col.decode(d.raw(raw, col)))
            blocks.append(np.stack(values, axis=1))
            times.extend(d.times)
            files[filename] = sha(raw)
        require(np.all(np.diff(times) == stride), "forecast gap or duplicate step")
        self.receipts[k + ("."+family if family else "")] = files
        return np.array(times, dtype=np.int64), np.concatenate(blocks)

    def network(self):
        t, flow = self.series("delta", {"flow_up": "m3/s", "flow_down": "m3/s"})
        q = []
        for c in self.cuts:
            i, f = c["element"], c["at"]
            require(0 <= f <= 1 and c["inside"] in {"up", "down"}, "bad cut")
            up, down = flow[:, :, 0, i].astype(float).T
            q.append((up*(1-f) + down*f) * (1 if c["inside"] == "down" else -1))
        q = np.array(q).T
        require(np.isfinite(q).all(), "incomplete cut values")
        return t, q

    def water(self, k):
        t, v = self.series(k, {"u": "m/s", "v": "m/s", "level": "m"})
        require(np.isfinite(v).all(), "invalid water")
        return t, v[:, :, 0, :]


def segments(mesh, cuts):
    xy = np.stack([mesh.x, mesh.y], axis=1)
    centres = xy[mesh.edges["delta"]].mean(axis=1)
    sites = np.array([[c["x"], c["y"]] for c in cuts])
    d = np.linalg.norm(centres[:, None, :] - sites, axis=-1)
    require((np.sum(d == d.min(axis=1)[:, None], axis=1) == 1).all(), "ambiguous midpoint")
    return d.argmin(axis=1)


def match(left, right):
    require(epoch(left.index["cycle"]) == epoch(right.index["cycle"]) and
            left.index["publication_token"] == right.index["publication_token"] and
            left.index["created"] == right.index["created"] and
            left.index["region"] == right.index["region"], "different cycles")
    require(set(left.ids) == set(right.ids), "different channel sets")
    order = [right.ids.index(v) for v in left.ids]
    for a, b in zip(left.cuts, (right.cuts[i] for i in order), strict=True):
        x = left.geometry["delta"]["elements"][a["element"]]
        y = right.geometry["delta"]["elements"][b["element"]]
        require(all(a[k] == b[k] for k in ("inside","at","x","y")) and
                all(x[k] == y[k] for k in ("id","up","down")), "inconsistent cut")
    for k in ["bay", "coast"]:
        require(left.geometry[k] == right.geometry[k], "receiver geometry differs")
    require(np.array_equal(left.seg, np.asarray(order).argsort()[right.seg]), "different ownership")
    return order


def outward(mesh, edge, fields, exact=False):
    """Midpoint convention, plus the exact integral of two linear fields if fully wet."""
    e = edge_normals(mesh, edge)
    a, b = e[:, :2].astype(int).T
    nx, ny = e[:, 2:].T
    u, v, level = fields.astype(float).transpose(1, 0, 2)
    h = level + mesh.depth
    va, vb = u[:, a]*nx + v[:, a]*ny, u[:, b]*nx + v[:, b]*ny
    ha, hb = h[:, a], h[:, b]
    q = (va + vb) * np.maximum(ha + hb, 0) / 4
    if exact:
        require((ha > 0).all() and (hb > 0).all(), "mixed wet edge")
        q += (va-vb)*(ha-hb)/12
    return q


def aggregate(flux, groups, n):
    require(groups.min() >= 0 and groups.max() < n, "invalid ownership")
    return flux @ np.eye(n)[groups]


def seam(bay, coast, segment_m):
    def keys(mesh, label):
        coords = np.c_[mesh.x, mesh.y]
        return [tuple(sorted(map(tuple, coords[pair]))) for pair in mesh.edges[label]]
    source, receiver = keys(bay, "coast"), keys(coast, "bay")
    require(len(set(source)) == len(source) == len(set(receiver)) == len(receiver)
            and set(source) == set(receiver), "unmatched shared edge")
    order = [source.index(e) for e in receiver]
    en = edge_normals(bay, bay.edges["coast"])[order]
    ec = edge_normals(coast, coast.edges["bay"])
    require(np.array_equal(en[:, 2:], -ec[:, 2:]), "seam normals not opposed")
    coast.join = np.asarray(coast.edges["bay"], int)
    coast.open = np.asarray(coast.edges["open"], int)
    groups, _ = join_parts(coast,segment_m)
    return order, groups


def subset(a, b):
    t, i, j = np.intersect1d(a, b, return_indices=True)
    require(len(t) > 0 and (np.diff(t) > 0).all(), "no common times")
    return t, i, j


def windows(t, issue):
    age = t - issue
    return {"history": age <= 0, "first48": (age > 0) & (age <= 48*3600),
            "days3to7": (age > 48*3600) & (age <= 7*86400),
            "days8to14": (age > 7*86400) & (age <= 14*86400),
            "forecast": (age > 0) & (age <= 14*86400)}


def contrast(t, a, b):
    return {"reference": stat(a), "ours": stat(b), "ours_minus_reference": stat(b-a),
            "opposite_sign": int(np.sum(a*b < 0)), "volume_change_m3": volume_diff(t, b-a)}


def shared_inputs(root):
    d, s = Edition(root), Edition(root / "versions/ours")
    order = match(d, s)
    tx, x = d.network()
    ty, y = s.network()
    tn, i, j = subset(tx, ty)
    x, y = x[i], y[j][:, order]
    dt, b = d.water("bay")
    ct, c = d.water("coast")
    hourly, h, i = subset(tn, dt)
    t, k, j = subset(hourly, ct)
    require(np.array_equal(t, dt[i[k]]) and np.array_equal(t, tn[h[k]]), "off-grid support")
    clocks = {r: epoch(d.reaches[r]["now"]) for r in ("delta", "bay", "coast")}
    clocks.update(variant_delta=epoch(s.reaches["delta"]["now"]),
                  issue=epoch(d.index["now"]), created=epoch(d.index["created"]))
    return d, s, clocks, tn, x, y, t, h[k], b[i[k]], c[j]


def run(root):
    d, s, clocks, tn, q0, q1, t, h, b, c = shared_inputs(root)
    issue = max(clocks.values())
    audit = {"clocks": {k: utc(v) for k,v in clocks.items()},
             "sources": {ed.index["version"]: ed.reaches["delta"]["flow_source"] for ed in (d,s)},
             "time_support": {}, "shared_fields": {}, "crossings": [], "windows": {}}
    for k in ("bay", "coast"):
        for family in ("", ".views", ".layers"):
            def collect(ed):
                return {f.name: sha(f.read_bytes()) for f in (ed.root/k).glob("????-??-??"+family+".fdf")}
            old, new = collect(d), collect(s)
            audit["shared_fields"][k+family] = {"days": len(old), "identical": old==new,
                                                   "aggregate_sha256": sha(json.dumps(old, sort_keys=True).encode())}
    for ed in (d,s):
        for k in ("delta","bay","coast"):
            days = ed.reaches[k]["time"]["days"]
            first, last = days[0], days[-1]
            audit["time_support"][ed.index["version"]+"."+k] = [first,last]
    require(audit["shared_fields"]["bay"]["identical"], "different Bay files, trace separately")
    bay, sea = d.grid, d.mesh["coast"]
    plan = d.reaches['coast']['join_correction']
    require(plan['method']=='section-discharge-v1', 'unexpected coast coupling')
    order, group = seam(bay, sea,plan['segment_m'])
    require(len(set(group))==plan['crossing_count'], 'inconsistent coastal grouping')
    actual = -aggregate(outward(bay, bay.edges["delta"], b), d.seg, len(d.ids))
    a, z = q0[h], q1[h]
    try:
        p1 = -aggregate(outward(bay, bay.edges["delta"], b, exact=True), d.seg, len(d.ids))
    except ValueError:
        p1 = None
    into = -outward(sea, sea.edges["bay"], c)
    out = outward(bay, bay.edges["coast"], b)[:,order]
    transfer = aggregate(out-into, group, int(group.max()+1))
    nmask, hmask = windows(tn, issue), windows(t, issue)
    nmask["mixed_vintage"] = (tn>min(clocks.values())) & (tn<=issue)
    hmask["mixed_vintage"] = (t>min(clocks.values())) & (t<=issue)
    audit["cutoff"] = utc(issue)
    audit["common_times"] = {"quarter_hour":[utc(tn[0]),utc(tn[-1]),len(tn)],"hour":[utc(t[0]),utc(t[-1]),len(t)]}
    audit["seam"] = {"segment_m": plan["segment_m"], "reciprocal_edges": len(order), "sections": int(group.max()+1)}
    for label, m in hmask.items():
        mn = nmask[label]
        audit["windows"][label] = {
            "native_total": contrast(tn[mn], q0[mn].sum(1), q1[mn].sum(1)),
            "hourly_total": contrast(t[m], a[m].sum(1), z[m].sum(1)),
            "against_reference": stat((actual-a)[m].sum(1)),
            "against_ours": stat((actual-z)[m].sum(1)),
            "all_mouths_reference": stat((actual-a)[m]),
            "all_mouths_ours": stat((actual-z)[m]),
            "coast_section_mismatch": stat(transfer[m]), "coast_edge_mismatch": stat((out-into)[m]),
            "coast_net_mismatch": stat(transfer[m].sum(1)),
            "exact_minus_midpoint": stat((p1-actual)[m]) if p1 is not None else None}
    active = np.bincount(d.seg, minlength=len(d.ids))
    for k, channel in enumerate(d.ids):
        mouth = {"id":channel,"edges":int(active[k]),"inside":d.cuts[k]["inside"],
                 "lon":d.cuts[k].get("lon"),"lat":d.cuts[k].get("lat")}
        for label in ("history","first48","days3to7","days8to14","forecast"):
            mn, m = nmask[label], hmask[label]
            mouth[label] = {"native":contrast(tn[mn], q0[mn, k], q1[mn,k]),
                            "hourly":contrast(t[m], a[m,k], z[m,k]),
                            "against_reference":stat((actual-a)[m,k]), "against_ours":stat((actual-z)[m,k])}
        audit["crossings"].append(mouth)
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cycle",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    result = run(args.cycle)
    save(args.output, result)
    print(result["common_times"],result["shared_fields"]["bay"])
