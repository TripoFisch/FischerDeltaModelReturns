"""Rebuild the earlier spring summaries from per-forecast residuals."""

import numpy as np
from may_trial import METHODS, read, YEARS, starts, HERE, indicators, inputs
from thermal_memory import inputs as stations


def audit():
    rows = read("may-results.json")
    labels, _ = stations()
    assert set(inputs()) == set().union(*labels.values())
    cases = []
    for y in YEARS:
        year = rows[str(y)]
        with np.load(HERE / f"may-predictions-{y}.npz") as f:
            assert f["starts"].tolist() == starts(y)
            assert f["methods"].tolist() == list(METHODS)
            names = f["names"].tolist()
            for k, sites in labels.items():
                g = year["groups"][k]
                ix = [names.index(s) for s in sites]
                z = f["residual"][:, ix]
                daily = f["daily"][:, ix]
                assert np.isfinite(z).all(-1).sum() == g["n"]
                assert year["maximum"] < 1e-9
                assert indicators(daily) == g["indicators"]
                result = {}
                for j, method in enumerate(METHODS):
                    a = g["variants"][method if j > 2 else "smooth"]["scores"]
                    result[method] = {}
                    for label, i in (("whole", 0), ("week2", 7), ("day14", 13)):
                        uv = z[:, :, i:, j]
                        x = uv[np.isfinite(uv)]
                        b = a[label][method]
                        assert b["n"] == len(x)
                        rms = np.linalg.norm(x) / len(x) ** 0.5
                        np.testing.assert_allclose(
                            [rms, abs(x).mean(), np.quantile(abs(x), 0.90), x.mean()],
                            [b[m] for m in ("rmse", "mae", "p90", "bias")],
                            atol=1e-11,
                            rtol=0,
                        )
                        result[method][label] = b
                cases.append((y, k, g, result))
    return cases


def summary():
    cases = audit()
    out = [
        "# Do the temperature gains repeat in earlier springs?",
        "",
        "All forecasts start at 08 UTC on May 26 through June 16. The 22 starts in each year overlap. Their targets precede July. These dates have served as history for later forecasts. We selected the methods before comparing spring forecast errors for these two years.",
        "",
        "The reference stops adding weather after five days. **Smooth** uses the last three days of air departures from normal. **Discount** reduces the weight by about 23% each additional day. **Coherence** reduces it whenever the last three days disagree in sign. **Memory** first filters future air departures using each station's heat retention. Every version retains the original water response. No new station coefficient was fitted.",
        "",
        "## Paired errors in °C",
        "",
        "A station-day needs at least 18 hourly pairs. RMSE is root mean square error. MAE is mean absolute error. P90 is the 90th percentile absolute daily miss. The last two columns test the complete result against each reference, including the worst station and the second week. A pass requires all checks in that group.",
        "",
        "Year | Area | Method | Days | RMSE | MAE | P90 | Week 2 RMSE | Day 14 RMSE | vs short | vs seasonal",
        "---|---|---|---:|---:|---:|---:|---:|---:|---|---",
    ]
    for y, k, g, data in cases:
        for j, m in enumerate(METHODS):
            b = data[m]
            a = b["whole"]
            passed = (
                [
                    "pass" if v["safe"] else "miss"
                    for v in g["variants"][m]["checks"].values()
                ]
                if j > 2 and g["eligible"]
                else ["-", "-"]
            )
            out.append(
                f"{y} | {k} | {m} | {a['n']} | {a['rmse']:.4f} | {a['mae']:.4f} | {a['p90']:.4f} | {b['week2']['rmse']:.4f} | {b['day14']['rmse']:.4f} | "
                + " | ".join(passed)
            )
    out.extend(
        [
            "",
            "## Temperature excursions",
            "",
            "Each pair counts missed and false out-of-range days. The first number is a measured excursion we missed. The second is a forecast excursion that did not appear in the observations. Events include cold and warm days. The same target day can enter more than once at different forecast leads. Both ranges refer only to water temperature. They cannot establish that a fish was present or absent.",
            "",
            "Year | Area | Range °C | Observed events / days | "
            + " | ".join(METHODS[1:]),
            "---|---|---|---:|" + "|".join(["---:"] * 6),
        ]
    )
    for y, k, g, _ in cases:
        print(y, k, g["n"], g["possible"], g["eligible"])
        for label, v in g["indicators"].items():
            if label.endswith("-0"):
                out.append(
                    f"{y} | {k} | {label[:-2]} | {v['events']} / {v['days']} | "
                    + " | ".join(
                        f"{v[m]['miss']} / {v[m]['false']}" for m in METHODS[1:]
                    )
                )

    def protected(pair, m):
        return all(
            pair[m][i] <= pair[r][i]
            for r in ("short", "seasonal")
            for i in ("miss", "false")
        )

    for m in METHODS[3:]:
        print(
            m,
            "panels",
            sum(
                g["eligible"]
                and all(q["safe"] for q in g["variants"][m]["checks"].values())
                for _, _, g, _ in cases
            ),
        )
        for suffix in ("-0", "-0.5"):
            pairs = [
                v
                for y, k, g, _ in cases
                for a, v in g["indicators"].items()
                if a.endswith(suffix)
            ]
            print(
                suffix,
                len(pairs),
                sum(p["events"] > 0 for p in pairs),
                sum(protected(p, m) for p in pairs),
                sum(protected(p, m) and p["events"] > 0 for p in pairs),
            )
    out += [
        "",
        "[Comparison details](may-results.json) include the same counts after setting aside observed days within 0.5°C of a boundary. All primary counts above retain those days. [Locked inputs and methods](may-choice.json), [spring 2026](long-weather.md) and [reproduction instructions](reproduce.md) document the design. Water delivery clocks are unknown. There is no synchronized competitor series for these temperatures.",
    ]
    (HERE / "may.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    summary()
