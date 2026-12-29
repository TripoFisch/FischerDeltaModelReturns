"""Summarize all the evidence. Each cell is one site from one start."""

import io
import sys

from PIL import Image, ImageDraw, ImageFont

from assessment import metric
from common_west import CASES, HERE
from compare_west import median, relative
from joint_scores import GROUPS

DATES = ["Aug 19", "Sep 03", "Oct 03", "Oct 18", "Nov 02", "Nov 19"]
BANDS = {
    "whole": "Full run",
    "d1-2": "Days 1-2",
    "d3-5": "Days 3-5",
    "d6-10": "Days 6-10",
    "d11-14": "Days 11-14",
    "week2": "Week two",
    "d14": "Day 14",
}


def store(name, content, check):
    dest = HERE / name
    if check:
        assert dest.read_bytes() == content, name
    else:
        dest.write_bytes(content)


def rollup(rows):
    v = [r for r in rows if r["eligible"]]
    if not v:
        return None
    hold = [r for r in v if r["hold"]]
    vals = [median(r[a]["rmse"] for r in v) for a in ("prior", "bounded")]
    change = median(relative(r, "bounded") for r in v) * 100
    wins = sum(r["bounded"]["rmse"] < r["hold"]["rmse"] for r in hold)
    return [len(v), *vals, change, f"{wins}/{len(hold)}" if hold else "N/A"]


def display(report, check):
    names = list(report[CASES[0]]["whole"])
    im = Image.new("RGB", (1320, 1860), "#f6f8f8")
    draw = ImageDraw.Draw(im)

    def label(x, y, t, n=19, col="#143646", anchor="lm"):
        draw.text((x, y), t, font=ImageFont.load_default(n), fill=col, anchor=anchor)

    label(26, 37, "Delta conductivity  /  Change in error across 43 gauges", 34)
    label(
        26,
        83,
        "Each cell shows the change in full-run error against the previous research model. Values are percentages.",
        21,
    )
    label(
        26,
        115,
        "Blue improves. Rust worsens. Grey means less than 1% either way. A dash marks missing support. * Outside the starting corrections.",
        17,
    )
    label(
        26,
        146,
        "The last column counts wins against holding the last reading. A smaller error can still lose that comparison.",
        18,
    )
    draw.rectangle((20, 175, 1300, 215), fill="#143646")
    label(36, 195, "Gauge", 21, "white")
    x0 = 530
    for i, t in enumerate([*DATES, "Wins"]):
        label(x0 + 114 * i, 195, t, 20, "white", "mm")
    y = 225
    for group, ids in GROUPS.items():
        label(30, y + 16, group.upper(), 17, "#335460")
        y += 33
        for j in ids:
            s = names[j]
            label(36, y + 15, ("* " if 2 <= j < 10 else "") + s, 18)
            rows = [report[c]["whole"][s] for c in CASES]
            for i, r in enumerate(rows):
                x = x0 + 114 * i
                v = 100 * relative(r, "bounded") if r["eligible"] else None
                color = "#edf0f1"
                text = "-"
                if v is not None:
                    color = (
                        "#106888"
                        if v <= -5
                        else "#b3e4eb"
                        if v <= -1
                        else "#e9b49c"
                        if v >= 1
                        else "#e5ebed"
                    )
                    text = f"{v:+.1f}" if abs(v) >= 0.05 else "0.0"
                draw.rounded_rectangle(
                    (x - 54, y, x + 54, y + 29), radius=4, fill=color
                )
                label(
                    x,
                    y + 15,
                    text,
                    17,
                    "white" if color == "#106888" else "#183643",
                    "mm",
                )
            a = rollup(rows)
            label(x0 + 684, y + 15, a[-1] if a else "-", 18, "#183643", "mm")
            y += 33
    buf = io.BytesIO()
    im.crop((0, 0, 1320, y + 22)).save(buf, "PNG")
    store("performance.png", buf.getvalue(), check)


def tables(report, check):
    names = list(report[CASES[0]]["whole"])
    score = metric("joint-checks.json")["bounded over prior"]
    summary = metric("robustness.json")
    attribution = metric("means.json")
    lines = [
        "# All 43 Delta conductivity gauges",
        "",
        "Equal weight per supported gauge and start. Each comparison uses the same quarter-hour observations. A run needs at least 24 readings in the indicated period. A held reading needs a measurement within six hours before the start. Two full runs lack that reading. Seven lead ranges overlap. The final start ends at 332 hours.",
        "",
        "## Comparing the different lead times",
        "",
        "The first three results count wins over holding steady for each research model on the same pairs. The error changes compare the latest model with the previous prior-tide model. It counts every supported run, including those with no held reading.",
        "",
        "| Period | Before pool update | Prior tide | Revised | Revised at excluded sites | Mean change in RMSE | Lower by over 1% | Higher by over 1% | Supported |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key, title in BANDS.items():
        g = score["bands"][key + "-all"]
        h = score["bands"][key + "-held"]
        z = summary["bands"][key]
        lines.append(
            f"| {title} | {z['native_wins']}/{g['hold']} | {g['control']}/{g['hold']} | {g['new']}/{g['hold']} | {h['new']}/{h['hold']} | {z['mean'] * 100:+.2f}% | {z['improved_1']} | {z['worse_1']} | {g['pairs']} |"
        )
    lines += [
        "",
        "## How the gains spread across the Delta",
        "",
        "Groups organize the gauges for reading. They do not imply separate water budgets. For the better and worse counts, relative changes smaller than one billionth are treated as ties.",
        "",
        "| Area | Supported | Better | Worse | Mean change | Worst change | Wins over holding before | Wins now |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for group, g in score["summary"]["whole"].items():
        lines.append(
            f"| {group} | {g['n']} | {g['improved']} | {g['worse']} | {g['mean'] * 100:+.2f}% | {g['worst'] * 100:+.2f}% | {g['wins']['prior']}/{g['hold']} | {g['wins']['bounded']}/{g['hold']} |"
        )
    lines += [
        "",
        "## Station detail",
        "",
        "Values are median root mean square errors in µS/cm. Negative percentage changes mean lower error. Percentages use each paired run before taking the median, so they can differ from the change between the two displayed numbers. The last column gives the median share of remaining squared error due to the mean difference within 25-hour blocks. A high share points to average level as a useful starting point. It does not establish the cause. An asterisk marks a station excluded from initialization.",
        "",
    ]

    for group, ids in GROUPS.items():
        lines += [
            "### " + group,
            "",
            "| Station | Starts | Before | Revised | Change | Wins vs holding | Week two error | Day 14 error | Mean share |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for j in ids:
            s = names[j]
            label = ("\\* " if 2 <= j < 10 else "") + s
            a, w, d = [
                rollup([report[c][b][s] for c in CASES])
                for b in ["whole", "week2", "d14"]
            ]
            if not a:
                lines.append(
                    f"| {label} | 0 | N/A | N/A | N/A | N/A | N/A | N/A | N/A |"
                )
                continue
            share = median(
                attribution[c][s]["25"] for c in CASES if s in attribution[c]
            )

            def shown(x):
                return f"{x[2]:.2f} ({x[0]})" if x else "N/A"

            lines.append(
                f"| {label} | {a[0]} | {a[1]:.2f} | {a[2]:.2f} | {a[3]:+.2f}% | {a[4]} | {shown(w)} | {shown(d)} | {100 * share:.1f}% |"
            )
        lines.append("")
    lines += [
        "Week two and day 14 show the number of supported starts in parentheses. [All paired RMSE, absolute error, bias, support and held readings](joint-scores.json). [All omissions and leave-one-start checks](robustness.json). [Squared-error components](means.json).",
        "",
    ]
    store("matched.md", "\n".join(lines).encode(), check)


if __name__ == "__main__":
    r = metric("joint-scores.json")
    tables(r, "--check" in sys.argv)
    display(r, "--check" in sys.argv)
