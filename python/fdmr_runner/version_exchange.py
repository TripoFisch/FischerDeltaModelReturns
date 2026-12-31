"""Pass only a new network's discharge increment through shared current fields.

The original mesh already includes the reference network. Preserve its residual
and tidal solution. Transfer the change at each mouth, then the *increment*
at every paired coastal edge. This is a one-way, depth-uniform water correction.
It does not rerun the sea model, reissue any scalar prediction or alter history.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from .native.fields import layout
from .native.reach import Reach


def _check(ok, message):
    if not ok:
        raise ValueError(f"version exchange: {message}")


def dependency(region, index: dict, changed: set[str]) -> tuple[str, str, str] | None:
    """Require the same network -> receiving mesh -> coastal mesh in both descriptions."""
    entries = {r["id"]: r for r in index["reaches"]}

    def links(joins, predicate):
        return [(h["from"], h["to"]) for h in joins if predicate(h)]

    def attached(h):
        return (h["from"] in changed and entries.get(h["from"], {}).get("network")
                and entries.get(h["to"], {}).get("dims") == 2)

    declared = links(region.handoffs, attached)
    issued = links(index.get("handoffs", []), lambda h: attached(h) or
                   (h["from"] in changed and ("cuts" in h or "junctions" in h)))
    if not declared and not issued:
        return None
    _check(len(declared) == 1 and issued == declared, "ambiguous network handoff")
    net, bay = issued[0]
    outlets = links(region.handoffs, lambda h: h["from"] == bay)
    shared = links(index["handoffs"], lambda h: h["from"] == bay and h.get("meshes"))
    _check(len(shared) == 1 and shared == outlets, "no unique coastal receiver")
    coast = shared[0][1]
    _check(entries[coast]["dims"] == 2 and len({net, bay, coast}) == 3
           and not {bay, coast} & changed, "requires two shared receivers")
    return net, bay, coast


def _epoch(value):
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    _check(instant.tzinfo is not None and not instant.microsecond, "uncertain timestamp")
    return int(instant.timestamp())


def _utc(t):
    return datetime.fromtimestamp(int(t), timezone.utc).isoformat().replace("+00:00", "Z")


def _join(index, left, right):
    join, = (h for h in index["handoffs"] if h["from"] == left and h["to"] == right)
    _check(not join.get("unsupported"), "unsupported crossing")
    return join


def _samples(reach, names, times):
    """Exact times only. Never extrapolate bank lines, tides or delayed issues."""
    seen = np.zeros(len(times), bool)
    values = np.empty((len(times), len(names), reach.entry["elements"]), dtype=np.float32)
    for day in reach.days.values():
        if day.group != "flow":
            continue
        f = day.layout
        _check(f.layers == 1 and f.version == 1, "requires single-layer FDF1 carrier")
        _, rows, take = np.intersect1d(f.times, times, return_indices=True)
        if len(take):
            raw = day.path.read_bytes()
            for j, (name, unit) in enumerate(names.items()):
                field = f.column(name)
                _check(field.unit == unit, "incompatible units")
                values[take, j] = field.decode(f.raw(raw, field)[rows, 0])
            seen[take] = True
    _check(seen.all(), f"incomplete clocks in {reach.id}")
    return values


def _donor(network, join, t):
    from .bay import crossings

    flow = _samples(network, {"flow_up": "m3/s", "flow_down": "m3/s"}, t)
    cuts, signals = {}, []
    for cut in crossings(join):
        i, at, side = cut["element"], cut["at"], cut["inside"]
        _check(0 <= i < flow.shape[-1] and 0 <= at <= 1 and side in {"up", "down"}, "invalid cut")
        e = network.geometry["elements"][i]
        identity = e["id"]
        _check(identity not in cuts and np.isfinite([cut["x"], cut["y"]]).all(), "ambiguous cut")
        cuts[identity] = (e["up"], e["down"], side, at, cut["x"], cut["y"])
        up, down = flow[:, :, i].astype(float).T
        signals.append(((1-at)*up + at*down) * (1 if side == "down" else -1))
    _check(cuts and np.isfinite(signals).all(), "missing discharge")
    return cuts, np.stack(signals, axis=1)


def _mouths(mesh, provider, cuts, correction):
    sites = np.array([p[-2:] for p in cuts.values()])
    centres = np.column_stack((mesh.x, mesh.y))[mesh.edges[provider]].mean(axis=1)
    d = np.linalg.norm(centres[:, None] - sites, axis=2)
    _check(((d == d.min(axis=1)[:, None]).sum(axis=1) == 1).all(), "ambiguous edge")
    groups = np.argmin(d, axis=1)
    sizes = {k: int((groups == i).sum()) for i, k in enumerate(cuts)}
    _check(correction["method"] == "hourly depth-weighted potential flow with conservative boundary velocities",
           "unrecognized reference pressure solve")
    original = correction["crossings"]
    _check(not correction.get("crossings_without_edges") and min(sizes.values()) > 0 and
           len(original) == len(cuts) and sizes == {s["channel"]: s["edges"] for s in original},
           "mouths differ from reference pressure solve")
    return groups


def _shared(bay, coast, bay_name, coast_name, join):
    from fdmr_plugins.fvcom.flux import edge_normals

    def table(mesh, side):
        xy = np.column_stack((mesh.x, mesh.y))
        return [tuple(sorted(map(tuple, xy[pair]))) for pair in mesh.edges[side]]

    a, b = table(bay, coast_name), table(coast, bay_name)
    _check(join["meshes"] and len(a) == len(b) == len(set(a)) == join["edges"] == join["shared"]
           and set(a) == set(b), "incomplete coastal seam")
    lookup = {k: i for i, k in enumerate(a)}
    order = np.array([lookup[k] for k in b])
    out = edge_normals(bay, bay.edges[coast_name])[order, 2:]
    back = edge_normals(coast, coast.edges[bay_name])[:, 2:]
    _check(np.array_equal(out, -back), "inconsistent seam orientation")
    return order


def _mesh(r, inlet, outlet):
    g = r.geometry
    _check({k for k, edges in g["edges"].items() if edges} == {inlet, outlet}, "unexpected outlet")
    return SimpleNamespace(tri=r.mesh.triangles, x=r.mesh.xy[:, 0], y=r.mesh.xy[:, 1],
                           depth=np.asarray(g["depth_m"]), edges=g["edges"])


def _transport(mesh, face, depth, du, roundoff):
    """Normal discharge and maximal change due to half a float32 spacing per component."""
    from fdmr_plugins.fvcom.flux import edge_normals

    normals = edge_normals(mesh, mesh.edges[face])
    i, j = normals[:, :2].astype(int).T
    _check((depth[:, i] > 0).all() and (depth[:, j] > 0).all(), "dry handoff edge")
    weight = (depth[:, i] + depth[:, j]) / 4.
    nx, ny = normals[:, 2:].T

    def integrate(field, x, y):
        return weight * ((field[:, 0, i] + field[:, 0, j]) * x + (field[:, 1, i] + field[:, 1, j]) * y)

    return integrate(du, nx, ny), integrate(roundoff, abs(nx), abs(ny))


def _round_outlet(mesh, depth, old, du, target):
    """Choose bracketing float32 values at interior open-boundary nodes.

    Deep, wide faces magnify independent nearest rounding into a measurable
    residual. A second bracketing value is eligible only when it improves
    the net. No land or paired-seam velocity participates in this rounding.
    """
    from fdmr_plugins.fvcom.flux import edge_normals
    from fdmr_plugins.fvcom.mesh import boundary_edges

    en = edge_normals(mesh, mesh.edges["open"])
    a, b = en[:, :2].astype(int).T
    weights = np.zeros_like(du)
    area = (depth[:, a] + depth[:, b]) * .25
    for k, (i, j) in enumerate(zip(a, b, strict=True)):
        effect = area[:, k, None] * en[k, 2:]
        weights[:, :, i] += effect
        weights[:, :, j] += effect
    open_pairs = {tuple(sorted(e)) for e in mesh.edges["open"]}
    away = {v for e in boundary_edges(mesh.tri) if tuple(sorted(e)) not in open_pairs for v in e}
    count = np.bincount(np.r_[a, b], minlength=old.shape[-1])
    count[list(away)] = 0
    eligible = np.where(count == 2)[0]
    ideal = old + du
    nearest = ideal.astype("<f4")
    actual = nearest.astype(float) - old
    residual = (weights * actual).sum((1, 2)) - target.sum(1)
    slots = nearest[:, :, eligible]
    direction = np.sign(ideal[:, :, eligible] - slots)
    alternate = np.nextafter(slots, np.where(direction > 0, np.float32(np.inf), np.float32(-np.inf)))
    moves = (alternate.astype(float) - slots) * weights[:, :, eligible]
    # The old field is float32. Rounding the difference in that precision
    # and then adding it can jump over both neighbours on a flow reversal.
    start = old[:, :, eligible].astype(float)
    alternative_increment = alternate.astype(float) - start
    realized = (start + alternative_increment).astype("<f4")
    moves[(direction == 0) | (realized != alternate)] = 0
    edits = 0
    for i, r in enumerate(residual):
        remaining = moves[i]
        while remaining.size:
            k = int(np.argmin(abs(r + remaining)))
            if abs(r + remaining.flat[k]) >= abs(r):
                break
            j, l = np.unravel_index(k, remaining.shape)
            n = eligible[l]
            du[i, j, n] = alternative_increment[i, j, l]
            r += remaining[j, l]
            remaining[j, l] = 0
            edits += 1
    return edits


def _advance(mesh, inlet, outlet, groups, t, fields, target):
    from fdmr_plugins.fvcom.correct import match_crossings

    _check(np.isfinite(fields).all(), "invalid background current or level")
    zero = np.zeros(len(mesh.x))
    water = {int(ts): {"u": zero, "v": zero, "level": v[2]} for ts, v in zip(t, fields, strict=True)}
    solution = match_crossings(mesh, mesh.edges[inlet], mesh.edges[outlet],
                               np.zeros((target.shape[1], 2)), water, t, t, target, seg=groups)
    du = np.stack([[solution["data"][ts][k] for k in ("u", "v")] for ts in t]).astype(float)
    old = fields[:, :2]
    depth = fields[:, 2] + mesh.depth
    edits = _round_outlet(mesh, depth, old, du, target) if outlet == "open" else 0
    new = (old + du).astype("<f4")
    applied = new.astype(float) - old
    wave = np.sqrt(9.81 * np.maximum(depth, 0))
    faster = (np.hypot(old[:, 0], old[:, 1]) < wave) & (np.hypot(new[:, 0], new[:, 1]) >= wave)
    added = np.hypot(*applied.transpose(1, 0, 2))
    _check(np.isfinite(new).all() and not faster.any() and
           not ((added > 0) & (added >= wave)).any(), "dry or critical velocity change")
    roundoff = np.spacing(abs(new)).astype(float) * .5
    incoming, bound = _transport(mesh, inlet, depth, applied, roundoff)
    outgoing, _ = _transport(mesh, outlet, depth, applied, roundoff)
    owner = np.eye(target.shape[1])[groups]
    miss = -incoming @ owner - target
    balance = (outgoing.sum(1) - target.sum(1))
    _check((abs(miss) <= .01 + 2e-6*abs(target) + bound @ owner).all(), "inlet budget")
    _check((abs(balance) <= .01 + 2e-6*abs(target.sum(1))).all(), "outlet budget")
    return du, outgoing, {
        "ocean_rounding_adjustments": edits,
        "max_inlet_error_m3_s": float(abs(miss).max()),
        "max_net_outlet_error_m3_s": float(abs(balance).max()),
        "max_increment_m_s": float(added.max()),
    }


def _prepare(reach, t, increment, scratch):
    """Check every file before replacing any link in the disposable edition."""
    files = []
    for day in reach.days.values():
        f = day.layout
        if day.group not in {"flow", "views"}:
            continue
        _check(f.version == 1, "unsupported velocity carrier")
        _, rows, take = np.intersect1d(f.times, t, return_indices=True)
        if not len(take) or not np.any(increment[take]):
            continue
        raw = day.path.read_bytes()
        components = []
        for j, name in enumerate(("u", "v")):
            field = f.column(name)
            values = field.decode(f.raw(raw, field)).copy()
            values[rows] = values[rows] + increment[take, j, None]
            components.append(values)
        encoded = f.replace_velocities(raw, *components)
        checked = layout(BytesIO(encoded))
        for old in f.columns:
            new = checked.column(old.name)
            values = checked.raw(encoded, new)
            if old.name in {"u", "v"}:
                expected = components[0 if old.name == "u" else 1]
                _check(not new.quantized and values.tobytes() == expected.tobytes(), "velocity encoding")
            else:
                _check(values.tobytes() == f.raw(raw, old).tobytes(), "non-velocity column changed")
        temporary = scratch / (reach.id + "-" + day.path.name)
        temporary.write_bytes(encoded)
        files.append((temporary, day.path))
    return files


def _window(start, issue, cutoff, stride):
    """Protect all earlier rows, cover the final public interpolation bracket."""
    first = start + ((cutoff - start) // stride + 1) * stride
    end = issue + 14 * 86400
    last = start + ((end - start + stride - 1) // stride) * stride
    _check(issue <= cutoff < end and first <= last, "no unissued public forecast")
    return np.arange(first, last + 1, stride)


def derive(region, parent: Path, index: dict, root: Path, variant: dict, changed: set[str]) -> set[str]:
    """Before ledger writes, update the dependent velocities in a private publication tree.

    Any error drops the entire disposable variant via publish_versions. The reference,
    earlier prediction receipts and archive files are never opened for writing.
    """
    chain = dependency(region, index, changed)
    if chain is None:
        return set()
    net, bay, coast = chain
    _check(root.parent == parent / "versions" and root.resolve() == parent.resolve() / "versions" / root.name,
           "not a separate version directory")
    _check(chain == dependency(region, variant, changed), "changed provider graph")
    for key in ("region", "publication_token", "created", "now"):
        _check(index[key] == variant[key], "different issue")
    _check(_epoch(index["cycle"]) == _epoch(variant["cycle"]), "different cycle")

    def entries(inp):
        return {e["id"]: e for e in inp["reaches"]}

    ref, alt = entries(index), entries(variant)
    for key in chain:
        _check(ref[key]["now"] == alt[key]["now"], "different model start")
    baseline = Reach(parent, index, ref[net])
    replacement = Reach(root, variant, alt[net])
    receivers = [Reach(root, variant, alt[k]) for k in (bay, coast)]
    for r in receivers:
        _check(ref[r.id] == r.entry and ref[r.id] is not r.entry and
               "exchange_increment" not in r.entry and
               (parent / "geometry" / (r.id+".json")).read_bytes() ==
               (root / "geometry" / (r.id+".json")).read_bytes(), "different receiver")
        for d in r.days.values():
            original = parent / r.id / d.path.name
            _check(d.path.parent.resolve() == root.resolve() / r.id and not d.path.is_symlink() and
                   (d.path.samefile(original) or d.path.read_bytes() == original.read_bytes()),
                   "receiver files not inherited")

    estuary, shelf = receivers
    stride = estuary.entry["time"]["step_s"]
    _check(stride == shelf.entry["time"]["step_s"] == 3600, "requires hourly mesh")
    cutoff = max(_epoch(s) for s in [index["cycle"], index["now"], index["created"],
                                     *(ref[k]["now"] for k in chain)])
    start = _epoch(estuary.entry["time"]["start"])
    t = _window(start, _epoch(index["now"]), cutoff, stride)
    a, q0 = _donor(baseline, _join(index, net, bay), t)
    b, q1 = _donor(replacement, _join(variant, net, bay), t)
    _check(a == b, "different physical crossing or orientation")
    order = {k: j for j, k in enumerate(b)}
    change = q1[:, [order[k] for k in a]] - q0
    if not np.any(change):
        return set()

    grid = _mesh(estuary, net, coast)
    sea = _mesh(shelf, bay, "open")
    _check(shelf.entry["join_correction"]["method"] == "section-discharge-v1", "unknown coastal method")
    seam = _join(index, bay, coast)
    _check(seam == _join(variant, bay, coast), "coastal handoff changed")
    paired = _shared(grid, sea, bay, coast, seam)
    _check(shelf.entry["join_correction"]["edge_count"] == len(paired), "different coastal edge set")
    groups = _mouths(grid, net, a, estuary.entry["outflow_correction"])
    fields = {"u": "m/s", "v": "m/s", "level": "m"}
    u, port, wet = _advance(grid, net, coast, groups, t, _samples(estuary, fields, t), change)
    # Transfer what the receiving field will actually deliver, including float32 rounding.
    v, _, off = _advance(sea, bay, "open", np.arange(len(paired)), t, _samples(shelf, fields, t), port[:, paired])
    with TemporaryDirectory(dir=root.parent) as tmp:
        files = _prepare(estuary, t, u, Path(tmp)) + _prepare(shelf, t, v, Path(tmp))
        for src, dst in files:
            os.replace(src, dst)
    meta = {
        "method": "network-discharge-increment-v1", "network": net,
        "first": _utc(t[0]), "last": _utc(t[-1]), "step_s": stride,
        "crossings": len(a), "shared_edges": len(paired), "fields": ["u", "v"],
        "scope": ("Depth-uniform change in forecast currents only. Existing views follow the same change. "
                  "Water levels, salt, temperature and sediment retain the reference forecast."),
    }
    for receiver, result in zip(receivers, (wet, off), strict=True):
        receiver.entry["exchange_increment"] = {**meta, **result}
    return {bay, coast}
