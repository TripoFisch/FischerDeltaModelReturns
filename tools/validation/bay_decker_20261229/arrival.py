"""Resolve two arriving river faces across the outgoing 495 strips."""

import numpy as np
from fdmr_plugins.salinity import from_conductance
from fdmr_plugins.stratification import density
from flow_truth import channels
from sensor import Meter

from decker_io import save


def orientation():
    axes = channels()
    truth, line = axes[495]
    width = truth["width_m"]
    junction = np.array(line.coords[-1])
    direction = junction - line.interpolate(line.length - width).coords[0]
    left = np.array([-direction[1], direction[0]]) / np.linalg.norm(direction)
    points = {}
    for key in (433, 434):
        meta, geom = axes[key]
        if meta["up"] == 353:
            pos = geom.interpolate(width)
        else:
            assert meta["down"] == 353
            pos = geom.interpolate(geom.length - width)
        points[key] = float((np.array(pos.coords[0]) - junction) @ left)
    assert points[434] > 0 > points[433]
    return {
        "junction_utm10": junction.tolist(),
        "reference_width_m": width,
        "left_m": points,
    }


def sorted_rate(draw, alpha, groups):
    """One source supplies a contiguous fraction of total outflow.

    Treat tied positions equally per unit of water. Preserve the selected
    source fraction exactly, including for lanes that do not receive water.
    """
    amounts = np.bincount(groups, weights=draw)
    before = np.r_[0, amounts.cumsum()[:-1]]
    used = np.clip(alpha * draw.sum() - before, 0.0, amounts)
    shares = np.divide(used, amounts, out=np.zeros_like(used), where=amounts > 0)
    return draw * shares[groups]


def transfer(draw, q, face, supply, groups):
    """Move only the incoming pair's proportional share, keeping total salt."""
    alpha = q[0] / q.sum()
    selected = sorted_rate(draw, alpha, groups)
    weight = q.sum() / max(supply, draw.sum())
    assert 0 <= weight <= 1 + 1e-12
    assert (
        weight * np.array([selected.sum(), (draw - selected).sum()]) <= q + 1e-8
    ).all()
    delta = weight * (selected - alpha * draw) * (face[0] - face[1])
    return delta


class Front(Meter):
    def __init__(self, tr, g, j, mode):
        assert mode in ("frontnull", "across", "deep", "combined")
        super().__init__(tr, g, "test", "memory")
        self.method = mode
        self.geometry = orientation()
        self.north = g.channel_ids.index(433)
        self.south = g.channel_ids.index(434)
        self.junction = g.node_ids.index(353)
        self.j = j
        self.captures = []
        self.total = self.eligible = self.reweighted = 0.0
        self.error = self.rate_count = 0

    def activate(self):
        super().activate()
        net = self.tr.net
        self.first = self.tr.split
        self.incoming = np.array([self.north + len(net.n), self.south])
        self.outgoing = self.rows[self.j][0] + len(net.n)
        self.dst = net.end_cell[self.outgoing]
        ports = np.r_[self.incoming, self.outgoing]
        assert (net.end_node[ports] == self.junction).all()
        if self.first is not None:
            assert set(ports).isdisjoint(self.first.ports)
        if self.tr.tidal_return is not None:
            ret = self.tr.tidal_return
            assert ret.branch not in ports and ret.approach not in ports
        self.tr.split = self

    def route(self, dm, flows, total, face, mixed, dt):
        if self.first is not None:
            self.first.route(dm, flows, total, face, mixed, dt)
        self.rate_count += 1
        draw = np.maximum(-flows[self.outgoing], 0.0)
        self.total += dt * draw.sum()
        q = flows[self.incoming]
        if draw.sum() <= 1e-9 or q.min() <= 1e-9:
            return
        source = face[self.incoming]
        self.eligible += dt * draw.sum()
        rate = np.zeros_like(draw)
        if self.method != "frontnull":
            # Lanes 0 and 3 are the right side, near the source in 433.
            groups = np.array([0, 1, 2, 0, 1, 2])
            if self.method == "deep":
                rho = density(from_conductance(source))
                groups = np.array([0, 0, 0, 1, 1, 1])
                if rho[0] > rho[1]:
                    groups = 1 - groups
                elif rho[0] == rho[1]:
                    groups[:] = 0
            rate = transfer(draw, q, source, total[self.junction], groups)
            delivered = draw * mixed[self.junction] + rate
            assert delivered.min() >= -1e-8
            err = abs(rate.sum()) / max(1.0, delivered.sum())
            self.error = max(self.error, err)
            assert self.error < 1e-10
            dm[self.dst] += rate
            self.reweighted += dt * abs(rate).sum() / 2
        self.captures.append((dt, *q, *source, draw.sum(), abs(rate).sum() / 2))

    def diagnostics(self):
        a = np.array(self.captures)
        return {
            "axes": self.geometry,
            "substeps": self.rate_count,
            "coincident_steps": len(a),
            "peak_residual": self.error,
            "total_draw_m3": self.total,
            "eligible_draw_m3": self.eligible,
            "eligible_fraction": self.eligible / self.total,
            "reweighted_conductance_m3": self.reweighted,
            "median_active_difference": float(np.median(abs(a[:, 3] - a[:, 4])))
            if len(a)
            else None,
            "weighted_active_difference": float(
                np.average(abs(a[:, 3] - a[:, 4]), weights=a[:, 0] * a[:, 5])
            )
            if len(a)
            else None,
        }


if __name__ == "__main__":
    save("orientation.json", orientation())
