"""A layered block carved out of a channel network and coupled to it (#179,
docs/design/salt-wedge.md): the salt wedge's block, `fdmr_math::layered`
through `fdmr_py.Layered`, in place of some of a network's channels.

**Carving** (`carve`): the chosen channels of a built network (its JSON:
each channel's ends, length, line and sections along it) become the block's
cells, about `dx` long, each with the network's nearest section and its
line's direction (for the wind). Where the chosen channels meet:
- two channel ends meet at one face, momentum carried across;
- three or more meet in a junction cell, momentum not carried through
  (as the network's junctions).

Each node of the chosen channels that a remaining channel (or the outside)
still uses becomes a port.

**Cutting the network** (`remaining`): the network keeps every channel not
carved, with its nodes renumbered, the gates and level boundaries that
still stand, and the stations on what remains.

**Coupling** (`Coupled.step`): the block steps on its own short explicit
step beside the network's step, its landward ports given the network's node
levels and taking back flows, and the network given the block's flows at
those nodes as inflows. Each network step is iterated:
1. the network steps with a guess of each port's flow;
2. the block steps over the same interval, its ports' levels going from the
   nodes' start levels to the network's end levels;
3. if the water each port passed differs from the guess by more than `tol`
   of the step's volume, both go back and step again with the guess moved
   toward the block's flow (by `relax`).

At most `max_iter` tries are made. What still differs is carried: the
network takes it on top of its next step's flow, so over the run the water
the network took and the water the block passed differ only by the last
step's carry. The salt crosses as the block's totals, in and out apart.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


def _bearing(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Degrees from north of the line from lon/lat `a` to `b`."""
    east = (b[0] - a[0]) * math.cos(math.radians(0.5 * (a[1] + b[1])))
    north = b[1] - a[1]
    return math.degrees(math.atan2(east, north)) % 360.0


def _along(coords: list) -> np.ndarray:
    """Cumulative distance along a lon/lat line, m (an equirectangular approximation)."""
    d = [0.0]
    for a, b in zip(coords[:-1], coords[1:]):
        east = (b[0] - a[0]) * 111_320.0 * math.cos(math.radians(0.5 * (a[1] + b[1])))
        north = (b[1] - a[1]) * 110_540.0
        d.append(d[-1] + math.hypot(east, north))
    return np.array(d)


@dataclass
class Carved:
    """The block's geometry, ready for `fdmr_py.Layered`, and where things are."""

    cells: list  # (levels, widths, perimeters, length)
    faces: list  # (from, to, dx, azimuth, prev, next): sides a cell, or -(port + 1)
    ports: list  # the network node id at each port
    channel_cells: dict  # channel id -> [(cell, distance from its up node m)]
    channel_coords: dict  # channel id -> its line (lon, lat)
    channel_length: dict  # channel id -> m
    junction_cells: dict = field(default_factory=dict)  # node id -> cell


def carve(built: dict, channels: list[str], outside: set[str], dx: float = 200.0, same: dict | None = None,
          closed: set[str] | None = None) -> Carved:
    """The block of `channels` (ids in `built`), cells about `dx` long. A node
    in `outside` (still used by the network, or a boundary) is a port.
    `same` maps a node to another it is one water with (an open gate's two
    sides). A node in `closed` ends a channel at a wall (a dead end, such as
    a river shut by locks, #153): no face there."""
    closed = closed or set()
    same = same or {}
    chans = {c["id"]: c for c in built["channels"]}
    missing = [c for c in channels if c not in chans]
    if missing:
        raise ValueError(f"no channel {missing}")
    cells: list = []
    faces: list = []
    ports: list = []
    channel_cells: dict = {}
    ends: dict = {}  # node -> [(channel, cell, "up"/"down")]
    first_face: dict = {}
    last_face: dict = {}
    for cid in channels:
        c = chans[cid]
        length = float(c["length_m"])
        m = max(1, round(length / dx))
        size = length / m
        at = np.array([s["at_m"] for s in c["sections"]])
        coords = [tuple(p) for p in c["coords"]]
        line = _along(coords)
        line = line * (length / line[-1]) if line[-1] > 0 else line
        mine = []
        for i in range(m):
            s = (i + 0.5) * size
            sec = c["sections"][int(np.argmin(np.abs(at - s)))]
            mine.append((len(cells), s))
            cells.append((list(sec["z"]), list(sec["w"]), list(sec["p"]), size))
        channel_cells[cid] = mine
        for i in range(m - 1):
            j = int(np.searchsorted(line, (i + 1) * size).clip(1, len(coords) - 1))
            az = _bearing(coords[j - 1], coords[j])
            k = len(faces)
            faces.append([mine[i][0], mine[i + 1][0], size, az, k - 1 if i > 0 else -1, k + 1 if i < m - 2 else -1])
            if i == 0:
                first_face[cid] = k
            last_face[cid] = k
        ends.setdefault(same.get(c["from"], c["from"]), []).append((cid, mine[0][0], "up"))
        ends.setdefault(same.get(c["to"], c["to"]), []).append((cid, mine[-1][0], "down"))

    def end_bearing(cid: str, which: str) -> float:
        coords = [tuple(p) for p in chans[cid]["coords"]]
        return _bearing(coords[0], coords[1]) if which == "up" else _bearing(coords[-2], coords[-1])

    junction_cells = {}
    for node, at_node in ends.items():
        if node in outside:
            for cid, cell, which in at_node:
                pi = len(ports)
                ports.append(node)
                size = cells[cell][3]
                az = end_bearing(cid, which)
                if which == "up":  # the outside flows into the channel's start
                    faces.append([-(pi + 1), cell, 0.5 * size, az, -1, first_face.get(cid, -1)])
                else:
                    faces.append([cell, -(pi + 1), 0.5 * size, az, last_face.get(cid, -1), -1])
            continue
        if len(at_node) == 1:
            if node in closed:
                continue
            raise ValueError(f"node {node} ends a channel inside the block and is not outside it nor closed")
        if len(at_node) == 2:
            (c1, e1, w1), (c2, e2, w2) = at_node
            if w1 == "down" and w2 == "up":
                a, b, ca, cb = e1, e2, c1, c2
            elif w2 == "down" and w1 == "up":
                a, b, ca, cb = e2, e1, c2, c1
            else:  # two channels meeting head to head: one way, no momentum across
                a, b, ca, cb = e1, e2, None, None
            k = len(faces)
            prev = last_face.get(ca, -1) if ca else -1
            nxt = first_face.get(cb, -1) if cb else -1
            faces.append([a, b, 0.5 * (cells[a][3] + cells[b][3]), end_bearing(c1, w1), prev, nxt])
            if ca and prev >= 0:
                faces[prev][5] = k
            if cb and nxt >= 0:
                faces[nxt][4] = k
            continue
        # A junction: its own cell, on the deepest section that meets there.
        deepest = min(at_node, key=lambda e: min(cells[e[1]][0]))
        jc = len(cells)
        z, w, p, size = cells[deepest[1]]
        cells.append((z, w, p, dx))
        junction_cells[node] = jc
        for cid, cell, which in at_node:
            d = 0.5 * (cells[cell][3] + dx)
            az = end_bearing(cid, which)
            if which == "down":
                faces.append([cell, jc, d, az, last_face.get(cid, -1), -1])
            else:
                faces.append([jc, cell, d, az, -1, first_face.get(cid, -1)])
    faces = [tuple(f) for f in faces]
    return Carved(cells, faces, ports, channel_cells, {c: [tuple(p) for p in chans[c]["coords"]] for c in channels},
                  {c: float(chans[c]["length_m"]) for c in channels}, junction_cells)


def nearest_cell(carved: Carved, lon: float, lat: float) -> tuple[int, float]:
    """The block's cell nearest a place, and how far the place is from its channel's line, m."""
    import fdmr_geo

    best = None
    for cid, coords in carved.channel_coords.items():
        _, _, off, along_m = fdmr_geo.nearest_on_line(coords, (lon, lat))
        frac = along_m / fdmr_geo.along(coords)[-1]
        s = frac * carved.channel_length[cid]
        cell = min(carved.channel_cells[cid], key=lambda e: abs(e[1] - s))[0]
        if best is None or off < best[1]:
            best = (cell, off)
    return best


def layer_at(levels: list[float], z: float) -> int:
    """The layer a level lies in: 0 the top; a level above the surface is
    in the top layer and one below the bed in the lowest occupied."""
    n = len(levels) - 1
    for k in range(n):
        if z >= levels[k + 1] and levels[k] > levels[k + 1]:
            return k
    occupied = [k for k in range(n) if levels[k] > levels[k + 1]]
    return occupied[-1] if occupied else 0


def sample_p1_profile(levels: list[float], salinities: list[float], z: float) -> float:
    """Mass-conserving monotone (`Minmod`-limited) piecewise-linear vertical profile sampler.

    In each occupied layer `k` (`z_{k+1} <= z <= z_k`, thickness `h_k = z_k - z_{k+1}`),
    reconstructs `S_k(z) = S_bar_k + sigma_k * (z - z_mid_k)` around layer midpoint
    `z_mid_k = 0.5 * (z_k + z_{k+1})` so `integral_{z_{k+1}}^{z_k} S_k(z) dz == h_k * S_bar_k`
    identically while eliminating artificial step-function jumps as interfaces cross fixed sensors.
    """
    n = len(salinities)
    occ = [k for k in range(n) if float(levels[k]) - float(levels[k + 1]) > 1e-3]
    if not occ:
        return float(salinities[0]) if salinities else 0.0
    if len(occ) == 1:
        return float(salinities[occ[0]])

    z_clamped = min(max(float(z), float(levels[occ[-1] + 1])), float(levels[occ[0]]))
    mids = [0.5 * (float(levels[k]) + float(levels[k + 1])) for k in occ]
    vals = [float(salinities[k]) for k in occ]
    hs = [float(levels[k]) - float(levels[k + 1]) for k in occ]

    def _minmod(a: float, b: float) -> float:
        if a * b <= 0.0:
            return 0.0
        return a if abs(a) <= abs(b) else b

    slopes = [0.0] * len(occ)
    for j in range(len(occ)):
        if 0 < j < len(occ) - 1:
            g_up = (vals[j - 1] - vals[j]) / max(mids[j - 1] - mids[j], 1e-3)
            g_dn = (vals[j] - vals[j + 1]) / max(mids[j] - mids[j + 1], 1e-3)
            sig = _minmod(g_up, g_dn)
            max_sig = 2.0 * min(abs(vals[j] - vals[j - 1]), abs(vals[j + 1] - vals[j])) / max(hs[j], 1e-3)
            slopes[j] = max(-max_sig, min(max_sig, sig))
        elif j == 0:
            g_dn = (vals[0] - vals[1]) / max(mids[0] - mids[1], 1e-3)
            max_sig = abs(vals[1] - vals[0]) / max(hs[0], 1e-3)
            slopes[0] = max(-max_sig, min(max_sig, 0.5 * g_dn))
        else:
            g_up = (vals[j - 1] - vals[j]) / max(mids[j - 1] - mids[j], 1e-3)
            max_sig = abs(vals[j] - vals[j - 1]) / max(hs[j], 1e-3)
            slopes[j] = max(-max_sig, min(max_sig, 0.5 * g_up))

    # Locate active occupied layer containing `z_clamped`:
    j_hit = len(occ) - 1
    for j, k in enumerate(occ):
        if z_clamped >= float(levels[k + 1]):
            j_hit = j
            break
    val = vals[j_hit] + slopes[j_hit] * (z_clamped - mids[j_hit])
    return min(max(val, min(vals)), max(vals))


def bend_loss_coeff(azimuth_deg: float, upstream_azimuth_deg: float) -> float:
    """Map-derived headland/bend minor-loss coefficient K_bend (#293, ref:chow1959 ch. 16)."""
    if not (math.isfinite(azimuth_deg) and math.isfinite(upstream_azimuth_deg)):
        return 0.0
    diff = (azimuth_deg - upstream_azimuth_deg) % 360.0
    if diff > 180.0:
        diff = 360.0 - diff
    if diff == 0.0:
        return 0.0
    s2 = math.sin(0.5 * math.radians(diff)) ** 2
    return 2.2 * s2 + 1.4 * s2 * s2


def area_change_loss_coeff(a_up: float, a_dn: float) -> float:
    """Borda-Carnot sudden expansion and contraction form-loss coefficient (#293, ref:chow1959 ch. 3)."""
    if not (math.isfinite(a_up) and math.isfinite(a_dn)) or a_up <= 0.0 or a_dn <= 0.0:
        return 0.0
    if a_dn > a_up:
        return (1.0 - a_up / a_dn) ** 2
    if a_dn < a_up:
        return 0.5 * (1.0 - a_dn / a_up)
    return 0.0


def configure_hardened_block(
    block: object,
    *,
    scheme: str = "PortSplitMinmod",
    form_drag: bool = True,
    form_drag_max_width_m: float | None = None,
    top_wind_entrainment: float = 0.0,
    min_substep_s: float = 0.25,
    ri_braked_exchange: bool = True,
    ri_alpha_exch: float = 3.33,
    ri_beta_ent: float = 0.0,
) -> object:
    """Apply production hardening (#282, #289, #293, #299) to a carved `fdmr_py.Layered` block."""
    if hasattr(block, "set_transport_scheme"):
        block.set_transport_scheme(scheme)
    if hasattr(block, "set_geometry_form_drag"):
        block.set_geometry_form_drag(bool(form_drag))
    elif hasattr(block, "set_form_drag"):
        block.set_form_drag(bool(form_drag))
    if form_drag_max_width_m is not None and hasattr(block, "set_form_drag_max_width"):
        block.set_form_drag_max_width(float(form_drag_max_width_m))
    if top_wind_entrainment > 0.0 and hasattr(block, "set_top_wind_entrainment"):
        block.set_top_wind_entrainment(float(top_wind_entrainment))
    if hasattr(block, "set_min_substep"):
        block.set_min_substep(float(min_substep_s))
    if hasattr(block, "set_ri_damping"):
        alpha = float(ri_alpha_exch) if ri_braked_exchange else 0.0
        block.set_ri_damping(alpha, float(ri_beta_ent))
    elif hasattr(block, "set_ri_braked_exchange"):
        block.set_ri_braked_exchange(bool(ri_braked_exchange))
    return block


@dataclass
class Coupled:
    """The network's solver and the block, joined at the block's landward ports."""

    network: object  # fdmr_py.SaintVenant
    block: object  # fdmr_py.Layered
    port_nodes: dict  # block port -> network node
    dt: float
    layers: int
    tol: float = 1e-2
    relax: float = 0.7
    max_iter: int = 4
    guess: dict = field(default_factory=dict)
    carry: dict = field(default_factory=dict)
    iterations: list = field(default_factory=list)
    taken: dict = field(default_factory=dict)  # per port, the flow the network took in the last step (the carry repaid included)

    def step(self, params: list, node_z: list[float], other: list, wind0, wind1, node_sal: dict) -> tuple[list, list, int]:
        """One network step. `other` holds the boundaries of the block's ports
        not joined to the network (the sea's), in port order, each (start,
        end); `node_sal` the network's salinity at each joined port. Returns
        the block's per-port totals (water in, out, salt in, out), the
        network's node levels at the step's end, and the block's unstable
        cell-steps."""
        far = [-1e4] * (self.layers - 1)
        nports = len(other) + len(self.port_nodes)
        self.network.save()
        self.block.save()
        guess = {p: self.guess.get(p, 0.0) for p in self.port_nodes}
        owed = {p: self.carry.get(p, 0.0) / self.dt for p in self.port_nodes}  # the last step's difference, repaid now
        for it in range(self.max_iter):
            inflow = [(nd, guess[p] + owed[p]) for p, nd in self.port_nodes.items()]
            self.network.step(params, inflow)
            z_end = self.network.node_levels()
            start, end = [None] * nports, [None] * nports
            k = 0
            for p in range(nports):
                if p in self.port_nodes:
                    nd = self.port_nodes[p]
                    s = node_sal[p]
                    start[p] = ("level", node_z[nd], far, [s] * self.layers)
                    end[p] = ("level", z_end[nd], far, [s] * self.layers)
                else:
                    start[p], end[p] = other[k]
                    k += 1
            _, unstable, totals = self.block.advance(self.dt, start, end, wind0, wind1)
            given = {p: (totals[p][1] - totals[p][0]) / self.dt for p in self.port_nodes}  # into the network
            worst = max((abs(given[p] - guess[p]) * self.dt for p in self.port_nodes), default=0.0)
            scale = max((abs(given[p]) * self.dt for p in self.port_nodes), default=0.0) + 1.0
            if worst <= self.tol * scale or it == self.max_iter - 1:
                break
            self.network.restore()
            self.block.restore()
            guess = {p: guess[p] + self.relax * (given[p] - guess[p]) for p in self.port_nodes}
        self.iterations.append(it + 1)
        self.taken = {p: guess[p] + owed[p] for p in self.port_nodes}
        # What the network took and what the block passed differ by this much: carried on.
        self.carry = {p: (given[p] - guess[p]) * self.dt for p in self.port_nodes}
        self.guess = given
        return totals, z_end, unstable


@dataclass
class SafeguardedAndersonCoupled:
    """Safeguarded Vector Anderson AA(m) port coupler for `SaintVenant` + `Layered` (#285, #299).

    Uses a trust-region step cap (`max_dq_m3_s`) and multi-stage dry-channel fallback
    so abrupt gate or tide jumps never diverge `SaintVenant`.
    """

    network: object  # fdmr_py.SaintVenant
    block: object  # fdmr_py.Layered
    port_nodes: dict  # block port -> network node
    dt: float
    layers: int
    tol_q_m3_s: float = 3.5
    relax: float = 0.50
    max_iter: int = 6
    m_hist: int = 4
    max_dq_m3_s: float = 650.0
    open_port_ifaces: bool = False
    port_interfaces: list[float] | None = None
    prev_q: np.ndarray | None = None
    prev_prev_q: np.ndarray | None = None
    iterations: list = field(default_factory=list)
    taken: dict = field(default_factory=dict)

    def step(self, params: list, node_z: list[float], other: list, wind0, wind1, node_sal: dict) -> tuple[list, list, int]:
        ports_sorted = sorted(self.port_nodes.keys())
        n_p = len(ports_sorted)
        if self.prev_q is None:
            self.prev_q = np.zeros(n_p, dtype=float)
            self.prev_prev_q = np.zeros(n_p, dtype=float)
        far = [-1e4] * (self.layers - 1)
        nports = len(other) + n_p
        self.network.save()
        self.block.save()
        q_k = np.clip(1.5 * self.prev_q - 0.5 * self.prev_prev_q, -6000.0, 6000.0)
        x_hist: list[np.ndarray] = []
        f_hist: list[np.ndarray] = []
        totals = []
        z_end = list(node_z)
        unstable = 0
        n_it = 0

        for it in range(1, self.max_iter + 1):
            n_it = it
            self.network.restore()
            self.block.restore()
            stepped = False
            for trial_q in (q_k, self.prev_q.copy(), 0.5 * self.prev_q, np.zeros(n_p, dtype=float)):
                extra_q = [(self.port_nodes[p], float(trial_q[idx])) for idx, p in enumerate(ports_sorted)]
                try:
                    self.network.step(params, extra_q)
                    q_k = trial_q
                    stepped = True
                    break
                except Exception:
                    self.network.restore()
            if not stepped:
                self.network.step(params, [(self.port_nodes[p], 0.0) for p in ports_sorted])
                q_k = np.zeros(n_p, dtype=float)
            z_end = self.network.node_levels()

            start, end = [None] * nports, [None] * nports
            k = 0
            for p in range(nports):
                if p in self.port_nodes:
                    nd = self.port_nodes[p]
                    s = float(node_sal[p])
                    if self.port_interfaces is not None:
                        ifaces = list(self.port_interfaces[: self.layers - 1])
                    elif self.open_port_ifaces and self.layers >= 2:
                        ifaces = [-3.5, -6.75][: self.layers - 1]
                    else:
                        ifaces = far
                    start[p] = ("level", float(node_z[nd]), ifaces, [s] * self.layers)
                    end[p] = ("level", float(z_end[nd]), ifaces, [s] * self.layers)
                else:
                    start[p], end[p] = other[k]
                    k += 1

            _, unstable, totals = self.block.advance(self.dt, start, end, wind0, wind1)
            q_blk = np.array([(float(totals[p][1]) - float(totals[p][0])) / self.dt for p in ports_sorted], dtype=float)
            res = q_blk - q_k
            if float(np.max(np.abs(res))) <= self.tol_q_m3_s or it == self.max_iter:
                q_k = q_blk if float(np.max(np.abs(res))) <= self.tol_q_m3_s else (q_k + self.relax * res)
                break

            x_hist.append(q_k.copy())
            f_hist.append(res.copy())
            if len(x_hist) >= 2 and self.m_hist > 0:
                k_m = min(len(x_hist) - 1, self.m_hist)
                df_mat = np.column_stack([f_hist[-1] - f_hist[-1 - j] for j in range(1, k_m + 1)])
                dx_mat = np.column_stack([x_hist[-1] - x_hist[-1 - j] for j in range(1, k_m + 1)])
                try:
                    gamma, _, _, _ = np.linalg.lstsq(df_mat, f_hist[-1], rcond=1e-5)
                    q_next = (x_hist[-1] - dx_mat @ gamma) + self.relax * (f_hist[-1] - df_mat @ gamma)
                    if np.all(np.isfinite(q_next)) and float(np.max(np.abs(q_next - q_k))) < self.max_dq_m3_s:
                        q_k = q_next
                    else:
                        q_k = q_k + 0.35 * np.clip(res, -self.max_dq_m3_s, self.max_dq_m3_s)
                except np.linalg.LinAlgError:
                    q_k = q_k + 0.35 * np.clip(res, -self.max_dq_m3_s, self.max_dq_m3_s)
            else:
                q_k = q_k + self.relax * np.clip(res, -self.max_dq_m3_s, self.max_dq_m3_s)

        self.prev_prev_q = self.prev_q.copy()
        self.prev_q = q_k.copy()
        self.iterations.append(n_it)
        self.taken = {p: float(q_k[idx]) for idx, p in enumerate(ports_sorted)}
        return totals, z_end, unstable
