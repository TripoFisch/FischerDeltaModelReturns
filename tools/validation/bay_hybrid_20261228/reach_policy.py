"""Reach policy for one conservative transport solve.

All unmarked donors keep the existing limiter. The optional two-bin policy
retains the order of water within marked cells, using the exact same flux
at receiver and sender. No observation or QUAL output enters this policy.
"""

import hashlib
from pathlib import Path
import shutil
import numpy as np

REACHES = (41, 51, 436, 438)
BIN_ARMS = ("flat", "ordered", "antioch")


def prepare(source, dest):
    """Install a small opt-in extension in a disposable, pinned research copy."""
    src = Path(source) / "fdmr_plugins"
    path = src / "transport/__init__.py"
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "4abd878fb7a6e1b789871e5d3f2b070411465e15eb21e019152e184ee2f75cff"
    )
    dst = Path(dest) / "fdmr_plugins"
    shutil.copytree(src, dst)
    code = path.read_text()
    hooks = [
        (
            "        s = int(min(MAX_SUBSTEPS",
            """        policy=getattr(self,"reach_policy",None)
        if policy is not None:
            assert not imp_diff and not self.variance and self.tidal_return is None
            policy.begin(qu,qd,qf,ex)
""",
        ),
        (
            "            # Node mixes, from this substep",
            """            if policy is not None:
                face_end=policy.ends(self.c,face_end,h,v0+(v1-v0)*(k/s))
""",
        ),
        (
            "            f = qf * flux_c if imp_diff",
            """            if policy is not None:
                flux_c=policy.inside(self.c,flux_c,up_c)
""",
        ),
        (
            "            dm = np.zeros(net.cells)",
            """            if policy is not None and policy.binned:
                idx=policy.faces
                f[idx]=qf[idx]*flux_c[idx]
""",
        ),
        (
            "            c_after_adv = m / v_b",
            """            if policy is not None and policy.binned:
                policy.finish(m,v_b,flux_c,self.cn)
""",
        ),
    ]
    for token, insertion in hooks:
        assert code.count(token) == 1, token
        code = code.replace(token, insertion + token)
    (dst / "transport/__init__.py").write_text(code)


class Policy:
    def __init__(self, tr, channels, arm, *, retain=()):
        self.net = net = tr.net
        self.arm = arm
        self.binned = arm in BIN_ARMS
        if arm not in (*BIN_ARMS, "baseline", "one", "mean", "nodes", "edge"):
            raise ValueError(arm)
        if not channels or len(channels) != len(set(channels)):
            raise ValueError("invalid reach set")
        self.cells = i = np.flatnonzero(np.isin(net.channel_of, channels))
        self.mark = mark = np.zeros(net.cells, dtype=bool)
        mark[i] = True
        self.reference = None
        if arm == "baseline":
            mark[:] = False
        if arm == "one":
            mark[:] = False
            self.reference = int(i[0])
            mark[self.reference] = True
            retain = (self.reference,)
        if arm == "edge":
            mark[:] = False
            mark[net.first[channels]] = mark[net.last[channels]] = True
        if len(retain):
            if self.binned:
                raise ValueError("ordered storage requires an entire reach")
            selected = np.array(retain, dtype=int)
            if not np.isin(selected, i).all():
                raise ValueError("baseline cells must belong to selected reaches")
            mark[selected] = False
        self.ends_mask = mark[net.end_cell]
        self.faces = f = np.flatnonzero(np.isin(net.face_channel, channels))
        self.step_error = 0.0
        self.water = 0.0
        self.peak = 0.0
        self.steps = 0
        self.calls = 0
        if self.binned:
            # Exclude other mechanisms that would also edit this inventory.
            if tr.split is not None:
                assert not np.any(mark[np.array(tr.split.cells, dtype=int)])
            # Flooded bank_cell indices are local to their basin. They communicate through node concentrations, never directly through this face.
            self.a = tr.c[i].copy()
            self.b = self.a.copy()
            self.ch = j = np.asarray(channels)
            self.up = np.searchsorted(i, net.first[j])
            self.down = np.searchsorted(i, net.last[j])
            self.il = np.searchsorted(i, net.face_left[f])
            self.ir = np.searchsorted(i, net.face_right[f])
            self.edge = np.r_[j, j + len(net.n)]
            assert np.all(i[self.il] == net.face_left[f]) and np.all(
                i[self.ir] == net.face_right[f]
            )
        tr.reach_policy = self

    def begin(self, qu, qd, qf, ex):
        self.calls += 1
        net = self.net
        self.donor = np.where(qf >= 0, net.face_left, net.face_right)
        self.replace = (
            self.mark[self.donor]
            if self.arm != "nodes"
            else np.zeros_like(qf, dtype=bool)
        )
        if self.binned:
            j = self.ch
            self.ql = ql = np.zeros(len(self.cells))
            self.qr = qr = ql.copy()
            ql[self.up] = qu[j]
            qr[self.down] = qd[j]
            ql[self.ir] = qr[self.il] = qf[self.faces]
            self.rate = ex[self.faces]
            self.go = qf[self.faces] >= 0

    def ends(self, c, values, h, volumes):
        self.steps += 1
        sel = self.ends_mask
        result = values.copy()
        result[sel] = c[self.net.end_cell[sel]]
        if self.binned:
            # Take contributions in parcel order, even when both ends drain.
            self.h = h
            self.half = v = volumes[self.cells] * 0.5
            assert np.all(v > 0)
            left = self.left = h * np.maximum(-self.ql, 0)
            right = self.right = h * np.maximum(self.qr, 0)
            assert np.all(left + right <= 2 * v + 1e-9)
            excess = np.maximum(0, left - v) / np.where(left > 0, left, 1.0)
            self.west = self.a + (self.b - self.a) * excess
            excess = np.maximum(0, right - v) / np.where(right > 0, right, 1.0)
            self.east = self.b + (self.a - self.b) * excess
            result[self.edge] = np.r_[self.west[self.up], self.east[self.down]]
        return result

    def inside(self, c, values, upstream):
        result = values.copy()
        result[self.replace] = upstream[self.replace]
        if self.binned:
            result[self.faces] = np.where(
                self.go, self.east[self.il], self.west[self.ir]
            )
        return result

    def finish(self, m, vol, flux, node):
        i = self.cells
        v = vol[i]
        net = self.net
        before = m[i]
        left = np.maximum(0, self.ql) * self.h
        right = np.maximum(0, -self.qr) * self.h
        ca = np.empty_like(v)
        cb = np.empty_like(v)
        ca[self.up] = node[net.up[self.ch]]
        ca[self.ir] = flux[self.faces]
        cb[self.down] = node[net.down[self.ch]]
        cb[self.il] = flux[self.faces]
        # Retained part of each original half after withdrawals, measured
        # in pre-step volume coordinates. Roundoff in water closure changes
        # the partition coordinate only, never the mass passed at a face.
        lo, hi = self.left, 2 * self.half - self.right
        u = np.maximum(0, np.minimum(hi, self.half) - lo)
        w = np.maximum(0, hi - np.maximum(lo, self.half))
        total = left + u + w + right
        drift = float(np.max(abs(total - v) / v))
        self.water = max(self.water, drift)
        assert drift < 1.0e-4, drift
        cursor = 0.5 * total
        first = np.zeros_like(v)
        check = first.copy()
        for size, conc in ((left, ca), (u, self.a), (w, self.b), (right, cb)):
            take = np.minimum(size, cursor)
            first += take * conc
            check += size * conc
            cursor -= take
        # The single face ledger is authoritative for total mass.
        a = 2 * first / v
        b = 2 * (before - first) / v
        err = float(np.max(abs(check - before) / np.maximum(1, abs(before))))
        assert err < 1e-8, err
        mean = before / v
        # Mix the same exchanged volume with each sub-bin in proportion
        # to its water, so the departure mass equals E times cell mean.
        l, r = self.il, self.ir
        rate = self.rate * self.h
        amount = np.zeros_like(v)
        load = amount.copy()
        amount[l] += rate
        amount[r] += rate
        load[l] += rate * mean[r]
        load[r] += rate * mean[l]
        frac = amount / v
        assert frac.max() <= 1 + 1.0e-12
        self.a = a * (1 - frac) + load / v
        self.b = b * (1 - frac) + load / v
        after = 0.5 * (self.a + self.b)
        err = max(
            err, float(abs(after @ v - before.sum()) / max(1.0, abs(before.sum())))
        )
        self.step_error = max(self.step_error, err)
        assert err < 1.0e-8 and min(self.a.min(), self.b.min()) >= 0
        if self.arm == "flat":
            self.a = after.copy()
            self.b = after.copy()
        self.peak = max(self.peak, float(abs(self.a - self.b).max()))
        m[i] = after * v
