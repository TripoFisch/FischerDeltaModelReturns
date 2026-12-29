"""Conservative, constant side inventories beside the existing transport grid."""
import numpy as np
from dataclasses import replace

ARMS = {
    "control": (0, 0, 0, "none"),
    "wide": (1560, 0, 0, "prism"),
    "narrow": (950, 0, 0, "prism"),
    "ribbon": (950, 0, 0, "none"),
    "willow": (0, 1, 0, "none"),
    "fingers": (0, 2, 0, "prism"),
    "blind": (0, 2, 0, "none"),
    "cut": (0, 0, 1, "prism"),
    "half": (0, 0, .5, "prism"),
    "pocket": (0, 0, 1, "none"),
    "network": (950, 2, 1, "prism"),
    "sealed": (950, 2, 1, "none"),
    "day": (950, 2, 1, "day"),
}


def exchanged(mobile, side, volume):
    """Scalar exchange weight for a closed pair over one step."""
    rate = 1.0 / mobile + 1.0 / side
    return -np.expm1(-volume * rate) / rate


def partition(w, g, tr, i, last, name, pool):
    width, west, amplitude, mode = ARMS[name]
    assert g.dt == 300 and i >= 300
    window = slice(i-300, i+1)
    active = replace(w, volume=w.volume.astype(float), pool_volume=w.pool_volume.astype(float))
    rec = {}
    # A constant deduction leaves each original change in stored water intact.
    # Store per-cell amounts. Neither a wetting event nor future low water
    # may resize the compartment after issue.
    stores = []
    for key, amount in ((297, width), (205, amplitude), ("discovery", west)):
        if not amount:
            continue
        is_pool = key == "discovery"
        a = pool if is_pool else g.channel_ids.index(key)
        count = 1 if is_pool else int(g.net.n[a])
        first = a if is_pool else int(g.net.first[a])
        sl = slice(first, first+count)
        v = (active.pool_volume if is_pool else active.volume)[:, a]
        low, high = v[window].min(), v[window].max()
        if key == 297:
            split = [("sherman", low * (1-width/1900), mode)]
        elif key == 205:
            split = [("doughty", amplitude * (high-low), mode)]
        else:
            split = [("willow", low*.321/2.387, "none")]
            if west == 2:
                split.append(("west", low*1.255*(1-.3722)/2.387, mode))
        size = sum(q for _, q, _ in split)
        assert 0 < size < low and v[i:last+1].min() > size
        old = v[i:last+1].copy()
        v[i:last+1] -= size
        dv = np.abs(np.diff(old))/count
        err = np.max(np.abs(np.diff(v[i:last+1])-np.diff(old)))
        assert err < 1e-7
        (tr.vp if is_pool else tr.v)[sl] -= size/count
        for label, reserve, rule in split:
            y = (tr.cp if is_pool else tr.c)[sl].copy()
            assert y.size == count
            stores.append((is_pool, sl, reserve/count, rule, y, dv, label))
            rec[label] = dict(amount=reserve, cells=count, pre_min=low, pre_max=high,
                              initial=y.mean(), steps=0, exchange=0., mode=rule,
                              minimum_active=v[i:last+1].min(), water_step_error=err,
                              initial_mass=y.sum()*(reserve/count))
    whole = []
    def step(r, block):
        recovered = 0.
        for is_pool, sl, slow, rule, y, dv, label in stores:
            x = (block.cp if is_pool else block.c)[sl]
            m = (block.vp if is_pool else block.v)[sl]
            flow = dv[r-i-1] if rule == "prism" else slow*g.dt/90000 if rule == "day" else 0.
            if flow:
                transfer = exchanged(m, slow, flow)*(y-x)
                x += transfer/m
                y -= transfer/slow
            item = rec[label]
            item["exchange"] += flow*y.size
            item["steps"] += 1
            if is_pool:
                recovered += slow*y.sum()
        if (r-i)%3 == 0:
            whole.append((block.vp[pool]*block.cp[pool]+recovered)/w.pool_volume[r,pool])

    def finish():
        for _, _, slow, _, y, _, label in stores:
            assert np.isfinite(y).all() and y.min() >= 0
            rec[label].update(final=y.mean(), final_mass=slow*y.sum())
            assert rec[label]["steps"] == last-i
        assert len(whole) == (last-i)//3 and min(whole) >= 0
        return rec, np.asarray(whole)
    return active, step, finish
