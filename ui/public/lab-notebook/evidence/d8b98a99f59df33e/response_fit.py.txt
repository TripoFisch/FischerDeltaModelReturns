"""Challenge the phase response with structured outages and brief turns.

Use the original clock and separate freeze and evaluation processes. None
of these point estimates is used for hydraulic forcing.
"""

from unittest.mock import patch

import rotation as prev
from rotation import (
    CASES,
    SCR,
    TR,
    coeff,
    data,
    digest,
    fit_sparse,
    forecast,
    history,
    json,
    mean,
    mt,
    np,
    pivot,
    predict,
    save,
    shift_parameters,
)

EXTRA = ("slack", "peak", "shiftgap", "tailgone", "random")
DIR = SCR / "response"
DIR.mkdir(exist_ok=True)


def soften(q):
    # Quarter-hour shoulders on the original five-minute clock.
    x = np.pad(q, (3, 3), mode="edge")
    return 0.25 * (x[:-6] + x[6:]) + 0.5 * q


def islands(q):
    y = q.copy()
    ends = np.flatnonzero(np.diff(np.signbit(q))) + 1
    for a, b in zip(ends, ends[1:]):
        if b - a >= 6 or a == 0 or b == len(q):
            continue
        if np.signbit(q[a - 1]) != np.signbit(q[b]):
            continue
        y[a:b] = np.linspace(q[a - 1], q[b], b - a + 2)[1:-1]
    return y


def proposals(x, y, water, demand):
    original = coeff(x, y)
    selected = original if original is not None else fit_sparse(x, y, "level")
    other = original if original is not None else fit_sparse(x, y, "linear")
    h, theta = shift_parameters(selected)
    wave = water - mean(water)
    ix = np.arange(len(wave))

    def turn(scale, offset):
        return water + pivot(scale * np.interp(ix + 12 * offset, ix, wave) - wave)

    literal = turn(*shift_parameters(original))
    start = turn(h, theta)
    move = start - water
    rms = lambda a: np.sqrt(np.mean(a * a))
    z = dict(
        solver=water,
        existing=predict(water, original),
        literal=literal,
        start=start,
        trend=turn(*shift_parameters(other)),
        gain=turn(h, 0.0),
        limited=water + move * min(1.0, 0.05 * rms(wave) / max(1.0e-12, rms(move))),
    )
    for name, width in (("zone", 0.25), ("wide", 0.50)):
        # Smooth hinge with a quarter slope inside the uncertain zone.
        lag = np.sign(theta) * max(0.25 * abs(theta), abs(theta) - width)
        z[name] = turn(h, lag)
    change = np.zeros_like(wave)
    residual = change
    if demand is not None and selected is not None:
        change = (demand - mean(demand)) - (start - mean(start))
        t = np.arange(1, len(water) + 1) / 12
        H = mt.basis(t, mt.DETAILED[:6])
        residual = change - H @ np.linalg.lstsq(H, change, rcond=None)[0]
    z["blend"] = start + pivot(change) / 16
    z["residual"] = start + pivot(residual) / 16
    for name, filtered in [
        ("three", soften(start)),
        ("five", soften(soften(start))),
        ("island", islands(start)),
    ]:
        z[name] = (
            start + pivot(filtered - start) if selected is not None else start.copy()
        )
    volume = max(
        abs((a - water).sum()) / max(1.0, abs(water).sum()) for a in z.values()
    )
    assert volume < 1e-10 and all(np.isfinite(a).all() for a in z.values())
    return z, dict(
        phase_minutes=60 * theta,
        gain=h,
        valid=original is not None,
        sparse=selected is not None,
        volume=float(volume),
        demand=demand is not None,
        observed=int(np.isfinite(y).sum()),
    )


def mask(series, issue, test):
    t = issue + np.arange(-287, 1) * 900
    y = np.array([series.get(int(i), [np.nan])[0] for i in t])
    j = np.flatnonzero(np.isfinite(y))
    a = j[np.argsort(abs(y[j]), kind="stable")]
    k = len(a) // 4
    drop = dict(
        slack=a[:k],
        peak=a[len(a) - k :],
        shiftgap=np.arange(288)[(np.arange(288) // 12) % 4 == 1],
        tailgone=np.arange(240, 288),
        random=np.random.default_rng(int(issue)).choice(j, k, replace=False),
    )
    exclude = set(t[drop[test]])
    return {
        int(i): series[int(i)]
        for i in (issue + np.arange(1 - 60 * 96, 1) * 900)
        if int(i) in series and int(i) not in exclude
    }


def freeze():
    db = data()
    regs = json.loads((TR / "public-flow.json").read_text())
    records = {}
    locked = json.loads((prev.mt.HERE / "rotation-lock.json").read_text())
    for case in CASES:
        st, _ = history(case)
        w, _, g, i, _, _, clock = st[:7]
        mid = clock[1:] - 150
        for ch in mt.CHANNEL:
            j = g.channel_ids.index(ch)
            f = regs[str(ch)]["fraction"]
            flow = w.flow[1:, j].astype(float) @ np.array([1 - f, f])
            for row in prev.scenarios() + [(k, 0, 0, 0, 1.0, False) for k in EXTRA]:
                name = f"{case}-{ch}-{row[0]}"
                archive = mask(db[ch], clock[i], row[0]) if row[0] in EXTRA else db[ch]
                with patch.object(prev, "options", proposals):
                    item = forecast(row, mid, flow, clock, archive, clock[i], clock[-1])
                if item is None:
                    continue
                t, z, info = item
                hashes = {k: digest(a) for k, a in z.items()}
                if row[0] not in EXTRA:
                    for key in ("existing", "solver", "literal"):
                        assert locked[name]["hash"][key] == hashes[key]
                np.savez_compressed(DIR / f"{name}.npz", time=t, **z)
                records[name] = dict(**info, hash=hashes)
        print(case, len(records), flush=True)
        del st, w
    save("response-lock.json", records)


if __name__ == "__main__":
    freeze()
