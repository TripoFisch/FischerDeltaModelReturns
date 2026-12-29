"""Displacement at point locations using archived reference flow and storage."""

from september import archived, origin
from seed_cloud import rt
from coupled import HIST
from contextlib import chdir
from past_only import *
from sherman import save


def motion(c):
    st = archived()
    p = json.loads((HERE / "september-cloudzero-forecast.json").read_bytes())[
        "locations"
    ][:43]
    w, _, g, i, j, tr, t = st[:7]
    target = origin + 900 * np.arange(1, 1345)
    np.testing.assert_array_equal(target, t[i + 3 : j + 1 : 3])
    ix = np.asarray([a[1] for a in p])
    r = np.asarray([a[2] for a in p]) / g.net.length[ix]
    assert (r >= 0).all() and (r <= 1.0 + 1.0e-9).all()
    f = w.flow[i - 299 : j + 1, ix].astype(float)
    q = f[..., 0] * (1 - r) + f[..., 1] * r
    v = w.volume[i - 299 : j + 1, ix].astype(float)
    assert (v > 0).all()
    step = q * 300 / v
    # Prior tidal excursion per half-tide, in local channel lengths.
    amp = abs(step[:300]).sum(axis=0) / 4.0
    d = step[300:]
    travel = abs(d).cumsum(0)[2::3]
    net = np.maximum.accumulate(abs(d.cumsum(0)), axis=0)[2::3]
    flip = (np.sign(d) * np.sign(step[299]) < 0).cumsum(0)[2::3]
    assert travel.shape == (len(target), 43)
    out = dict(travel=travel, net=net, flip=flip, amp=amp)
    np.savez_compressed(SCR / (c + "-motion.npz"), **out)
    return dict(
        channels=np.asarray(g.channel_ids, dtype=object)[ix].tolist(),
        hash={k: digest(x) for k, x in out.items()},
        least=travel[-1].min(),
        most=travel[-1].max(),
        noreversal=(flip[-1] == 0).sum(),
        zero=(travel[-1] == 0).sum(),
        count=len(target),
    )


if __name__ == "__main__":
    save("sep18-point-motion.json", motion("sep18"))
