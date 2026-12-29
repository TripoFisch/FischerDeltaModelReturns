"""Research-only Liberty Island openings on the pinned Delta network.

Use apply(net, h, mode) once, immediately after network.read and before
operate.setup. Run Sturgeon's water and transport paths. The altered opening
columns cannot be written into the original HYDRO tidefile layout.

CDFW Liberty Island Ecological Reserve Land Management Plan, pp. 52-57,
Exhibits 2-18/19 and Table 2-4 (https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=102437)
describe entry in the south and exit east to Prospect Slough, plus northern
exchange with Shag Slough. Use rough, fixed sensitivity scales. Dec 2009 and
Jul 2010 LIB residual magnitude (52/67) divided by summed flood and ebb
magnitudes (~635) suggests order 0.10. SHAG gross (~31) vs LIB suggests
order 0.05. These are neither measured opening coefficients nor prescribed
flow splits. A one-pool approximation cannot resolve the long northern
residence time and could short-circuit salt, especially in the north case.

318 is on Prospect Slough, close to USGS 381721121395301 and 11455166.
319 is the upstream end of Shag Slough reach 401, passing USGS 11455276.
Neither node is a surveyed breach. Do not add sources or route Yolo here.
"""

from math import fsum, isclose, isfinite


# Each tuple reallocates part of the southern aperture to an existing node.
# An exact same-node partition should reproduce the unmodified solution
# up to numerical convergence. Use the matching null for each trial.
_TESTS = {
    "null": ((322, 0.10),),
    "null_north": ((322, 0.05),),
    "null_both": ((322, 0.10), (322, 0.05)),
    "east": ((318, 0.10),),
    "north": ((319, 0.05),),
    "both": ((318, 0.10), (319, 0.05)),
}


def apply(net, h, mode):
    """Mutate only the Liberty opening list, column map and initial port Qs."""
    if mode not in _TESTS:
        raise ValueError(f"unknown Liberty trial {mode!r}")
    p = [name.lower() for name in net.pool_names].index("liberty")
    curve, ports, source = net.pools[p]
    initial = h.initial[2][p]
    if len(ports) != 1 or len(initial) != 2 or len(net.pool_columns[p]) != 1:
        raise ValueError("expected the original one-port Liberty pool")
    node, cin, cout, param, facing = ports[0]
    if net.node_ids[node] != 322 or param != -1 or facing:
        raise ValueError("expected a passive Liberty opening at 322 before facing")
    if not all(isfinite(c) and c > 0 for c in (cin, cout)):
        raise ValueError("invalid Liberty aperture")
    if not all(isfinite(x) for x in initial):
        raise ValueError("invalid Liberty start")
    for cid, pair in (
        (399, (317, 318)),
        (400, (318, 323)),
        (401, (319, 321)),
        (404, (322, 323)),
    ):
        ends = net.channels[net.channel_ids.index(cid)][:2]
        if tuple(net.node_ids[n] for n in ends) != pair:
            raise ValueError(f"unexpected alignment for channel {cid}")

    all_cols = [j for cols in net.pool_columns for j in cols]
    if sorted(all_cols) != list(range(len(all_cols))):
        raise ValueError("expected densely numbered opening columns")
    extras = _TESTS[mode]
    new_cols = list(net.pool_columns[p]) + list(
        range(len(all_cols), len(all_cols) + len(extras))
    )
    old_q = float(initial[1])
    # Keep each node's original t0 balance. Only coincident ports can divide
    # the existing discharge without changing the channel and node ledger.
    new_q = [old_q * w if ext == 322 else 0.0 for ext, w in extras]
    q0 = [old_q - fsum(new_q), *new_q]
    parts = [(322, 1.0 - fsum(w for _, w in extras)), *extras]
    stage_nodes = {n for n, _ in h.stage}
    flow_nodes = {n for n, _ in h.inflow}
    revised, detail = [], []
    for (ext, w), col, q in zip(parts, new_cols, q0, strict=True):
        n = net.node_ids.index(ext)
        if n in stage_nodes or w <= 0:
            raise ValueError("expected positive aperture at a free-stage node")
        revised.append((n, w * cin, w * cout, -1, []))
        detail.append(
            dict(
                node=ext,
                fraction=w,
                column=int(col),
                q0_m3s=q,
                cin_m2=float(w * cin),
                cout_m2=float(w * cout),
                has_existing_external_flow=n in flow_nodes,
            )
        )
    for k, total in ((1, cin), (2, cout)):
        if not isclose(fsum(port[k] for port in revised), total, rel_tol=1e-14):
            raise ValueError("aperture was not conserved")

    net.pools[p] = (curve, revised, source)
    net.pool_columns[p] = new_cols
    h.initial[2][p] = [initial[0], *q0]
    return dict(
        mode=mode,
        pool_index=p,
        ports=detail,
        initial_stage_m=float(initial[0]),
        initial_total_q_m3s=old_q,
        total_cin_m2=float(cin),
        total_cout_m2=float(cout),
    )
