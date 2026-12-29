"""Evaluate predictions after hashes have been frozen."""

from clock_inputs import (
    HERE,
    PERIODS,
    digest,
    folder,
    json,
    np,
    pd,
    read,
    sys,
)


def assess(y):
    meta = json.loads((HERE / f"flow-starts-{y}.json").read_text())
    ledger = json.loads((HERE / f"flow-earlier-{y}.json").read_text())
    rows = []
    bands = []
    for tag, row in meta.items():
        if "skip" in row:
            continue
        m, site, delay = tag.split("-")
        d = ledger[m + "-" + site]
        values, _ = read([d])
        h = np.arange(1, 1345) / 4
        t = h * 3600 + row["issue"]
        with np.load(folder / f"{y}-{tag}.npz") as f:
            p = {k: f[k] for k in row["checks"]}
        assert {k: digest(a) for k, a in p.items()} == row["checks"]
        for mode, scale, dt in [
            ("nominal", 1, 0),
            ("high", 1.03, 0),
            ("low", 0.97, 0),
            ("clean", 1, 0),
            ("early", 1, -900),
            ("late", 1, 900),
        ]:
            obs, ok = map(
                np.array, zip(*[values.get(int(k + dt), [np.nan, False]) for k in t])
            )
            if mode == "clean":
                obs[~ok] = np.nan
            obs *= scale
            if np.isfinite(obs).sum() < 0.8 * len(t):
                continue

            def record(j):
                return dict(site=site, start=m, delay=delay, n=j.sum())

            for key, (lo, hi) in PERIODS.items():
                j = np.isfinite(obs) & (h > lo) & (h <= hi)
                if j.sum() < 0.8 * (hi - lo) * 4:
                    continue
                rms = lambda b: np.sqrt(np.mean((p[b][j] - obs[j]) ** 2))
                for k, a in p.items():
                    rows.append(
                        dict(
                            **record(j),
                            mode=mode,
                            band=key,
                            method=k,
                            base=rms("clock"),
                            hold=rms("steady"),
                            mean=rms("mean"),
                            primary=rms("quarter"),
                            value=rms(k),
                            bias=(a[j] - obs[j]).mean(),
                            direction=(np.sign(a[j]) == np.sign(obs[j])).mean(),
                        )
                    )
            if mode != "nominal" or not row["interval"]:
                continue
            for day in range(14):
                j = np.isfinite(obs) & (h > day * 24) & (h <= (day + 1) * 24)
                if j.sum() < 72:
                    continue
                for method in ["full", "quarter"]:
                    e = obs[j] - p[method][j]
                    for key, (l, r) in row["interval"].items():
                        bands.append(
                            dict(
                                **record(j),
                                method=method,
                                day=day + 1,
                                kind=key,
                                width=r - l,
                                cover=((e >= l) & (e <= r)).mean(),
                                score=(r - l)
                                + 10
                                * (np.maximum(0, l - e) + np.maximum(0, e - r)).mean(),
                                phase="fast" if row.get("risk", 0.0) > 0.5 else "other",
                            )
                        )
    pd.DataFrame(rows).to_csv(HERE / f"flow-score-{y}.csv", index=False)
    pd.DataFrame(bands).to_csv(HERE / f"flow-range-{y}.csv", index=False)


if __name__ == "__main__":
    assess(int(sys.argv[1]))
