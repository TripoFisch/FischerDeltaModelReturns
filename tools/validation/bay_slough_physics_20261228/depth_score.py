"""Look for depth support without estimating the actual mount by fit."""

import numpy as np
from compare_west import BANDS, measure
from diagnosis import tidal
from replay_tide import CASES, EMM, PRIOR

from score_slough import PREVIOUS, get, read
from trial_water import HERE, save


def linear(top, bot, frac):
    """The limiting case reaches zero at one end of the column."""
    mean = 0.5 * (top + bot)
    raw = 2 * (bot - top)
    slope = np.clip(raw, -2 * mean, 2 * mean)
    return mean + slope * (frac - 0.5), raw != slope


def compare(t, y, control, obs, valid, flow):
    h = (t - t[0] + 900) / 3600.0
    out = {}
    full = np.where(valid, y, control)
    for band, (lo, hi) in BANDS.items():
        ok = (h > lo) & (h <= hi) & np.isfinite(obs)

        def score(mask, cand, verify):
            return measure(cand[mask] - verify[mask]) if mask.any() else None

        r = out[band] = {"n": int(ok.sum()), "paired": int((ok & valid).sum())}
        for name, mask in (
            ("all", ok),
            ("wet", ok & valid),
            ("positive", ok & valid & (flow > 0)),
            ("negative", ok & valid & (flow < 0)),
        ):
            r[name] = [score(mask, v, obs) for v in (control, full)]
        r["sensitivity"] = [
            [score(ok, v, obs * f) for v in (control, full)] for f in (0.97, 1.03)
        ]
    out["tide"] = [tidal(t, obs, v) for v in (control, full)]
    return out


def evaluate(c):
    with (
        get(c, "positions") as p,
        get(c, "memory") as m,
        get(c, "prior") as ref,
        np.load(PRIOR / (c + "-observed.npz")) as o,
    ):
        j = o["names"].tolist().index(EMM)
        t, obs = o["t"], o["actual"][:, j]
        flow = p["flow"]
        for f in (ref, m, p):
            np.testing.assert_array_equal(f["t"], t)
        y = ref["y"][:, j]
        summary = {}
        d = read(HERE / (c + "-positions.json"))["pins"]
        for h, (s, site) in enumerate(d.items()):
            k = o["names"].tolist().index(site["name"])
            g = site["agency"]
            good = (g["nearest"] == site["channel"]) & (p[s] > g["bed"])
            summary[s] = compare(
                t,
                p["raw"][:, h],
                ref["y"][:, k],
                o["actual"][:, k],
                good,
                np.zeros_like(t),
            )
        save(c + "-along.json", summary)
        stage = p["EMM"]
        ml = p["lows"].mean()
        row = {
            "low_proxy": ml,
            "lows": p["lows"].tolist(),
            "stage": [stage.min(), stage.max()],
        }
        a = m["weights"]
        for h, name in enumerate(("original", "agency")):
            loc = d["EMM"][name]
            assert loc["left"] and loc["nearest"] == 495
            depth = stage - loc["bed"]
            wet = depth > 0
            v = m["logs"][:, h, :]
            upper, lower = v[:, 2], v[:, 5]
            section = v @ a

            base = y if h == 0 else p["y"][:, j]
            if h == 0:
                with np.load(PREVIOUS / (c + "-coupledbulk.npz")) as z:
                    np.testing.assert_allclose(m["y"], z["y"], rtol=0, atol=1.0e-7)
                with np.load(PREVIOUS / (c + "-joint.npz")) as z:
                    np.testing.assert_allclose(
                        base + (0.5 * (upper + lower) - section),
                        z["y"][:, j],
                        rtol=0,
                        atol=1.0e-7,
                    )
            records = row[name] = {}

            def test(label, pred, ok, base=base, section=section, records=records):
                # Isolate the local contrast from all induced network changes.
                est = base + (pred - section)
                valid = ok & (est >= 0) & np.isfinite(est)
                records[label] = compare(t, est, y, obs, valid, flow)
                records[label]["n_supported"] = int(valid.sum())

            test("bank", 0.5 * (upper + lower), wet)
            test("upper-bank", upper, wet)
            test("upper-section", v[:, :3] @ a[:3] * 2, wet)
            layers = []
            for label, dep in (
                ("float", np.ones_like(stage)),
                ("fixed", 1 + stage - ml),
            ):
                good = (dep > 0) & (dep < depth)
                frac = np.divide(dep, depth, out=np.zeros_like(dep), where=good)
                test(label, np.where(frac <= 0.5, upper, lower), good)
                pred, clipped = linear(upper, lower, frac)
                test(label + "-linear", pred, good)
                records[label + "-linear"]["clipped"] = int((good & clipped).sum())
                layers.append(np.where(good, (frac > 0.5).astype(int), -1))
            row[name + "_different"] = int(
                ((layers[0] != layers[1]) & (np.minimum(*layers) >= 0)).sum()
            )
        return row


def summarize(rows):
    result = {}
    for site in ("original", "agency"):
        result[site] = {}
        for method in rows[CASES[0]][site]:
            values = [r[site][method] for r in rows.values()]

            def change(
                band="whole", part="all", key="rmse", scaled=None, values=values
            ):
                pairs = [
                    r[band][part] if scaled is None else r[band]["sensitivity"][scaled]
                    for r in values
                    if r[band]["n"] >= 24
                ]
                return [b[key] / a[key] - 1 for a, b in pairs if a and b]

            r = result[site][method] = {
                "changes": change(),
                "supported": sum(x["n_supported"] for x in values),
            }
            r["delay_min"], r["amplitude"] = [
                [
                    float(
                        np.median(
                            [
                                abs(x["tide"][j][k]) * factor
                                for x in values
                                if x["tide"][j]
                            ]
                        )
                    )
                    for j in range(2)
                ]
                for k, factor in (("delay", 60), ("amplitude_error", 1))
            ]
            r["mae"] = float(np.median(change(key="mae")))
            r["rmse"] = float(np.median(change()))
            r["worst"] = max(v for band in BANDS for v in change(band))
            r["scaled"] = [float(np.median(change(scaled=k))) for k in (0, 1)]

            r["numerical_pass"] = bool(
                r["supported"] > 0
                and sum(s < 0 for s in change()) > len(change()) / 2
                and max(r["mae"], r["rmse"], *r["scaled"]) < 0
                and r["worst"] <= 0.05
                and all(x[1] < x[0] for x in (r["delay_min"], r["amplitude"]))
            )
    return result


def main():
    rows = {c: evaluate(c) for c in CASES}
    save("depth-by-start.json", rows)
    result = summarize(rows)
    save("depth-summary.json", result)
    for s, v in result.items():
        print(
            s,
            [
                (
                    a,
                    r["supported"],
                    round(r["rmse"] * 100, 3),
                    round(r["worst"] * 100, 3),
                    r["numerical_pass"],
                )
                for a, r in v.items()
            ],
        )


if __name__ == "__main__":
    main()
