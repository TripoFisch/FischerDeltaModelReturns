"""Extra launch for sensor products, separate from the six development dates."""

from guardpoint import forecast, BANDS
from september import (
    D,
    HERE,
    digest,
    json,
    np,
    origin,
    save,
    sys,
    warm,
)
import pandas as pd


def state():
    meta = json.loads((HERE / "september-cloudzero-forecast.json").read_bytes())
    rec = json.loads((HERE / "september-launch.json").read_bytes())
    assert rec["target_sha"] == warm.sha(D / "targets.npz")
    js = meta["index"]
    assert sorted(js) == list(range(43))
    with np.load(D / "targets.npz") as f:
        t = f["t"]
        s = np.searchsorted(t, origin)
        assert t[s] == origin
        z = f["truth"][: s + 1, js]
    with np.load(D / "cloudzero-prediction.npz") as f:
        p = f["forecast"]
    assert digest(p) == meta["digest"]
    timetable = origin + 900 * np.arange(1, 1345)
    return t[: s + 1], z, [k[0] for k in meta["locations"]][:43], timetable, p[:, :43]


def lock():
    t, z, names, clock, p = state()
    tags = {"reference": p}
    coverage = {}
    for j, n in enumerate(names):
        b = forecast(t, z[:, j], clock, p[:, j], None, "ideal")
        for k, v in b.items():
            tags.setdefault(k, p.copy())[:, j] = v
            coverage.setdefault(k, []).append(n)
    np.savez(D / "guardpoint.npz", **tags)
    save(
        "september-guard-freeze.json",
        dict(
            coverage=coverage,
            names=names,
            checks={k: digest(v) for k, v in tags.items()},
            source=warm.sha(HERE / "september-cloudzero-forecast.json"),
            span_h=int(t[-1] - t[0]) / 3600,
        ),
    )


def assess():
    t, z, names, clock, p = state()
    rec = json.loads((HERE / "september-guard-freeze.json").read_bytes())
    meta = json.loads((HERE / "september-cloudzero-forecast.json").read_bytes())
    with np.load(D / "targets.npz") as f:
        tar = np.searchsorted(f["t"], clock)
        np.testing.assert_array_equal(f["t"][tar], clock)
        y = f["truth"][tar][:, meta["index"]]
    h = (clock - origin) / 3600.0

    def last(a):
        ok = a[np.isfinite(a)]
        return ok[-1] if len(ok) else np.nan

    hold = np.array([last(a) for a in z[t >= origin - 21600].T])
    rows = []
    with np.load(D / "guardpoint.npz") as f:
        for k, a in f.items():
            assert digest(a) == rec["checks"][k]
            for band, (l, r) in {
                **BANDS,
                **{"day" + str(i + 1): (24 * i, 24 * i + 24) for i in range(14)},
            }.items():
                for j, n in enumerate(names):
                    m = np.isfinite(y[:, j]) & (h > l) & (h <= r)
                    if m.sum() < 24:
                        continue

                    def rms(v):
                        return np.sqrt(np.mean((v - y[m, j]) ** 2))

                    rows.append(
                        dict(
                            site=n,
                            band=band,
                            arm=k,
                            n=m.sum(),
                            used=n in rec["coverage"].get(k, []),
                            prior=rms(p[m, j]),
                            estimate=rms(a[m, j]),
                            hold=rms(hold[j]),
                        )
                    )
    pd.DataFrame(rows).to_csv(HERE / "september-guard.csv", index=False)


if __name__ == "__main__":
    if sys.argv[1] == "lock":
        lock()
    else:
        assess()
