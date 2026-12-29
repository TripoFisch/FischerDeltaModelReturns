"""Evaluate predictions after hashes have been frozen."""

from river_mode import (
    HERE,
    PERIODS,
    digest,
    folder,
    json,
    np,
    pd,
    read,
    reserve,
    sys,
)


def assess(y):
    meta = json.loads((HERE / f"flow-starts-{y}.json").read_text())
    lock = json.loads((HERE / f"river-mode-{y}.json").read_text())
    ledger = json.loads((HERE / f"flow-earlier-{y}.json").read_text())
    rows = []
    _bands = []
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
        with np.load(reserve / f"{y}-{tag}.npz") as z:
            assert {k: digest(a) for k, a in z.items()} == lock[tag]["checks"]
            np.testing.assert_array_equal(p["quarter"], z["reference"])
            p.update(dict(z.items()))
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
                for k in lock[tag]["checks"]:
                    a = p[k]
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
    pd.DataFrame(rows).to_csv(HERE / f"river-mode-skill-{y}.csv", index=False)


if __name__ == "__main__":
    assess(int(sys.argv[1]))
