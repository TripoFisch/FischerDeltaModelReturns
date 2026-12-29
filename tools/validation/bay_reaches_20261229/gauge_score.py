"""Score only the locked EC traces. Denominators follow measured availability."""

from gauge_predict import (
    H,
    HERE,
    N,
    digest,
    folder,
    json,
    np,
    pd,
    records,
    save,
    sites,
    starts,
    tags,
)


def verify():
    meta = json.loads((HERE / "gauge-frozen.json").read_bytes())
    columns = []
    hours = []
    counts = {}
    for d in starts:
        y, g, flags = records(d)
        counts[d] = flags
        for j, n in enumerate(sites):
            for k in tags:
                name = d + "-" + n + "-" + k
                lock = meta[name]
                if "hash" not in lock:
                    continue
                with np.load(folder / (name + ".npz")) as f:
                    p = dict(f.items())
                assert {t: digest(z) for t, z in p.items()} == lock["hash"]
                assert list(p)[:2] == ["hold", "mean"]
                base = y[j, N - 1]
                if not np.isfinite(base):
                    earlier = y[j, :N]
                    base = earlier[np.isfinite(earlier)][-1]
                a = np.stack(list(p.values()))
                scale = {"gain": 1.03, "loss": 0.97}.get(k, 1.0)
                for variant in (
                    ["current", "strict", "early", "late"] if k == "current" else [k]
                ):
                    obs = y[j, N:].copy()
                    if variant == "strict":
                        obs[~g[j, N:]] = np.nan
                    if variant == "early":
                        obs = np.r_[np.nan, obs[:-1]]
                    if variant == "late":
                        obs = np.r_[obs[1:], np.nan]
                    obs *= scale
                    common = dict(date=d, site=n, test=variant)
                    for s, l, u in (
                        ("whole", 0, 14),
                        ("first", 0, 5),
                        ("week1", 0, 7),
                        ("week2", 7, 14),
                        ("d14", 13, 14),
                    ):
                        ok = (
                            np.isfinite(obs)
                            & (np.arange(H) >= 96 * l)
                            & (np.arange(H) < 96 * u)
                        )
                        if ok.sum() < 0.8 * 96 * (u - l):
                            continue
                        err = a[:, ok] - obs[ok]
                        mse = np.mean(err**2, axis=1) ** 0.5
                        typical = np.mean(abs(err), axis=1)
                        signed = err.mean(1)
                        original = np.mean((base - obs[ok]) ** 2) ** 0.5
                        for i, t in enumerate(p.keys()):
                            columns.append(
                                dict(
                                    **common,
                                    band=s,
                                    count=int(ok.sum()),
                                    method=t,
                                    value=mse[i],
                                    bias=signed[i],
                                    mae=typical[i],
                                    hold=mse[0],
                                    last=original,
                                    day=mse[1],
                                )
                            )
                        if s != "whole" or k != "current" or variant != "current":
                            continue
                        for kind, u0 in [
                            ("q75", lock["threshold"]),
                            ("1k", 1000.0),
                            ("5k", 5000.0),
                        ]:
                            high = (obs > u0) & ok
                            above = (a > u0) & ok
                            daily = (above.astype(int) - high.astype(int)).reshape(
                                (len(a), 14, 96)
                            ).sum(-1) / 4.0
                            for i, t in enumerate(p.keys()):
                                hours.append(
                                    dict(
                                        date=d,
                                        site=n,
                                        method=t,
                                        kind=kind,
                                        n=ok.sum(),
                                        total=high.sum() / 4,
                                        miss=(~above[i] & high).sum() / 4,
                                        false=(above[i] & ~high).sum() / 4,
                                        error=abs(daily[i].sum()),
                                        largest=max(abs(daily[i])),
                                    )
                                )
    save("gauge-screen.json", counts)
    q = pd.DataFrame(columns)
    r = pd.DataFrame(hours)
    r.to_csv(HERE / "gauge-exposure.csv", index=False, float_format="%.8g")
    for variant, part in q.groupby("test"):
        part.to_csv(
            HERE / ("gauge-error-" + variant + ".csv"), index=False, float_format="%.9g"
        )
    scores = []
    for (test, band, method), s in q.groupby(["test", "band", "method"]):

        def remove(col):
            ds = s.value - s.hold
            gr = ds.groupby(s[col]).agg(["sum", "size"])
            if len(gr) > 1:
                return ((ds.sum() - gr["sum"]) / (len(ds) - gr["size"])).max()

        scores.append(
            dict(
                test=test,
                band=band,
                method=method,
                n=len(s),
                avg=s.value.mean(),
                mae=s.mae.mean(),
                bias=s.bias.mean(),
                hold=s.hold.mean(),
                old=s["last"].mean(),
                wins=(s.value < s.hold).sum(),
                day=s.day.mean(),
                better=(s.value < s.day).sum(),
                veto=(s.value > s.hold * 1.05 + 1.0e-8).sum(),
                vsday=(s.value > s.day * 1.05 + 1.0e-8).sum(),
                typical=(s.value - s.hold).median(),
                omitdate=remove("date"),
                omitstation=remove("site"),
            )
        )
    pd.DataFrame(scores).to_csv(
        HERE / "gauge-scores.csv", index=False, float_format="%.10g"
    )
    print(len(q), len(r))


if __name__ == "__main__":
    verify()
