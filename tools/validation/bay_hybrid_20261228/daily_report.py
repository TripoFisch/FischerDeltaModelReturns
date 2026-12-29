"""Recover magnitude, sign and support, with no output-time adjustment."""

import sys
import numpy as np

from paired_review import HERE, save, qual, EMM, read, compare
from change_skill import inputs, get, CASES
from margin_tables import SHORT

SUSPECT = {"Prisoners Point", "Port Chicago"}


def periods(t, issue):
    hours = (t - issue) / 3600.0
    assert hours[0] == 0.25 and np.all(np.diff(hours) == 0.25)
    yield "whole", np.ones(len(hours), bool)
    yield "five", hours <= 120
    for day in range(1, 15):
        yield str(day), (hours > 24 * (day - 1)) & (hours <= 24 * day)


def rms(x):
    return float(np.sqrt(np.mean(x * x)))


def score(model, other, y, disputed):
    a, b = rms(model - y), rms(other - y)
    out = dict(
        model=a,
        other=b,
        n=len(y),
        bias=float((model - y).mean()),
        mae=float(abs(model - y).mean()),
    )
    if disputed:
        z = compare(model, other, y)
        out.update(stable=z["stable"], stress=z["stress"])
    return out


def assess(arm, pairs, names):
    holding = {}
    matched = {}
    missing = {}
    detail = read(HERE / "control-paired.json")["pairs"]
    for c in CASES:
        t, issue, obs, hold, sites = inputs(c)
        with get(c, arm) as trial:
            np.testing.assert_array_equal(trial["t"], t)
            y = trial["y"]
        assert len(sites) == 43 and y.shape == obs.shape and np.isfinite(y).all()
        if c in pairs:
            times, truth, dsm, _, idx = pairs[c]
            np.testing.assert_array_equal(times, t)
            pred = y[:, idx]
            matched[c] = {}
        m = missing[c] = {}
        rows = holding[c] = {}
        for key, active in periods(t, issue):
            stress = key in ("whole", "five")
            out = rows[key] = {}
            m[key] = dict(quarters=int(active.sum()), sparse=0, no_hold=0)
            for j, s in enumerate(sites):
                ok = active & np.isfinite(obs[:, j])
                if ok.sum() < 24:
                    m[key]["sparse"] += 1
                    continue
                if not np.isfinite(hold[j]):
                    m[key]["no_hold"] += 1
                    continue
                out[s] = score(y[ok, j], np.full(ok.sum(), hold[j]), obs[ok, j], False)
            if c not in pairs:
                continue
            out = matched[c][key] = {}
            for j, s in enumerate(names):
                if s == EMM:
                    continue
                ok = active & np.isfinite(truth[:, j]) & np.isfinite(dsm[:, j])
                if ok.sum() < 24:
                    continue
                record = out[s] = score(pred[ok, j], dsm[ok, j], truth[ok, j], stress)
                if stress:
                    old = detail[c][key][s]
                    assert old["n"] == record["n"]
                    assert abs(old["qual"]["rmse"] - record["other"]) < 1.0e-8
                    if arm == "prior":
                        assert abs(old["prior"]["rmse"] - record["model"]) < 1.0e-8
    return holding, matched, missing


def combine(records, period, subset=None):
    values = [
        (c, s, v)
        for c, dates in records.items()
        for s, v in dates[period].items()
        if (subset != "strict" or SHORT[s] not in SUSPECT)
        and (subset != "full" or c != "nov19")
        and (subset != "short" or c == "nov19")
    ]
    if not values:
        return None
    a, b = np.array([[v["model"], v["other"]] for _, _, v in values]).T
    gap = b - a
    record = dict(
        n=len(a),
        wins=int((gap > 0).sum()),
        ties=int((gap == 0).sum()),
        model=a.mean(),
        other=b.mean(),
        bias=np.mean([v["bias"] for _, _, v in values]),
        mae=np.mean([v["mae"] for _, _, v in values]),
    )
    for key, sign in (("win", 1), ("loss", -1)):
        ok = sign * gap > 0
        if ok.any():
            j = int((sign * gap).argmax())
            r = values[j]
            record[key] = dict(
                median=float(np.median(abs(gap[ok]))),
                percentage=float(np.median(abs(gap[ok] / b[ok])) * 100)
                if min(b[ok]) > 0
                else None,
                largest=[r[0], r[1], float(abs(gap[j]))],
                stable=sum(
                    int(v["stable"])
                    for _, _, v in values
                    if sign * (v["other"] - v["model"]) > 0
                )
                if "stable" in r[2]
                else None,
            )
    return record


def report(arm, pairs, names):
    h, q, m = assess(arm, pairs, names)
    save(arm + "-daily-hold.json", h)
    save(arm + "-daily-qual.json", q)
    result = {}
    for key in h[CASES[0]]:
        row = result[key] = dict(
            hold=combine(h, key), qual=combine(q, key), strict=combine(q, key, "strict")
        )
        if key == "14":
            row["full"] = combine(h, key, "full")
            row["short"] = combine(h, key, "short")
    assert result["whole"]["hold"]["n"] == 231
    if arm == "prior":
        assert result["whole"]["hold"]["wins"] == 96
        assert result["whole"]["qual"]["wins"] == 14
        save("day-support.json", m)
    print(
        arm,
        [
            (
                k,
                round(a["model"], 2),
                round(a["other"], 2),
                a["wins"],
                a["win"]["stable"],
            )
            for k, a in result["whole"].items()
        ],
    )
    return result


def table(title, rows):
    words = [
        "",
        "### " + title,
        "",
        "Window | Wins | Sturgeon RMSE | Other RMSE | Sturgeon MAE | Bias | Typical win | Typical loss | Stable wins",
        "---|---:|---:|---:|---:|---:|---:|---:|---:",
    ]
    for key, r in rows:

        def magnitude(side):
            if side not in r:
                return "—"
            v = r[side]
            pct = f" ({v['percentage']:.2f}%)" if v["percentage"] is not None else ""
            return f"{v['median']:,.2f}" + pct

        stable = r.get("win", {}).get("stable")
        sign = "—" if stable is None else f"{stable}/{r['wins']}"
        words.append(
            f"{key} | {r['wins']}/{r['n']} | {r['model']:,.2f} | {r['other']:,.2f} | {r['mae']:,.2f} | {r['bias']:+,.2f} | {magnitude('win')} | {magnitude('loss')} | {sign}"
        )
    return words


def main(arms):
    names, pairs, proof = qual.verify()
    assert len(proof) == 53
    summary = {arm: report(arm, pairs, names) for arm in arms}
    save("daily-results.json", summary)
    text = [
        "# Daily salt errors and margins",
        "",
        "Conductivity in µS/cm indicates the dissolved salt content. Each entry is one station on one historical start. We first compute root mean squared error (RMSE) on common readings. The column shows the average of those errors. A few large improvements can lower the average even if most comparisons are losses. MAE is mean absolute error. Positive bias means the estimate was too high.",
        "",
        "Typical margins are median gaps in µS/cm and median percentage differences relative to the other method, calculated separately for wins and losses. Stable wins against QUAL stay wins after changing all comparison readings by 3% in either direction and after independently dropping the most influential single reading. These are hypothetical checks. A dash means the measure was unavailable or was not tested.",
        "",
        "These are historical simulations using reconstructed boundaries. The two systems did not necessarily know the same inputs at issue. No claim is made about issued forecasts. Each comparison requires 24 or more paired quarter-hour readings. See the [missing counts](day-support.json), [site identities](matched.md) and [largest gaps](daily-results.json).",
        "",
        "Holding keeps the most recent reading unchanged. The station network has 43 sites and six starts. November 19 ends after 332 hours, so its last day covers just 20 hours. The row for day 14 is followed by the full and shortened portions separately. QUAL covers October 3, October 18 and November 2. The five-site subset omits Port Chicago and Prisoners Point. Emmaton remains separate. Gauge-only corrections cannot improve the eight excluded predictions.",
    ]
    for name, rows in summary.items():
        text.extend(
            [
                "",
                "## " + name,
                "",
                f"[All holding pairs]({name}-daily-hold.json) and [all matched QUAL pairs]({name}-daily-qual.json).",
            ]
        )
        for k, title in (
            ("hold", "Compared with holding"),
            ("strict", "DSM2 QUAL at five sites"),
            ("qual", "DSM2 QUAL at seven nominal sites"),
        ):
            subset = [
                (
                    {"whole": "Full replay", "five": "First five days"}.get(
                        key, "Day " + key
                    ),
                    v[k],
                )
                for key, v in rows.items()
            ]
            if k == "hold":
                subset.extend(
                    [
                        ("24 hours", rows["14"]["full"]),
                        ("20 hours", rows["14"]["short"]),
                    ]
                )
            text.extend(table(title, subset))
    (HERE / "days.md").write_text("\n".join(text) + "\n", encoding="utf8")


if __name__ == "__main__":
    main(sys.argv[1:])
