"""Robustness of apparent point wins and the modeled tide at actual readings."""

from packet import (
    HERE,
    L,
    STRESS,
    basis,
    dates,
    digest,
    json,
    labels,
    np,
    out,
    pd,
)
from margin_tables import SHORT, EMM
import paired_review as pr


def compare():
    _, pairs, proof = pr.qual.verify()
    assert len(proof) == 53
    shifts = []
    entries = []
    for c in dates:
        h, y, names, base, hold = labels(c)
        lock = json.loads((HERE / "packet-ideal.json").read_bytes())[c]
        with np.load(out / f"ideal-{c}.npz") as f:
            values = {k: f[k] for k in f.files}
        for k, p in values.items():
            assert digest(p) == lock["checks"][k]
        if c in pairs:
            t, obs, dsm, hold, ix = pairs[c]
            np.testing.assert_allclose(h, (t - t[0] + 900) / 3600)
            np.testing.assert_array_equal(obs, y[:, ix])
            for stress in ["ideal", "high", "low", "daygap", "late", "spike"]:
                lock = json.loads((HERE / f"packet-{stress}.json").read_bytes())[c]
                with np.load(out / f"{stress}-{c}.npz") as f:
                    arrays = {k: f[k] for k in f.files}
                assert {k: digest(v) for k, v in arrays.items()} == lock["checks"]
                scale = STRESS.get(stress, STRESS["ideal"])[0]
                for j, q in enumerate(ix):
                    n = names[q]
                    if n == EMM:
                        continue
                    for band, (lo, hi) in pr.qual.BANDS.items():
                        ok = (h > lo) & (h <= hi) & np.isfinite(obs[:, j] + dsm[:, j])
                        assert ok.sum() >= 24
                        for k, u in dict(arrays, release=base).items():
                            v = pr.compare(u[ok, q], dsm[ok, j], obs[ok, j] * scale)
                            shifts.append(
                                dict(
                                    case=c,
                                    station=SHORT[n],
                                    band=band,
                                    stress=stress,
                                    key=k,
                                    n=ok.sum(),
                                    rmse=v["rmse"],
                                    margin=v["gain"],
                                    held=pr.metrics(
                                        hold[j] * scale, obs[ok, j] * scale
                                    )["rmse"],
                                    strict=SHORT[n]
                                    not in ("Port Chicago", "Prisoners Point"),
                                    stable=v["stable"],
                                )
                            )
        for j, n in enumerate(names):
            for a in range(0, len(h), 100):
                idx = np.arange(a, min(len(h), a + 100))
                g = idx[np.isfinite(y[idx, j])]
                if len(g) < 75 or np.ptp(h[g]) < 19:
                    continue
                A = basis(h[g], L)
                B = np.stack([y[g, j], base[g, j]] + [q[g, j] for q in values.values()])
                fit = np.linalg.lstsq(A, B.T, rcond=None)[0].T
                est = fit[:, 1:3] - fit[0, 1:3]
                sem = fit[:, 3:] - fit[0, 3:]
                for z, k in enumerate(["release"] + list(values.keys()), start=1):
                    entries.append(
                        dict(
                            case=c,
                            site=n,
                            interval=a // 100,
                            key=k,
                            n=len(g),
                            average=fit[z, 0] - fit[0, 0],
                            daily=np.linalg.norm(est[z]),
                            half=np.linalg.norm(sem[z]),
                            actual=np.linalg.norm(fit[0, 3:]),
                            amplitude=np.linalg.norm(fit[z, 3:]),
                        )
                    )
    a = pd.DataFrame(shifts)
    assert (a.groupby(["stress", "band", "key"]).size() == 21).all()
    a.to_csv(HERE / "pd-margin.csv", index=False)
    d = pd.DataFrame(entries)
    for stage, x in d.groupby("case"):
        x.to_csv(HERE / f"{stage}-pd-tide.csv", index=False, float_format="%.8g")
    d.groupby(["case", "key"], as_index=False).agg(
        stations=("site", "nunique"),
        periods=("n", "size"),
        bias=("average", "mean"),
        daily=("daily", "mean"),
        half=("half", "mean"),
    ).to_csv(HERE / "pd-harmonic.csv", index=False)


if __name__ == "__main__":
    compare()
