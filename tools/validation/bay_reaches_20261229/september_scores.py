"""Evaluate a different fortnight after freezing all new starts."""

from stability import (
    C,
    D,
    HERE,
    array,
    digest,
    json,
    loc,
    np,
    origin,
    readings,
    save,
    warm,
)
from compound_audit import pair
from beldon_check import shared
import pandas as pd
from region_review import assembly

keys = [
    "cloudzero",
    "inverse",
    "leastref",
    "leastup",
    "leastlow",
    "leastswap",
    "leastanti",
    "leastfast",
    "leastslow",
    "leastmap",
    "onlymud",
    "onlycyg",
    "onlysnc",
    "widecyg",
    "widesnc",
    "anchormed",
    "fluxunbound",
    "fluxshort",
    "capshort",
    "floatfast",
    "floathalf",
    "pastfast",
    "pasthalf",
]


def audit(keys, tag="september"):
    forecast = {}
    stamp = {}
    t = origin + 900 * np.arange(1, 1345)
    for k in keys:
        file = HERE / ("september-" + k + "-forecast.json")
        r = json.loads(file.read_bytes())
        assert r["name"] == k and r["clock"] == digest(t)
        assert r["minimum"] >= 0 and r["ledger"] < 1.0e-10 and r["residual"] < 1.0e-6
        with np.load(D / (k + "-prediction.npz")) as f:
            forecast[k] = f["forecast"]
        assert digest(forecast[k]) == r["digest"]
        stamp[k] = warm.sha(file)
        if k == keys[0]:
            locs, js = r["locations"], r["index"]
        assert r["locations"] == locs and js == r["index"]
    names = [p[0] for p in locs]
    assert names[:43] == assembly("sep03", [])[3] and names[43:] == [q[0] for q in loc]
    assert sorted(js) == list(range(43)) and js[2:10] == list(range(35, 43))
    rec = json.loads((HERE / "september-launch.json").read_bytes())
    assert rec["target_sha"] == warm.sha(D / "targets.npz")
    with np.load(D / "targets.npz") as f:
        clock = f["t"]
        j = np.searchsorted(clock, t)
        np.testing.assert_array_equal(clock[j], t)
        full = f["truth"][:, js]
    y = full[j]
    assert np.isfinite(full[(clock > origin) & (clock % 900 != 0)]).sum() == 0
    pre = full[(clock <= origin) & (clock >= origin - 21600)]

    def last(x):
        z = x[np.isfinite(x)]
        return z[-1] if z.size else np.nan

    held = np.array([last(x) for x in pre.T])
    h = (t - origin) / 3600
    rows = []

    def emit(scope, names, y, cols, held):
        a = {k: v[:, cols] for k, v in forecast.items()}
        a["hold"] = np.broadcast_to(held, y.shape)
        pair(C, h, y, a, keys[0], scope, names, rows)

    emit("original", names[:43], y, slice(43), held)
    extra = {}
    quality = {}
    stations = ["SNC", "CYG"]
    for site in stations:
        q = quality[site] = {}
        for d in "EH":
            raw, z, q[d] = readings("check", d, site)
            before, _, _ = readings("prior", d, site)
            x = extra[site, d] = {}
            x["clean"] = array(z, t)
            x["raw"] = array(raw, t)
            x["hold"] = next((m.value for m in raw if m.t == origin), np.nan)
            q[d].update(
                exact_hold=next((m.value for m in raw if m.t == origin), None),
                prior_hold=next((m.value for m in before if m.t == origin), None),
            )
            assert q[d]["exact_hold"] == q[d]["prior_hold"]
        q["overlap"] = shared(extra[site, "E"]["clean"], extra[site, "H"]["clean"])
    for d in "EH":
        for kind in ["clean", "raw"]:
            suffix = "" if d == "E" and kind == "clean" else "-" + d + "-" + kind
            for j, op in enumerate(["agency", "card"]):
                emit(
                    op + suffix,
                    stations,
                    np.column_stack([extra[s, d][kind] for s in stations]),
                    slice(43 + j, None, 2),
                    np.array([extra[s, d]["hold"] for s in stations]),
                )
    frame = pd.DataFrame(rows)
    frame["excluded"] = frame.site.isin(names[2:10])
    frame.to_csv(HERE / (tag + "-stress.csv"), index=False)
    save(tag + "-quality.json", dict(stations=quality, freeze=stamp))
    summary = []
    for scope, s in frame[frame.check == "original"].groupby("scope"):
        for subset, z in (("all", s), ("held", s[s.excluded])):
            if not len(z):
                continue
            for band, a in z.groupby("band"):
                for k in ["base"] + keys[1:]:
                    x = 100 * (a[k] / a.base - 1)
                    worst = a.loc[x.idxmax()]
                    summary.append(
                        dict(
                            scope=scope,
                            subset=subset,
                            band=band,
                            key=k,
                            n=len(x),
                            mean=a[k].mean(),
                            average=x.mean(),
                            median=x.median(),
                            wins=int((x < 0).sum()),
                            hold=int((a[k] < a.hold).sum()),
                            paired=a.hold.notna().sum(),
                            hold_mean=a.hold.mean(),
                            loss=int((x > 5).sum()),
                            maximum=x.max(),
                            site=worst.site,
                        )
                    )
    a = pd.DataFrame(summary)
    a.to_csv(HERE / (tag + "-summary.csv"), index=False)
    print(
        a[(a.scope == "original") & (a.band == "whole") & (a.subset == "all")]
        .round(2)
        .to_string(index=False)
    )


if __name__ == "__main__":
    audit(keys)
