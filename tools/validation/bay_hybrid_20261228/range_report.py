"""Summarize actual frequency and interval width, with all exclusions visible."""

import json
from pathlib import Path

base = Path(__file__).resolve().parent
names = (
    "site",
    "group",
    "mixture",
    "reflected_local",
    "reflected_group",
    "reflected_mix",
    "nearby",
    "calendar",
)
scores = {k: [] for k in names}
prob = {k: [] for k in names}
for f in ("bands-summary.json", "alternatives-summary.json"):
    z = json.loads((base / f).read_text())
    for year, groups in z["years"].items():
        for label, x in groups.items():
            for name in x["bands"]["all"]:
                for period, row in x["bands"].items():
                    r = row[name]
                    b = r["solar"]
                    t = r["seasonal"]
                    scores[name].append(
                        (
                            year,
                            label,
                            period,
                            t["n"],
                            b["coverage"],
                            t["coverage"],
                            b["width"],
                            t["width"],
                            b["score"],
                            t["score"],
                        )
                    )
                for kind, cases in x["windows"].items():
                    for excluded, r in cases.items():
                        b = r["solar"]
                        t = r["seasonal"]
                        prob[name].append(
                            (
                                year,
                                label,
                                kind,
                                excluded,
                                r["n"],
                                b["hard"],
                                t["hard"],
                                b[name]["score"],
                                t[name]["score"],
                            )
                        )

lines = [
    "# How wide should a temperature forecast be?",
    "",
    "These are historical estimates of the next day through day 14. A useful 80% interval should contain about eight of ten measured daily means. The score in °C rewards narrow ranges and adds ten times the miss beyond an edge. Smaller scores are better. Group and site histories end strictly before issue. See [how days were selected](temperature_ranges.py), [alternatives](range_context.py), [frequency tables](bands-summary.json) and [additional tables](alternatives-summary.json).",
    "",
    "The comparison uses 24-hour predicted means, evaluated on days with at least 18 measured hours. An interval needs 20 previous site and 60 previous group examples at its lead. Overlapping forecasts share target days. The July to November windows have all been examined before. Only the seasonal estimator itself had been frozen for the earlier 2023 test.",
    "",
    "The temperature ranges refer to "
    + ", ".join(f"{k} sturgeon ({a} to {b}°C)" for k, (a, b) in z["ranges"].items())
    + ". A probability is the share of possible temperatures within a range. Squared error compares it with whether the reading actually fell inside. It says nothing about whether fish were present or caught. We repeat the test excluding observations within 0.3°C of an edge.",
    "",
    "The solar comparison includes the same safeguard against a sudden repeated reading. **Calendar** uses 2023 only as history, first scoring in 2024. The other methods include 2023, 2024 and 2026. The recommendations require the score to improve in every paired group and year overall and in week two, and overall coverage between 75% and 85%. The separate probability test requires improvement in every supported range comparison.",
    "",
    "Method | Lowest coverage | Highest | Better interval scores | Better probability scores",
    "---|---:|---:|---:|---:",
]
for k in names:
    a = [v for v in scores[k] if v[2] in ("all", "week2")]
    b = prob[k]
    coverage = [v[5] for v in a if v[2] == "all"]
    w = sum(v[-1] < v[-2] for v in a)
    u = sum(v[-1] < min(v[-4:-1]) for v in b)
    label = (
        f"{k} | {min(coverage):.3%} | {max(coverage):.3%} | {w}/{len(a)} | {u}/{len(b)}"
    )
    print(label)
    lines.append(label)

for k in names:
    lines.extend(
        [
            "",
            "## " + k.replace("_", " ").capitalize(),
            "",
            "Year | Group | Leads | Days | Solar coverage | Seasonal coverage | Solar width | Seasonal width | Solar score | Seasonal score",
            "---|---|---|---:|---:|---:|---:|---:|---:|---:",
        ]
    )
    for y, g, d, n, b, t, x, m, i, j in scores[k]:
        lines.append(
            f"{y} | {g} | {d} | {n:,} | {b:.2%} | {t:.2%} | {x:.3f} | {m:.3f} | {i:.3f} | {j:.3f}"
        )
    lines.extend(
        [
            "",
            "Year | Group | Range | Exclusion °C | Days | Solar cutoff | Seasonal cutoff | Solar probability | Seasonal probability",
            "---|---|---|---:|---:|---:|---:|---:|---:",
        ]
    )
    for y, g, h, m, n, a, b, e, r in prob[k]:
        lines.append(
            f"{y} | {g} | {h} | {m} | {n:,} | {a:.5f} | {b:.5f} | {e:.5f} | {r:.5f}"
        )
(base / "ranges.md").write_text("\n".join(lines) + "\n", encoding="utf8")
