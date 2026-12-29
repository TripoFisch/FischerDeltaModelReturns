"""Signed flows and background errors on separate, unaltered clocks."""

from coupled import history
from current import data, mt, CASES, SCR, HERE, TR, json, np
from western_score import observations, FOLDER
from meter_ec import digest
import sys
import pandas as pd


def read(c, db):
    st, _ = history(c)
    w, _, g, i, _, _, clock = st[:7]
    stations = json.loads((TR / "public-flow.json").read_text())
    control = json.loads((FOLDER / "verification.json").read_text())
    prior = json.loads((HERE / f"{c}-mud-past.json").read_text())
    loc = json.loads((HERE / f"{c}-blind-map.json").read_text())
    origin = clock[i]
    sets = []
    with (
        np.load(SCR / (c + "-mud-past.npz")) as v,
        np.load(SCR / (c + "-antecedents.npz")) as a,
    ):
        assert digest(v["sample"]) == prior["sample"]
        np.testing.assert_array_equal(v["t"], a["t"])
        assert a["t"][-1] == origin
        sets.append(("prior", a["t"][2::3], a["E"][2::3], v["sample"][2::3, ::2]))
    with np.load(SCR / "extra" / (c + "-frozen.npz")) as a:
        t = a["t"]
        obs = np.column_stack(
            [observations(c, p, t, control)[0]["E"]["ec"] for p in ["SNC", "CYG"]]
        )
        sets.append(("scored", t, obs, a["cloudzero"][:, ::2]))
    channels = [*mt.CHANNEL, 462, 463, 465, 470, 474, 476, 477, 522]
    geo = []
    u = g.net
    for ch in channels:
        j = g.channel_ids.index(ch)
        geo.append(
            dict(
                channel=ch,
                length=u.length[j],
                start=g.node_ids[u.up[j]],
                end=g.node_ids[u.down[j]],
            )
        )
    raw = []
    for period, t, obs, mod in sets:
        assert np.all(np.diff(t) == 900)
        d = pd.DataFrame(dict(time=t, phase=period, case=c, h=(t - origin) / 3600))
        for j, p in enumerate(["SNC", "CYG"]):
            assert loc["points"][2 * j][0] == p + "-agency"
            d[p + "true"] = obs[:, j]
            d[p + "model"] = mod[:, j]
            d[p] = mod[:, j] - obs[:, j]
            d[p + "bg"] = d[p].rolling(100, min_periods=80).mean()
        for ch in channels:
            j = g.channel_ids.index(ch)
            a, b = (0, i) if period == "prior" else (i, len(clock) - 1)
            q = w.flow[a + 1 : b + 1, j].astype(float)
            time = clock[a + 1 : b + 1] - 150
            if ch in mt.CHANNEL:
                frac = stations[str(ch)]["fraction"]
                v = np.interp(t, time, q @ np.array([1 - frac, frac]))
                if period == "scored":
                    with np.load(SCR / f"{c}-current{ch}.npz") as z:
                        np.testing.assert_array_equal(t, z["targets"])
                        np.testing.assert_allclose(
                            v, np.interp(t, z["t"], z["solver"]), atol=0.0001
                        )
                d[f"m{ch}"] = v
                d[f"o{ch}"] = [db[ch].get(int(k), (np.nan,))[0] for k in t]
            else:
                for side in range(2):
                    d[f"q{ch}x{side}"] = np.interp(t, time, q[:, side])
        raw.append(d)
    pd.concat(raw).to_csv(SCR / (c + "-slough-check.csv"), index=False)
    pd.DataFrame(geo).to_csv(HERE / (c + "-slough-endpoints.csv"), index=False)


def crossings(x):
    times = {}
    for s in [-1, 1]:
        a = x * s
        j = np.flatnonzero((a[1:] >= 0) & (a[:-1] < 0))
        times[s] = j - a[j] / (a[j + 1] - a[j])
    return times


def peaks(x, y):
    # Sign is the gauge sign, not necessarily seaward in cross-channels.
    good = np.isfinite(x + y)
    if good.sum() < 80:
        return {}
    a, b = x[good], y[good]
    cross = crossings(x)
    actual = crossings(y)
    offsets = []
    for s, tm in actual.items():
        if len(cross[s]) == 0:
            continue
        for t in tm:
            r = cross[s] - t
            delta = r[np.argmin(abs(r))] * 15
            if abs(delta) <= 180:
                offsets.append(delta)
    ac = a - a.mean()
    bc = b - b.mean()
    return dict(
        n=len(a),
        net=np.mean(a - b),
        obs_net=b.mean(),
        modeled_net=a.mean(),
        gross=np.mean(abs(a) - abs(b)),
        pos=a.max() - b.max(),
        neg=b.min() - a.min(),
        center_pos=ac.max() - bc.max(),
        center_neg=bc.min() - ac.min(),
        pos_part=np.maximum(a, 0).mean() - np.maximum(b, 0).mean(),
        neg_part=np.maximum(-a, 0).mean() - np.maximum(-b, 0).mean(),
        pos_measure=b.max(),
        neg_measure=-b.min(),
        reverse=len(offsets),
        nreverse=sum(map(len, actual.values())),
        delay=np.mean(offsets) if offsets else np.nan,
        sign=(a * b > 0).mean(),
        agree=(ac * bc > 0).mean(),
    )


def examine():
    rows = []
    path = []
    for c in CASES:
        frame = pd.read_csv(SCR / (c + "-slough-check.csv"))
        for period, d in frame.groupby("phase"):
            # Work outward from the issue cut. No window straddles launch.
            block = np.where(
                d.h > 0, np.floor((d.h - 0.25) / 25), np.floor((d.h - 0.25) / 25)
            )
            for k, f in d.groupby(block):
                if len(f) != 100:
                    continue
                for site in ["SNC", "CYG"]:
                    if f[site].count() < 80:
                        continue
                    bias = f[site].mean()
                    label = dict(
                        case=c,
                        site=site,
                        phase=period,
                        first=f.h.min() - 0.25,
                        bias=bias,
                        mean=f[site + "true"].mean(),
                    )
                    for ch in mt.CHANNEL:
                        r = peaks(
                            f["m" + str(ch)].to_numpy(), f["o" + str(ch)].to_numpy()
                        )
                        if r:
                            rows.append(dict(**label, channel=ch, **r))
                    for ch in [462, 463, 465, 470, 474, 476, 477, 522]:
                        for side in range(2):
                            q = f[f"q{ch}x{side}"]
                            good = f[site].notna()
                            if not good.any():
                                continue
                            pos = good & (q > 0)
                            neg = good & (q < 0)
                            path.append(
                                dict(
                                    **label,
                                    channel=ch,
                                    side=side,
                                    flow=q.mean(),
                                    abs_flow=q.abs().mean(),
                                    pos=q.clip(lower=0).mean(),
                                    neg=-q.clip(upper=0).mean(),
                                    onpos=f.loc[pos, site].mean(),
                                    onneg=f.loc[neg, site].mean(),
                                    npos=pos.sum(),
                                    nneg=neg.sum(),
                                    q_tide=(q - q.mean()).corr(f[site] - bias),
                                )
                            )
    pd.DataFrame(rows).to_csv(HERE / "slough-flow.csv", index=False)
    pd.DataFrame(path).to_csv(HERE / "slough-sign.csv", index=False)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        examine()
    else:
        db = data()
        for c in sys.argv[1:]:
            read(c, db)
