"""Pair the locked forecasts and network runs on the original timestamps."""

import sys
import numpy as np
import pandas as pd
from port_source import CASES, PCT, BAY, BANDS, digest, actual, qual, json
from margin_tables import SHORT
from pathlib import Path


def score(kind):
    points = kind in ("points", "levels", "bounds")
    d = Path(kind)
    manifest = {}
    if points:
        for c in CASES:
            for key, item in json.loads((d / f"{c}.json").read_text()).items():
                manifest[c + "-" + key] = item
    else:
        if kind == "throat":
            for c in CASES:
                name = c + "-control"
                original = Path("physical") / (name + ".npz")
                proof = json.loads(original.with_suffix(".json").read_text())
                assert digest(original) == proof["sha256"]
                import shutil

                for suffix in (".json", ".npz"):
                    shutil.copyfile(original.with_suffix(suffix), d / (name + suffix))
        for c in CASES:
            for arm in (
                ("control", "adjacent", "reach5", "reach10", "pre5")
                if kind == "physical"
                else ("control", "local", "confined", "passing", "localnear")
            ):
                name = f"{c}-{arm}"
                manifest[name] = json.loads((d / f"{name}.json").read_text())
    path = Path(kind + "-seal.json")
    if path.exists():
        assert json.loads(path.read_text()) == manifest
    else:
        path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    stations, pairs, proof = qual.verify()
    assert len(proof) == 53
    old = pd.read_csv(BAY / "guarded-same.csv")
    old = old[old.name == "ramp"].set_index(["date", "station", "band"])
    scores = []
    paired = []
    for c in CASES:
        t, names, y, hold, base = actual(c)
        h = (t - t[0] + 900) / 3600
        methods = {"base": base}
        cover = {}
        for k, item in manifest.items():
            if not k.startswith(c + "-"):
                continue
            arm = k.split("-", 1)[1]
            f = d / (k + ".npz")
            assert digest(f) == item["sha256"]
            with np.load(f) as z:
                np.testing.assert_array_equal(t, z["t"])
                if points:
                    assert item["cutoff"] < t.min()
                    for label in sorted(set(z.files) - {"t"}):
                        key = arm + "_" + label
                        methods[key] = z[label]
                        cover[key] = [
                            i
                            for i in item["adjusted"]
                            if not label.endswith("blind") or not 2 <= i < 10
                        ]
                else:
                    methods[arm] = z["y"]
        if not points:
            np.testing.assert_array_equal(methods["control"][:, :43], base)
            methods["base"] = methods.pop("control")
        if c in pairs:
            tc, qobs, qd, _, ix = pairs[c]
            np.testing.assert_array_equal(tc, t)
        for band, (lo, hi) in BANDS.items():
            time = (h > lo) & (h <= hi)
            for j, station in enumerate(names):
                valid = time & np.isfinite(y[:, j])
                n = valid.sum()
                if n < 24:
                    continue
                obs = y[valid, j]

                def error(x):
                    return np.sqrt(np.mean((x - obs) ** 2))

                held = error(hold[j])
                raw = error(base[valid, j])
                if band != "week1":
                    row = old.loc[c, station, band]
                    assert row.n == n
                    np.testing.assert_allclose(row.release, raw, rtol=1e-6, atol=1e-6)
                    np.testing.assert_allclose(row.held, held, rtol=1e-6, atol=1e-6)
                    ramp = row.rmse
                else:
                    ramp = np.nan
                for key, x in methods.items():
                    if (
                        points
                        and not key.startswith("usual_")
                        and key != "base"
                        and band not in ("d14", "whole", "week2")
                    ):
                        continue
                    ec = x[valid, j]
                    scores.append(
                        dict(
                            case=c,
                            station=station,
                            excluded=2 <= j < 10,
                            band=band,
                            method=key,
                            n=n,
                            error=error(ec),
                            bias=(ec - obs).mean(),
                            raw=raw,
                            held=held,
                            ramp=ramp,
                            adjusted=j in cover.get(key, []),
                            at66=error(x[valid, 43])
                            if not points and j == 5
                            else np.nan,
                        )
                    )
            if c not in pairs or band not in ("whole", "five", "week2"):
                continue
            for pos, name in enumerate(stations):
                if SHORT[name] == "Emmaton":
                    continue
                j = ix[pos]
                assert names[j] == name
                m = time & np.isfinite(qobs[:, pos] + qd[:, pos])
                assert m.sum() >= 24
                o = qobs[m, pos]
                q = qd[m, pos]

                def metric(a, f=1):
                    return np.sqrt(np.mean((a - o * f) ** 2))

                for k, x in methods.items():
                    v = x[m, j]
                    paired.append(
                        dict(
                            case=c,
                            station=SHORT[name],
                            band=band,
                            method=k,
                            strict=SHORT[name]
                            not in ("Port Chicago", "Prisoners Point"),
                            n=m.sum(),
                            error=metric(v),
                            qual=metric(q),
                            before=metric(base[m, j]),
                            margin=metric(q) - metric(v),
                            low=metric(q, 0.97) - metric(v, 0.97),
                            high=metric(q, 1.03) - metric(v, 1.03),
                        )
                    )
    a = pd.DataFrame(scores)
    b = pd.DataFrame(paired)
    a.to_csv(kind + "-stations.csv", index=False, float_format="%.10g")
    b.to_csv(kind + "-matched.csv", index=False, float_format="%.10g")
    result = []
    for (method, band), s in a.groupby(["method", "band"]):
        q = b[(b.method == method) & (b.band == band)]
        strict = q[q.strict]
        pct = s[s.station == PCT]
        assert len(pct) == 6 or band != "whole"
        r = s.error / s.raw - 1
        assert (s.raw > 0).all()
        result.append(
            dict(
                method=method,
                band=band,
                n=len(s),
                error=s.error.mean(),
                versus_raw=(r < -1e-8).sum(),
                median_pct=100 * r.median(),
                worse5=(r > 0.05).sum(),
                worst=100 * r.max(),
                hold=(s.error < s.held).sum(),
                eligible=s.held.count(),
                ramp=(s.error < s.ramp).sum(),
                PCT=pct.error.mean(),
                mapped=pct.at66.mean(),
                pct_wins=(pct.error < pct.raw - 1e-7).sum(),
                withheld=s.loc[s.excluded, "error"].mean(),
                adjusted=s.adjusted.sum(),
                qual=q.qual.mean(),
                model_pair=q.error.mean(),
                nqual=len(q),
                wins=(q.margin > 0).sum(),
                firm=((q.low > 0) & (q.high > 0) & (q.margin > 0)).sum(),
                strict=len(strict),
                wins_strict=(strict.margin > 0).sum(),
                strict_model=strict.error.mean(),
                strict_qual=strict.qual.mean(),
            )
        )
    r = pd.DataFrame(result)
    r.to_csv(kind + "-summary.csv", index=False, float_format="%.10g")
    print(
        r[
            (r.band == "whole")
            & (
                (r.method.str.startswith("usual_") | (r.method == "base"))
                if points
                else True
            )
        ][
            [
                "method",
                "n",
                "error",
                "versus_raw",
                "worse5",
                "hold",
                "PCT",
                "mapped",
                "pct_wins",
                "qual",
                "model_pair",
                "wins",
                "wins_strict",
            ]
        ]
        .round(2)
        .to_string(index=False)
    )


if __name__ == "__main__":
    score(sys.argv[1])
