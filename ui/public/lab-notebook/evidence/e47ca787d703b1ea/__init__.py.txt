"""A dissolved substance (salt, a tracer) carried through a tidal channel
network by its water: our own advection-dispersion block (#124).

Format-free, in the block contract's terms (docs/contract.md): SI units
(m, m3, m3/s), concentrations in whatever unit the inputs give (EC in uS/cm
is carried as if it were a concentration, as DWR's QUAL carries it), times in
seconds. A driver hands it the network and, step by step, the water: each
channel's volume and end flows, each pool's volume and opening flows, the
flows from outside and what they carry (`fdmr_plugins.dsm2.qual_driver`
reads them from a tidefile, HYDRO's or our solver's, or takes our solver's
own water with no tidefile, `fdmr_plugins.transport.state`, #156).

**The laws**, each registered (fdmr_plugins.registry, 1d-tidal-network):

- **Cells.** Each channel is cut into `n` equal cells. Its water is spread
  evenly along it and its flow varies linearly between its two ends, as
  QUAL assumes within a channel (ref:dsm2, qual/route.f90): over a step, each
  cell's water then changes by exactly what crosses its two faces.
- **Advection** (`tvd-van-leer`): the flux through a face is the flow times
  the upwind cell's concentration plus a limited share of the jump to the
  downwind one, (1 - C)/2 phi(r) (c_down - c_up), with C the Courant number
  and phi van Leer's limiter (van Leer 1974, ref:vanleer1974; the flux-limited
  form of Sweby 1984, ref:sweby1984). The limiter keeps the scheme from
  making new highs or lows. It is limited through the junctions too (#156):
  where a channel's end is all the water a node takes in, what leaves it is
  limited toward the water the node passes on (the channels it flows into,
  by flow); and next to a channel's end the cell one further upwind is the
  water arriving at the node (the channels and inflows feeding it, by
  flow). So a junction that only passes water on is a point on the channel,
  as it is to the water. Where waters meet at a node, what leaves each
  channel is still its own water, not yet the mix, and is its end cell's.
  As #124 built it, the block was limited within each channel only and
  upwind at its ends (`tvd-van-leer-inner`): that smeared salt at every
  junction. On the Delta's flows at 200 m it read 2 to 3.6% saltier in the
  interior than the block converges to with smaller cells; limited through
  the junctions, it is within 0.8% (tools/validation/transport/README.md).
- **Dispersion** (`dwr-dispersion-length`): between two neighbouring cells of
  a channel an exchange flow E = lambda |Q| / dx (m3/s) mixes them, lambda the
  channel's dispersion length, as QUAL mixes its parcels (qual/route.f90,
  DQ = |DQQ Q| / dx; DSM2's channel table gives DQQ, ref:dsm2 and
  ref:dwr2026dsm2input): a dispersion coefficient K = lambda |u|. No
  dispersion across a junction, as in QUAL.
- **Junctions** (`instant-mixing`): a node holds no water. What flows in
  (from channels, pools and outside) mixes at once, and everything that
  flows out carries that mix. Where nothing flows in, a node keeps its last
  concentration.
- **Pools** (`well-mixed`): a pool's water is one well-mixed volume.
- **Flooded areas** (`upwind-implicit-cells`, #174): a flooded area's
  cells (`Basin`, our solver's 2D block, `fdmr_math::saint_venant::Flooded`)
  are places the water and what it carries go through, each well mixed.
  Between cells the flux is the face's flow times the upwind cell's
  concentration, taken implicitly (Patankar 1980, ref:patankar1980): the
  new concentrations solve one sparse system each substep, so a cell a
  step drains many times over needs no short substeps, and the scheme
  makes no new highs or lows (its matrix is an M-matrix). Its numerical
  spreading, about u dx / 2 on cells of 100 m, stands for the area's
  dispersion: none is added. Over a bank face, what enters carries its
  node's mix. Outflow normally uses the initial concentration. Where a
  donor could run short, the bank and junction solve together for the
  same outgoing concentration. Only actual water carries mass.
- **Level boundaries**: water entering the network where its level is set
  (a tide) carries the boundary's concentration; water leaving carries the
  node's mix.

**The variance budget** (`variance=True`, #156): the substance's variance
each cell loses to the scheme's own mixing and to dispersion, and each node
to mixing its waters (Burchard and Rennau 2008, ref:burchard2008; online,
as Schlichting et al. 2023, ref:schlichting2023). It closes to rounding. A
limited scheme can steepen a gradient, so a cell's scheme mixing may be
below 0 (the limiter is locally anti-diffusive).

**Time.** A step's flows are its interval means. Within a step the volumes
change linearly and the step is cut into substeps short enough that no cell
or pool loses more than 90% of its water to the flows and exchanges in one
(`courant`). At each step's end each channel's and pool's water is set to
the volume the driver gives, keeping its concentration, as QUAL resets its
parcels to HYDRO's volume each step (qual/qual.f90).
"""

from __future__ import annotations

from dataclasses import KW_ONLY, dataclass, field

import numpy as np

# The target cell length. Upwind's own dispersion, about u dx / 2, is DWR's lambda |u| at 500 m (#124).
# With fixed sources (#156), 200 m is within 0.8% of 50 m at every EC station; on the real
# sources, 0.9 to 2.5% above QUAL in the interior, and 100 m within 0.5% at six times the cost. 200 m
# stays the default. tools/validation/transport/README.md.
CELL_LENGTH = 200.0
COURANT = 0.9  # the most of a cell's water the flows and exchanges may take in one substep
MAX_SUBSTEPS = 400
MIN_VOLUME = 1.0  # m3: channel and pool floor. Flooded cells retain actual inventory.
# The advection schemes: limited through the junctions (the block's), limited within each channel only
# and upwind at its ends (the block as #124 built it, kept for comparison, #156), and upwind throughout.
SCHEMES = ("tvd-van-leer", "tvd-van-leer-inner", "upwind")
DIFFUSIONS = ("explicit", "implicit")


@dataclass
class Basin:
    """A flooded area's cells as the block carries a substance through them
    (#174): its faces between cells (each the west or south cell `face_a`,
    and the east or north `face_b`, flow positive from a to b), and its
    bank faces (each its cell and the node outside it, flow positive into
    the area). From `fdmr_plugins.flooded.Layout`."""

    cells: int
    face_a: np.ndarray
    face_b: np.ndarray
    bank_cell: np.ndarray
    bank_node: np.ndarray

    def __post_init__(self) -> None:
        for k in ("face_a", "face_b", "bank_cell", "bank_node"):
            setattr(self, k, np.asarray(getattr(self, k), dtype=int))


@dataclass
class Network:
    """The network as the block takes it. Nodes are numbered 0..nodes-1."""

    nodes: int
    up: np.ndarray  # per channel, its upstream node
    down: np.ndarray
    length: np.ndarray  # m
    dispersion: np.ndarray  # per channel, lambda (m)
    pools: int = 0
    openings: list = field(default_factory=list)  # (pool, node)
    boundary_nodes: list = field(default_factory=list)  # nodes whose level is set from outside
    cell_length: float = CELL_LENGTH  # m: the target cell length
    basins: list = field(default_factory=list)  # flooded areas' cells (`Basin`, #174)

    def __post_init__(self) -> None:
        self.up, self.down = np.asarray(self.up, dtype=int), np.asarray(self.down, dtype=int)
        self.length = np.asarray(self.length, dtype=float)
        self.dispersion = np.asarray(self.dispersion, dtype=float)
        self.n = np.maximum(2, np.round(self.length / self.cell_length).astype(int))
        self.first = np.concatenate([[0], np.cumsum(self.n)[:-1]])  # each channel's first cell
        self.cells = int(self.n.sum())
        self.channel_of = np.repeat(np.arange(len(self.n)), self.n)
        self.dx = (self.length / self.n)[self.channel_of]
        # Interior faces: between cell j and j + 1 of the same channel; where each lies along it.
        left = np.concatenate([self.first[c] + np.arange(self.n[c] - 1) for c in range(len(self.n))])
        self.face_left, self.face_right = left, left + 1
        self.face_channel = self.channel_of[left]
        self.face_fraction = (left - self.first[self.face_channel] + 1) / self.n[self.face_channel]
        last = self.first + self.n - 1
        # The cell one further upwind, for each direction (-1 where none in the channel).
        self.left_left = np.where(left - 1 >= self.first[self.face_channel], left - 1, -1)
        self.right_right = np.where(left + 2 <= last[self.face_channel], left + 2, -1)
        self.last = last
        # Each channel end's cell and the one next to it inside the channel: ups, then downs.
        self.end_node = np.concatenate([self.up, self.down])
        self.end_cell = np.concatenate([self.first, last])
        self.end_next = np.concatenate([self.first + 1, last - 1])
        self.open_pool = np.array([p for p, _ in self.openings], dtype=int)
        self.open_node = np.array([n for _, n in self.openings], dtype=int)
        self.is_boundary = np.zeros(self.nodes, dtype=bool)
        self.is_boundary[list(self.boundary_nodes)] = True


@dataclass
class Water:
    """One step's water: volumes at its end, flows its interval means (m3/s)."""

    dt: float
    volume: np.ndarray  # per channel, m3, at the step's end
    q_end: np.ndarray  # (channels, 2): the flow at each end, positive from up to down
    # The rest by name only: given by position, a field added later shifts the others
    # (the boundary's concentrations once went in as the nodes' outflows, #128).
    _: KW_ONLY
    pool_volume: np.ndarray | None = None  # per pool, m3, at the step's end
    opening_flow: np.ndarray | None = None  # per opening, into its pool
    node_inflow: np.ndarray | None = None  # per node, flows from outside (+ in, - out), summed
    node_load: np.ndarray | None = None  # per node, what the inflows from outside carry, sum of q c (m3/s x conc)
    pool_inflow: np.ndarray | None = None  # per pool, flows from outside
    pool_load: np.ndarray | None = None
    # Per node and pool, flows to outside (>= 0), summed apart from the inflows. Given, the
    # inflows above are the inflows alone: a drain and a diversion at one node each count, the
    # drain bringing its salt and the diversion taking the node's (as QUAL does), rather than
    # netted into one flow that carries only one of them (#128).
    node_outflow: np.ndarray | None = None
    pool_outflow: np.ndarray | None = None
    boundary_conc: np.ndarray | None = None  # per node, the concentration water entering at a set level carries
    # Per flooded area (`Network.basins`, #174): its cells' water at the step's end (m3), and its faces'
    # flows over the step (m3/s): the faces between cells (a to b), then its bank faces (into the area).
    basin_volume: list | None = None
    basin_flow: list | None = None


def _basin_step(b: Basin, qf: np.ndarray, qb: np.ndarray, c0: np.ndarray, cn: np.ndarray, h: float,
                va: np.ndarray, vb: np.ndarray) -> np.ndarray:
    """A flooded area's cells over one substep of `h` s (#174): what crosses
    a bank face explicitly (in at its node's mix `cn`, out at the cell's
    `c0`), upwind between cells implicitly. The cells' water goes from `va`
    to `vb`. The caller has checked that bank withdrawals fit in
    the starting volume. Retain a dry cell's label without assigning
    any water or mass to that label."""
    from scipy.sparse import csr_matrix
    from .basin import solve_balance

    n = b.cells
    arriving = h * np.bincount(b.bank_cell, np.maximum(qb, 0.0), n)
    left = va - h * np.bincount(b.bank_cell, np.maximum(-qb, 0.0), n)
    rhs = c0 * left
    rhs += h * np.bincount(b.bank_cell, np.maximum(qb, 0.0) * cn[b.bank_node], n)
    pos = qf > 0
    give = np.where(pos, b.face_a, b.face_b)  # the upwind cell
    take = np.where(pos, b.face_b, b.face_a)
    q = np.abs(qf)
    diag = vb + h * np.bincount(give, q, n)
    # In a vanishing layer the balance expressed as inputs avoids
    # dividing a rounding residual by an almost empty end volume.
    thin = diag < MIN_VOLUME
    if thin.any():
        supply = left + arriving + h * np.bincount(take, q, n)
        diag[thin] = supply[thin]
        dry = diag == 0.0
        diag[dry], rhs[dry] = 1.0, c0[dry]
    a = csr_matrix((np.concatenate([diag, -h * q]),
                    (np.concatenate([np.arange(n), take]), np.concatenate([np.arange(n), give]))), shape=(n, n))
    return solve_balance(a, rhs, [c0])


def _implicit_channel_diffusion(net: Network, ex: np.ndarray, c_adv: np.ndarray, h: float,
                                v_b: np.ndarray) -> np.ndarray:
    """Implicit Backward-Euler channel exchange `(V_b + h E) c_new = V_b c_adv`:
    unconditionally positive M-matrix across all channels in one `O(N)` banded
    LAPACK tridiagonal solve (`he[last[c]] == 0` decouples adjacent channels)."""
    from scipy.linalg import solve_banded

    n = net.cells
    if n <= 1 or not np.any(ex > 0.0):
        return c_adv
    he = np.zeros(n - 1, dtype=float)
    he[net.face_left] = h * ex
    ab = np.zeros((3, n), dtype=float)
    ab[0, 1:] = -he
    ab[1, :] = v_b
    ab[1, :-1] += he
    ab[1, 1:] += he
    ab[2, :-1] = -he
    return np.asarray(solve_banded((1, 1), ab, v_b * c_adv, check_finite=False), dtype=float)


def _limiter(r: np.ndarray) -> np.ndarray:
    """Van Leer's limiter (ref:vanleer1974): (r + |r|) / (1 + |r|)."""
    return (r + np.abs(r)) / (1.0 + np.abs(r))


class Transport:
    """A substance in the network's cells, nodes and pools."""

    tidal_return = None  # Also the default for older warm-start checkpoints.

    def __init__(self, net: Network, volume: np.ndarray, pool_volume: np.ndarray | None = None,
                 conc: float = 0.0, scheme: str = "tvd-van-leer", variance: bool = False,
                 basin_volume: list | None = None, diffusion: str = "explicit",
                 *, track_boundary_export: bool = False) -> None:
        if scheme not in SCHEMES:
            raise ValueError(f"no advection scheme {scheme!r}")
        if diffusion not in DIFFUSIONS:
            raise ValueError(f"no diffusion mode {diffusion!r}")
        if variance and net.basins:
            raise ValueError("the variance budget does not yet count the flooded areas' cells (#174)")
        self.net, self.scheme, self.diffusion = net, scheme, diffusion
        # Each flooded area's cells: their water (m3) and concentrations.
        self.vb = [np.zeros(b.cells) if basin_volume is None else np.asarray(basin_volume[k], dtype=float).copy()
                   for k, b in enumerate(net.basins)]
        self.cb = [np.full(b.cells, float(conc)) for b in net.basins]
        self.v = (np.asarray(volume, dtype=float) / net.n)[net.channel_of]
        self.c = np.full(net.cells, float(conc))
        self.vp = np.zeros(net.pools) if pool_volume is None else np.asarray(pool_volume, dtype=float).copy()
        self.cp = np.full(net.pools, float(conc))
        self.cn = np.full(net.nodes, float(conc))
        self.split = None
        # Integral of the actual mixed node concentration over the last step.
        # Drivers multiply this by individual constant withdrawal flows to give
        # each connected store exactly what the transport substeps removed.
        self.node_concentration_time = np.zeros(net.nodes)
        self.substeps = 0  # the most substeps a step has needed
        self.out = 0.0  # mass that has left: through level boundaries and outflows to outside
        # Optional gross mass at each level boundary, excluding withdrawals and pools.
        self.boundary_export = np.zeros(net.nodes) if track_boundary_export else None
        self.inn = 0.0  # mass that has come in
        self.added = 0.0  # mass an analysis has put in (or, below 0, taken out): fdmr_plugins.transport.assimilate (#192)
        # The variance budget (`variance`): the substance's variance (conc^2 m3) each cell has lost
        # to the scheme's own mixing and to dispersion, and each node to the mixing of its waters.
        self.variance = variance
        self.mix_scheme = np.zeros(net.cells)
        self.mix_dispersion = np.zeros(net.cells)
        self.mix_junction = np.zeros(net.nodes)

    def mass(self) -> float:
        return float((self.c * self.v).sum() + (self.cp * self.vp).sum()
                     + sum((c * v).sum() for c, v in zip(self.cb, self.vb)))

    def channel_conc(self, c: int) -> np.ndarray:
        """Channel c's cells' concentrations, upstream first."""
        f = self.net.first[c]
        return self.c[f: f + self.net.n[c]]

    def at(self, c: int, x: float, *, operator: str = "legacy") -> float:
        """The concentration a distance x (m) along channel c: linear between
        its cell centres, its end nodes' mix beyond the first and last.

        The default ``legacy`` preserves the original interpolation exactly.
        Explicit ``channel_cell`` returns the finite-volume cell containing x
        (the adjacent cell at either endpoint); it is a cell mean, not a point
        reconstruction or a moving QUAL parcel. ``junction`` returns the mixed
        node value and requires an exact channel endpoint. These operators only
        read state; they never change the transport or its inventory.
        """
        if operator != "legacy":
            from .observation import channel_location

            c, x = channel_location(self.net, c, x, operator)
            if operator == "junction":
                node = self.net.up[c] if x == 0 else self.net.down[c]
                return float(self.cn[node])
            n, length = int(self.net.n[c]), float(self.net.length[c])
            cell = min(int(x * n / length), n - 1)
            return float(self.c[self.net.first[c] + cell])
        net = self.net
        n, ln = net.n[c], net.length[c]
        xs = (np.arange(n) + 0.5) * ln / n
        cc = self.channel_conc(c)
        return float(np.interp(x, np.concatenate([[0.0], xs, [ln]]),
                               np.concatenate([[self.cn[net.up[c]]], cc, [self.cn[net.down[c]]]])))

    def _budget(self, h, qf, qu, qd, up_c, dn_c, w_face, flux_c, ex, c_end, dn, w_end, face_end, q_into_node,
                ext, n_in, n_load, b_in, cb, o_node, w_in_all, mixed, v_a, v_b) -> None:
        """One substep of the variance budget (Burchard and Rennau 2008, ref:burchard2008; as
        Schlichting et al. 2023 do it online, ref:schlichting2023). The scheme's own mixing in a cell
        is what advection alone takes from the square of the concentration, carried by the same
        scheme, beyond what it takes from the concentration squared: (A(c^2) - A(c)^2), each face's
        square carried with the face's own weights. It is never below 0 where a face is a weighted
        mean of its two cells. Dispersion's is what its exchanges take; a node's, what its waters
        bring of the square less the mix's square. With what crosses the boundaries, the three
        close the budget of the square to rounding."""
        net = self.net
        n_c = len(net.n)
        c2 = self.c ** 2
        sq_face = up_c ** 2 + w_face * (dn_c ** 2 - up_c ** 2)
        sq_end = c_end ** 2 + w_end * (dn ** 2 - c_end ** 2)
        dm, dm2 = np.zeros(net.cells), np.zeros(net.cells)
        for d, fl in ((dm, qf * flux_c), (dm2, qf * sq_face)):
            np.add.at(d, net.face_left, -fl)
            np.add.at(d, net.face_right, fl)
        cn, sq_n = self.cn, self.cn ** 2
        for d, f_end, node_v in ((dm, face_end, cn), (dm2, sq_end, sq_n)):
            d[net.first] += np.where(qu > 0, qu * node_v[net.up], qu * f_end[:n_c])
            d[net.last] -= np.where(qd > 0, qd * f_end[n_c:], qd * node_v[net.down])
        c_adv = (self.c * v_a + h * dm) / v_b
        c2_adv = (c2 * v_a + h * dm2) / v_b
        self.mix_scheme += v_b * (c2_adv - c_adv ** 2)
        # Dispersion: the variance its step takes from the cell beyond what its exchanges carry of
        # the square in and out (about 2 E (c_left - c_right)^2 per face, a half to each cell;
        # exactly what the explicit step takes, so the budget closes).
        cl, cr_ = self.c[net.face_left], self.c[net.face_right]
        de, de2 = np.zeros(net.cells), np.zeros(net.cells)
        for d, fl in ((de, ex * (cl - cr_)), (de2, ex * (cl ** 2 - cr_ ** 2))):
            np.add.at(d, net.face_left, -fl)
            np.add.at(d, net.face_right, fl)
        c_new = c_adv + h * de / v_b
        self.mix_dispersion += v_b * c_adv ** 2 + h * de2 - v_b * c_new ** 2
        # A channel's end face mixes as an interior face does: what it carries of the square beyond
        # its value squared is the scheme's, here put to the cell the water leaves.
        q_out = np.maximum(q_into_node, 0.0)
        np.add.at(self.mix_scheme, net.end_cell, h * q_out * (sq_end - face_end ** 2))
        # A node mixing its waters: what arrives, as its square (channels' faces, outside's and pools'
        # waters; an outside inflow's from the mix of a node's inflows, a little under if they
        # differ), less the mix's square.
        ext_in = np.where(n_in > 0, n_in, 0.0)
        c_ext = np.where(ext_in > 0, np.where(n_in > 0, n_load, 0.0) / np.where(ext_in > 0, ext_in, 1.0), 0.0)
        sq_in = np.bincount(net.end_node, q_out * face_end ** 2, net.nodes)
        sq_in += ext_in * c_ext ** 2 + b_in * cb ** 2
        if net.pools:
            sq_in += np.bincount(net.open_node, o_node * self.cp[net.open_pool] ** 2, net.nodes)
        self.mix_junction += np.where(mixed, h * (sq_in - w_in_all * sq_n), 0.0)

    def channel_mixing(self) -> dict:
        """The variance budget so far, per channel: what the scheme and dispersion took in its
        cells (conc^2 m3), and the scheme's share of the two."""
        net = self.net
        scheme = np.bincount(net.channel_of, self.mix_scheme, len(net.n))
        disp = np.bincount(net.channel_of, self.mix_dispersion, len(net.n))
        total = scheme + disp
        return {"scheme": scheme, "dispersion": disp,
                "scheme_share": np.where(total > 0, scheme / np.where(total > 0, total, 1.0), 0.0)}

    def step(self, w: Water) -> int:
        """Carry the substance over one step; returns the substeps used.

        `node_concentration_time` records integral(C_node dt) using precisely
        the node mixture consumed by outflows at each numerical substep. It is
        a diagnostic of this step, not an additional water or substance store.
        """
        if self.tidal_return is not None:
            return self.tidal_return.advance(self, w)
        return self._advance(w)

    def _advance(self, w: Water) -> int:
        """Advance the mobile water, including any routed junction fluxes."""
        if self.split is not None and self.variance:
            raise ValueError("variance accounting requires a completely mixed junction")
        net = self.net
        self.node_concentration_time = np.zeros(net.nodes)
        nch = len(net.n)
        qu, qd = w.q_end[:, 0].astype(float), w.q_end[:, 1].astype(float)
        qf = qu[net.face_channel] + (qd - qu)[net.face_channel] * net.face_fraction  # interior faces
        lam = net.dispersion[net.face_channel]
        ex = lam * np.abs(qf) / net.dx[net.face_left]  # exchange flows
        v0, v1 = self.v.copy(), (np.asarray(w.volume, dtype=float) / net.n)[net.channel_of]
        vp0 = self.vp.copy()
        vp1 = self.vp if w.pool_volume is None else np.asarray(w.pool_volume, dtype=float)
        of = np.zeros(len(net.openings)) if w.opening_flow is None else np.asarray(w.opening_flow, dtype=float)
        n_in = np.zeros(net.nodes) if w.node_inflow is None else np.asarray(w.node_inflow, dtype=float)
        n_load = np.zeros(net.nodes) if w.node_load is None else np.asarray(w.node_load, dtype=float)
        p_in = np.zeros(net.pools) if w.pool_inflow is None else np.asarray(w.pool_inflow, dtype=float)
        p_load = np.zeros(net.pools) if w.pool_load is None else np.asarray(w.pool_load, dtype=float)
        n_out = np.zeros(net.nodes) if w.node_outflow is None else np.asarray(w.node_outflow, dtype=float)
        p_out = np.zeros(net.pools) if w.pool_outflow is None else np.asarray(w.pool_outflow, dtype=float)
        cb = np.zeros(net.nodes) if w.boundary_conc is None else np.asarray(w.boundary_conc, dtype=float)

        # What leaves each cell and pool over the step (flows and exchanges), for the substeps.
        imp_diff = self.diffusion == "implicit"
        ex_sub = np.zeros_like(ex) if imp_diff else ex
        out_cell = np.zeros(net.cells)
        np.add.at(out_cell, net.face_left, np.maximum(qf, 0.0) + ex_sub)
        np.add.at(out_cell, net.face_right, np.maximum(-qf, 0.0) + ex_sub)
        out_cell[net.first] += np.maximum(-qu, 0.0)
        out_cell[net.last] += np.maximum(qd, 0.0)
        out_pool = np.zeros(net.pools)
        if net.pools:
            np.add.at(out_pool, net.open_pool, np.maximum(-of, 0.0))
            out_pool += np.maximum(-p_in, 0.0)
        vmin = np.maximum(np.minimum(v0, v1), MIN_VOLUME)
        frac = float((out_cell * w.dt / vmin).max(initial=0.0))
        if net.pools:
            frac = max(frac, float((out_pool * w.dt / np.maximum(np.minimum(vp0, vp1), MIN_VOLUME)).max()))
        # Use ordinary explicit bank exchange where the starting water
        # supports it. A thin bank can instead pass through water the
        # cell receives within a substep, requiring a coupled solution.
        basins = []
        drains = {}
        for kb, bas in enumerate(net.basins):
            fl = np.asarray(w.basin_flow[kb], dtype=float)
            b_qf, b_qb = fl[:len(bas.face_a)], fl[len(bas.face_a):]
            vb0, vb1 = self.vb[kb].copy(), np.asarray(w.basin_volume[kb], dtype=float)
            moving = bool(np.any(b_qf) or np.any(b_qb))
            basins.append((bas, b_qf, b_qb, vb0, vb1, moving))
            if moving:
                out_bank = np.bincount(bas.bank_cell, np.maximum(-b_qb, 0.0), bas.cells)
                drains[kb] = out_bank
                frac = max(frac, float((out_bank * w.dt / np.maximum(np.minimum(vb0, vb1), MIN_VOLUME)).max()))
        s = int(min(MAX_SUBSTEPS, max(1, np.ceil(frac / COURANT))))
        self.substeps = max(self.substeps, s)
        h = w.dt / s
        coupled = [j for j, out in drains.items()
                   if (out * h > np.minimum(basins[j][3], basins[j][4])).any()]

        # Channel ends at nodes: flow into the node from the cell, and out of it.
        end_node, end_cell = net.end_node, net.end_cell
        q_into_node = np.concatenate([-qu, qd])  # + into the node
        q_from_node = np.maximum(-q_into_node, 0.0)  # into the channel from the node
        w_rec = np.bincount(end_node, q_from_node, net.nodes)  # what the node passes on into channels
        o_node = np.where(of < 0, -of, 0.0)  # pool -> node
        o_pool = np.where(of > 0, of, 0.0)  # node -> pool
        w_in = np.bincount(end_node, np.maximum(q_into_node, 0.0), net.nodes) + np.maximum(n_in, 0.0)
        w_out = np.bincount(end_node, np.maximum(-q_into_node, 0.0), net.nodes) + np.maximum(-n_in, 0.0) + n_out
        if net.pools:
            w_in += np.bincount(net.open_node, o_node, net.nodes)
            w_out += np.bincount(net.open_node, o_pool, net.nodes)
        for bas, _, b_qb, _, _, _ in basins:
            w_in += np.bincount(bas.bank_node, np.maximum(-b_qb, 0.0), net.nodes)
            w_out += np.bincount(bas.bank_node, np.maximum(b_qb, 0.0), net.nodes)
        # At a level boundary, the water continuity asks for comes from (or goes to) outside.
        b_in = np.where(net.is_boundary, np.maximum(w_out - w_in, 0.0), 0.0)
        b_out = np.where(net.is_boundary, np.maximum(w_in - w_out, 0.0), 0.0)
        w_in_all = w_in + b_in

        tvd = self.scheme in ("tvd-van-leer", "tvd-van-leer-inner")
        across = self.scheme == "tvd-van-leer"  # limited through the junctions too
        n_c = len(net.n)
        for k in range(s):
            a = (k + 0.5) / s
            v_mid = np.maximum(v0 + (v1 - v0) * a, MIN_VOLUME)
            c_end = self.c[end_cell]
            ext = np.where(n_in > 0, n_load, 0.0) + b_in * cb
            if net.pools:
                ext = ext + np.bincount(net.open_node, o_node * self.cp[net.open_pool], net.nodes)
            nonbank = ext
            for j, (bas, _, b_qb, _, _, _) in enumerate(basins):
                ext = ext + np.bincount(bas.bank_node, np.maximum(-b_qb, 0.0) * self.cb[j][bas.bank_cell], net.nodes)
            mixed = w_in_all > 1e-9
            # What leaves a channel at an end is its end cell's water, limited toward the water
            # downstream of the node (the cells the node passes water on to, by flow) as an interior
            # face is limited toward its downstream cell, where this end is all the node takes in;
            # otherwise the end cell's own. And next to a channel's end, the cell one further
            # upwind is the water arriving at the node (its feeding cells and inflows, by flow).
            face_end = c_end
            w_end, dn = np.zeros_like(c_end), c_end
            if across:
                rec = np.bincount(end_node, q_from_node * c_end, net.nodes)
                has_dn = w_rec > 1e-9
                c_dn = np.where(has_dn, rec / np.where(has_dn, w_rec, 1.0), 0.0)
                load_cells = np.bincount(end_node, np.maximum(q_into_node, 0.0) * c_end, net.nodes) + ext
                c_arriving = np.where(mixed, load_cells / np.where(mixed, w_in_all, 1.0), self.cn)
                out = q_into_node > 0
                # Only where this end is all the node takes in: at a node where waters meet, what
                # leaves a channel is still its own water, not yet the mix downstream. Limited toward
                # the mix there, the block read 2 to 2.4% fresher at 200 m than it converges to (#156).
                alone = out & (q_into_node >= (1.0 - 1e-9) * w_in_all[end_node])
                dn = np.where(has_dn[end_node] & alone, c_dn[end_node], c_end)
                jump = dn - c_end
                big = np.abs(jump) > 1e-12
                r = np.where(big, (c_end - self.c[net.end_next]) / np.where(big, jump, 1.0), 0.0)
                cr = np.minimum(np.abs(q_into_node) * h / v_mid[end_cell], 1.0)
                w_end = np.where(out, 0.5 * (1.0 - cr) * _limiter(r), 0.0)
                face_end = c_end + w_end * jump
            # Node mixes, from this substep's faces.
            channel_load = np.bincount(end_node, np.maximum(q_into_node, 0.0) * face_end, net.nodes)
            load = channel_load + ext
            self.cn = np.where(mixed, load / np.where(mixed, w_in_all, 1.0), self.cn)
            if coupled:
                from .basin import route_thin_banks

                incoming = channel_load + nonbank
                for j, (bas, _, bank, _, _, moving) in enumerate(basins):
                    if moving and j not in coupled:
                        incoming += np.bincount(bas.bank_node, np.maximum(-bank, 0.0)
                                                * self.cb[j][bas.bank_cell], net.nodes)
                route_thin_banks(basins, coupled, self.cb, self.cn, w_in_all, incoming, h, k, s)
            self.node_concentration_time += h * self.cn

            # Interior faces: limited advection and exchange.
            pos = qf >= 0
            up_c = np.where(pos, self.c[net.face_left], self.c[net.face_right])
            dn_c = np.where(pos, self.c[net.face_right], self.c[net.face_left])
            flux_c = up_c
            if tvd:
                uu = np.where(pos, net.left_left, net.right_right)
                has = uu >= 0
                uu_c = np.where(has, self.c[np.where(has, uu, 0)], up_c)
                if across:  # next to an end: the water arriving at that end's node
                    at_node = np.where(pos, net.up[net.face_channel], net.down[net.face_channel])
                    uu_c = np.where(has, uu_c, c_arriving[at_node])
                    has = np.ones_like(has)
                jump = dn_c - up_c
                safe = np.where(np.abs(jump) > 1e-12, jump, 1.0)
                r = np.where(np.abs(jump) > 1e-12, (up_c - uu_c) / safe, 0.0)
                v_up = np.where(pos, v_mid[net.face_left], v_mid[net.face_right])
                cr = np.minimum(np.abs(qf) * h / v_up, 1.0)
                w_face = np.where(has, 0.5 * (1.0 - cr) * _limiter(r), 0.0)
                flux_c = up_c + w_face * jump
            if self.variance:
                v_a = np.maximum(v0 + (v1 - v0) * (k / s), MIN_VOLUME)
                v_b = np.maximum(v0 + (v1 - v0) * ((k + 1) / s), MIN_VOLUME)
                self._budget(h, qf, qu, qd, up_c, dn_c, w_face if tvd else np.zeros_like(qf), flux_c, ex_sub,
                             c_end, dn, w_end, face_end, q_into_node, ext, n_in, n_load, b_in, cb, o_node,
                             w_in_all, mixed, v_a, v_b)
            f = qf * flux_c if imp_diff else (qf * flux_c + ex * (self.c[net.face_left] - self.c[net.face_right]))  # left -> right
            dm = np.zeros(net.cells)
            np.add.at(dm, net.face_left, -f)
            np.add.at(dm, net.face_right, f)
            # Channel ends.
            f_first, f_last = face_end[:n_c], face_end[n_c:]
            dm[net.first] += np.where(qu > 0, qu * self.cn[net.up], qu * f_first)
            dm[net.last] -= np.where(qd > 0, qd * f_last, qd * self.cn[net.down])
            if self.split is not None:
                self.split.route(dm, q_into_node, w_in_all, face_end, self.cn, h)
            if self.tidal_return is not None:
                self.tidal_return.route(dm, q_into_node, w_in_all, face_end, h)
            m = self.c * np.maximum(v0 + (v1 - v0) * (k / s), MIN_VOLUME) + h * dm
            # Pools.
            if net.pools:
                vp_a = np.maximum(vp0 + (vp1 - vp0) * (k / s), MIN_VOLUME)
                dp = np.bincount(net.open_pool, o_pool * self.cn[net.open_node] - o_node * self.cp[net.open_pool],
                                 net.pools).astype(float, copy=False)
                dp += np.where(p_in > 0, p_load, p_in * self.cp) - p_out * self.cp
                self.inn += h * float(np.where(p_in > 0, p_load, 0.0).sum())
                self.out += h * float((np.where(p_in < 0, -p_in * self.cp, 0.0) + p_out * self.cp).sum())
                mp = self.cp * vp_a + h * dp
                vp_b = np.maximum(vp0 + (vp1 - vp0) * ((k + 1) / s), MIN_VOLUME)
                self.cp = mp / vp_b
            for j, (bas, b_qf, b_qb, vb0, vb1, moving) in enumerate(basins):
                if moving and j not in coupled:
                    self.cb[j] = _basin_step(bas, b_qf, b_qb, self.cb[j], self.cn, h, vb0 + (vb1 - vb0) * (k / s),
                                             vb0 + (vb1 - vb0) * ((k + 1) / s))
            self.inn += h * float((np.where(n_in > 0, n_load, 0.0) + b_in * cb).sum())
            self.out += h * float(((np.maximum(-n_in, 0.0) + n_out + b_out) * self.cn).sum())
            if self.boundary_export is not None:
                self.boundary_export += h * b_out * self.cn
            v_b = np.maximum(v0 + (v1 - v0) * ((k + 1) / s), MIN_VOLUME)
            c_after_adv = m / v_b
            if imp_diff:
                c_after_diff = _implicit_channel_diffusion(net, ex, c_after_adv, h, v_b)
                if self.variance:
                    cl, cr_ = c_after_diff[net.face_left], c_after_diff[net.face_right]
                    de2 = np.zeros(net.cells)
                    fl2 = ex * (cl ** 2 - cr_ ** 2)
                    np.add.at(de2, net.face_left, -fl2)
                    np.add.at(de2, net.face_right, fl2)
                    self.mix_dispersion += v_b * c_after_adv ** 2 + h * de2 - v_b * c_after_diff ** 2
                self.c = c_after_diff
            else:
                self.c = c_after_adv
        # The step's end: the driver's volumes, concentrations kept.
        self.v = v1.copy()
        if w.pool_volume is not None:
            self.vp = vp1.copy()
        for j, (_, _, _, _, vb1, _) in enumerate(basins):
            self.vb[j] = vb1.copy()
        _ = nch
        return s
