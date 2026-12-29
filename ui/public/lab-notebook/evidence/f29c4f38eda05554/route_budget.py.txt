"""Directional port ledger in water m3 and integrated EC × water, a proxy only."""

import numpy as np
from breach import HERE, save
from replay_tide import CASES


def split(base, new):
    v0, m0 = base
    v1, m1 = new
    row = dict(
        water0=v0,
        water1=v1,
        delta_volume=v1 - v0,
        load0=m0,
        load1=m1,
        delta_load=m1 - m0,
    )
    if min(v0, v1) <= 0:
        row["unsupported"] = m1 - m0
        return row
    c0, c1 = m0 / v0, m1 / v1
    flow = (v1 - v0) * (c0 + c1) / 2
    salt = (c1 - c0) * (v0 + v1) / 2
    error = abs(flow + salt - (m1 - m0)) / max(1.0, m1, m0)
    assert error < 1e-12
    row.update(ec0=c0, ec1=c1, water_effect=flow, supply_effect=salt, residual=error)
    return row


def ports(z, r):
    assert z["ports"].shape == r["ports"].shape
    for k in ("keys", "channels", "t"):
        np.testing.assert_array_equal(z[k], r[k])
    keys = z["keys"]
    p, q = z["ports"], r["ports"]
    assert np.min(p) >= -1.0e-6 and np.min(q) >= -1.0e-6
    assert len(set(map(tuple, keys))) == len(keys)
    report = {}
    for band, a, b in [("whole", 0, len(p)), ("week2", 7 * 288, len(p))]:
        book = report[band] = {}
        for k, d in [("arrival", 0), ("departure", 2)]:
            x = p[a:b, :, d : d + 2].sum(0)
            y = q[a:b, :, d : d + 2].sum(0)
            book[k] = {
                str(n) + "/" + str(j): split(x[m], y[m])
                for m, (n, j) in enumerate(keys)
            }
            book[k + "_totals"] = {
                str(n): split(x[keys[:, 0] == n].sum(0), y[keys[:, 0] == n].sum(0))
                for n in np.unique(keys[:, 0])
            }
    return report


def run():
    data = {}
    for c in CASES:
        with (
            np.load(HERE / (c + "-route.npz")) as z,
            np.load(HERE / (c + "-path.npz")) as r,
        ):
            data[c] = ports(z, r)
    save("route-attribution.json", data)
    for k in ("arrival", "departure"):
        block = [d["whole"][k] for d in data.values()]
        for key in block[0]:
            if int(key.split("/")[0]) not in (93, 99, 121, 43, 92, 240, 352):
                continue
            if any("unsupported" in p[key] for p in block):
                continue
            changes = np.array(
                [
                    [
                        p[key][n]
                        for n in (
                            "delta_volume",
                            "water_effect",
                            "supply_effect",
                            "delta_load",
                        )
                    ]
                    for p in block
                ]
            )
            gains = (changes[:, 3] > 0).sum()
            print(
                k[0],
                key,
                int(gains),
                np.round(np.median(changes, axis=0) / [1e6, 1e9, 1e9, 1e9], 2).tolist(),
            )


if __name__ == "__main__":
    run()
