"""Direct Sturgeon native parcel routines, with censoring made explicit."""

import fdmr_py as f
import numpy as np

from fc_data import catalog
from fc_fetch import save
from fc_groups import DATA, groups
from fc_model import native
from fc_repeat import moment


def events(q, distance, kind="parabola", n=16384, steps=128, seed=1966, cut=8.0):
    base, eps = native(q.u, q.w, q.d, q.star)
    if kind == "river":
        eps = 0.23 * q.d * q.star
    transit = distance / q.u
    dt = transit / steps
    end = transit * cut
    args = ([0.0] * n, distance, q.u, q.w, eps)
    if kind == "storage":
        # Explicit sensitivity. The flumes do not carry an independently
        # measured dead-zone ratio or exchange rate. Use a pocket area
        # of one tenth of the mobile area on the outer fifth.
        arrivals = f.reach_arrivals_bank_storage(
            *args, 0.1, eps / q.w**2, 0.2, False, dt, end, seed
        )
    else:
        assert kind in ("parabola", "river")
        arrivals = f.reach_arrivals(*args, 0.0, dt, end, seed)
    all_times = np.array(arrivals)
    missing = int(np.isnan(all_times).sum())
    late = int((all_times > end).sum())
    ok = all_times[np.isfinite(all_times) & (all_times <= end)]
    assert len(ok) + missing + late == n and np.all(ok >= 0)
    if cut >= 4 and kind != "storage":
        assert len(ok) == n
    return ok, {
        "dt": dt,
        "end": end,
        "n": n,
        "seed": seed,
        "missing": missing,
        "late": late,
        "asymptotic": base.get(kind),
        "mean": ok.mean() if len(ok) else None,
        "variance": ok.var() if len(ok) else None,
    }


def launch():
    rows = {}
    for k in DATA:
        q = catalog()[k]
        obs = groups(k)
        choices = {}
        for kind in ("parabola", "river", "storage"):
            records = []
            for i, (L, samples) in enumerate(obs):
                _, v = events(q, L, kind, seed=1966 + k + i)
                t, var = samples.mean(0)
                records.append(
                    {"L": L, "t": t, "var": var, "late_6T": bool(t / q.tau() > 6), **v}
                )
            ends = np.array([(r["mean"], r["variance"]) for r in records])
            K = moment(q, ends[0], ends[-1])
            choices[kind] = {
                "groups": records,
                "K": K,
                "vs_primary": K / q.observed,
                "vs_moment": K / q.moment,
            }
        rows[k] = choices
    save("arrivals", rows)


def refinement():
    out = {}
    for k in (2300, 2600, 3000, 3300, 3400):
        q = catalog()[k]
        runs = []
        plans = [(n, 128, 8.0, 8 if n < 8192 else 4) for n in (64, 512, 4096, 16384)]
        plans += [(16384, t, 8.0, 4) for t in (32, 64, 256, 512)]
        plans += [(8192, 128, cut, 2) for cut in (1.1, 1.5, 2, 3, 4)]
        for n, steps, cut, repeats in plans:
            trials = []
            for i in range(repeats):
                pair = []
                for j, (L, _) in enumerate((groups(k)[0], groups(k)[-1])):
                    _, state = events(
                        q, L, "parabola", n, steps, 664_000 + k + 100 * i + j, cut
                    )
                    pair.append(state)
                est = np.array([(v["mean"], v["variance"]) for v in pair])
                trials.append(
                    {
                        "K": moment(q, *est),
                        "missing": sum(r["missing"] for r in pair),
                        "late": sum(r["late"] for r in pair),
                        "last_sd": np.sqrt(est[-1, 1]),
                        "last_mean": est[-1, 0],
                    }
                )
            ks = np.array([t["K"] for t in trials])
            runs.append(
                {
                    "n": n,
                    "steps": steps,
                    "cut": cut,
                    "trials": trials,
                    "mean": ks.mean(),
                    "min": min(ks),
                    "max": max(ks),
                    "SD": ks.std(),
                    "nonpositive": int((ks <= 0).sum()),
                }
            )
        out[k] = runs
    save("refinement", out)


if __name__ == "__main__":
    from fc_lock import selected

    selected()
    launch()
    refinement()
