"""Apply the frozen Buoy 10 calibration without fitting on any 2026 outcomes."""

from collections import Counter, defaultdict
from datetime import date, timezone
import argparse
import json
import math
from pathlib import Path
import re
from statistics import median
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "buoy10_20261227"
sys.path.insert(0, str(BASE))

import intake  # noqa: E402
import rates  # noqa: E402
import tide  # noqa: E402


def washington(raw):
    from lxml import html

    def label(x):
        return " ".join(x.text_content().split())

    page = html.fromstring((raw / "wa.html").read_bytes())
    (table,) = [
        t
        for t in page.xpath("//table")
        if label(t.xpath("preceding::h2[1]|preceding::h3[1]|preceding::h4[1]")[-1]) == "2026"
    ]
    trs = table.xpath(".//tr")
    assert "".join(label(trs[0]).lower().split()) == "dateboatsanglerschinookkeptcohokeptretentionallowed"
    assert not table.xpath(".//td[@rowspan]")
    rows = defaultdict(list)
    for tr in trs[1:]:
        fields = [label(c) for c in tr.xpath("./td|./th")]
        assert len(fields) == 6
        day = intake.fish_date(2026, {"Aug 4.": "Aug. 4"}.get(fields[0], fields[0]))
        if day.month == 8 and day.day <= 21:
            rows[day].append(fields)
    valid, reasons = [], Counter()
    for day, candidates in sorted(rows.items()):
        fields = candidates[0]
        reason = intake.classify(fields, len(candidates) != 1)
        if reason == "included":
            valid.append(dict(day=day, anglers=int(fields[2]), kept=int(fields[3])))
        else:
            reasons[reason] += 1
    return valid, dict(omitted=21 - len(rows), excluded=dict(reasons), kind="reported anglers")


def oregon2026(raw):
    from pypdf import PdfReader

    report = PdfReader(raw / "B10_2026.pdf")
    rows, excluded = {}, Counter()
    for page in report.pages:
        text = page.extract_text().replace("‐", "-").replace(",", "")
        flat = "".join(text.lower().split())
        assert "est.anglertrips" in flat and "estimatedretainedcatch" in flat
        for line in text.splitlines():
            if not re.match(r"^\d+-Aug\b", line):
                continue
            fields = line.split()
            day = intake.fish_date(2026, fields[0])
            if day.day > 21:
                continue
            assert day not in rows
            rows[day] = None
            if len(fields) != 14 or not all(x.isdigit() for x in fields[1:7]):
                excluded["malformed"] += 1
                continue
            _, anglers, chinook, coho, steelhead, total = map(int, fields[1:7])
            if anglers < 10:
                excluded["small_or_zero"] += 1
                continue
            kept = [chinook, coho, steelhead, total]
            check = all(
                abs(n / anglers - float(u)) <= 0.005001 for n, u in zip(kept, fields[7:11], strict=True)
            )
            if chinook + coho + steelhead != total or not check:
                excluded["discrepancy"] += 1
                continue
            rows[day] = dict(day=day, anglers=anglers, kept=chinook)
    return [r for r in rows.values() if r], dict(
        kind="estimated trips", omitted=21 - len(rows), excluded=dict(excluded)
    )


def ranges(raw, year):
    values = intake.hourly(raw, f"level{year}.json")
    series = {int(t.replace(tzinfo=timezone.utc).timestamp()): v for t, v in values.items()}
    times = np.array(sorted(series), dtype=np.int64)
    heights = np.array([series[t] for t in times])
    forecasts, leads = {}, []
    for lead in range(1, 15):
        harmonic, hold = [], []
        for i in range(1, 22):
            day = date(year, 8, i)
            t = tide.stamp(day)
            predicted = tide.predicted_range(times, heights, t, lead)
            if predicted is None:
                continue
            forecasts[day, lead] = predicted
            observed = tide.measured(series, t)
            previous = tide.measured(series, t - (lead + 1) * tide.DAY)
            if observed is None or previous is None:
                continue
            harmonic.append(predicted - observed)
            hold.append(previous - observed)
        row = dict(lead=lead, n=len(harmonic), lower=False)
        if harmonic:
            a, b = tide.metric(harmonic), tide.metric(hold)
            row.update(tide=a, held=b, lower=a["rmse"] < b["rmse"])
        leads.append(row)
    wins = sum(r["lower"] for r in leads)
    return forecasts, dict(wins=wins, leads=leads, passed=wins >= 10 and min(r["n"] for r in leads) >= 17)


def calibrated(rows, forecasts):
    """Reconstruct and verify all slopes from the prior study before using them."""
    original = json.loads((BASE / "tide-catch.json").read_bytes())["chinook"]
    control = json.loads((BASE / "weeks.json").read_bytes())["chinook"]
    training = [r for r in rows if 2014 <= r["day"].year < 2020]
    assert len(training) == control["training_days"] == 111
    flat = rates.fit(training, "chinook")
    weekly = rates.fit(training, "chinook", True)
    assert dict(flat=flat, week=weekly) == control["training_scales"]
    parameters = {}
    for lead in range(1, 15):
        assert all((r["day"], lead) in forecasts for r in training)
        unused, slope = tide.residuals(training, "chinook", forecasts, lead)
        assert not unused and math.isclose(slope, original["leads"][lead - 1]["slope"], rel_tol=1e-12)
        centers = []
        for i in range(3):
            group = [r for r in training if rates.week(r) == i]
            centers.append(
                math.fsum(r["anglers"] * forecasts[r["day"], lead] for r in group)
                / sum(r["anglers"] for r in group)
            )
        parameters[lead] = dict(
            slope=slope, centers=centers, flat=100 * flat[0], weekly=[100 * x for x in weekly]
        )
    return parameters


def predict(day, forecast, parameters):
    week = (day.day - 1) // 7
    weekly = parameters["weekly"][week]
    delta = parameters["slope"] * (forecast - parameters["centers"][week])
    return dict(flat=parameters["flat"], week=weekly, tide=max(0, weekly + delta))


def statistics(rows):
    efforts = sum(n for _, n, _ in rows)
    output = dict(n=len(rows), dates=len({d for d, _, _ in rows}), weighted_effort=efforts)
    if not rows:
        return output
    for k in ("flat", "week", "tide"):
        e = [r[k] for _, _, r in rows]
        output[k] = dict(
            rmse=math.sqrt(math.fsum(n * r[k] * r[k] for _, n, r in rows) / efforts),
            unweighted=math.sqrt(math.fsum(x * x for x in e) / len(e)),
            bias=math.fsum(n * r[k] for _, n, r in rows) / efforts,
            median_abs=median(map(abs, e)),
            worst_abs=max(map(abs, e)),
        )
    return output


def summaries(by_lead):
    leads, bands = [], []
    support = True
    for k, rows in by_lead.items():
        counts = Counter((day.day - 1) // 7 for day, _, _ in rows)
        if len(rows) < 14 or min(counts[i] for i in range(3)) < 3:
            support = False
        leads.append(dict(lead=k, **statistics(rows)))
    for a, b in rates.BANDS:
        bands.append(dict(days=[a, b], **statistics([r for k in range(a, b + 1) for r in by_lead[k]])))

    def beats(r, factor):
        return r["n"] > 0 and r["tide"]["rmse"] <= factor * min(r["week"]["rmse"], r["flat"]["rmse"])

    return dict(
        leads=leads,
        bands=bands,
        support=support,
        lead_guard=all(beats(r, 1.05) for r in leads),
        band_gain=all(beats(r, 0.95) for r in bands),
    )


def evaluate(rows, source, forecasts, parameters, water):
    assert len({r["day"] for r in rows}) == len(rows)
    groups = {}
    for lead in range(1, 15):
        group = groups[lead] = []
        for r in rows:
            day = r["day"]
            if (day, lead) not in forecasts:
                continue
            values = predict(day, forecasts[day, lead], parameters[lead])
            errors = {k: v - 100 * r["kept"] / r["anglers"] for k, v in values.items()}
            group.append((day, r["anglers"], errors))
    result = summaries(groups)
    passed = water["passed"] and result["support"] and result["lead_guard"] and result["band_gain"]
    flags = Counter()
    for r in rows:
        omitted = {k: [x for x in v if x[0] != r["day"]] for k, v in groups.items()}
        check = summaries(omitted)
        flags["both_error_checks" if check["lead_guard"] and check["band_gain"] else "miss"] += 1
    return dict(
        source=source,
        dates=len(rows),
        effort=sum(r["anglers"] for r in rows),
        **result,
        omit_each_date=dict(flags),
        passed=passed,
    )


def run(raw):
    original = json.loads((BASE / "inventory.json").read_bytes())["receipts"]
    old_tides = json.loads((BASE / "tide.json").read_bytes())["receipts"]
    for manifest in (original, old_tides):
        assert intake.provenance(raw, list(manifest)) == manifest
    files = ["B10_2026.pdf", "level2026.json"]
    extra = intake.provenance(raw, files)
    training, _ = intake.washington(raw)
    prior, _ = tide.water(raw)
    params = calibrated(training, prior)
    data, quality = intake.oregon(raw)
    outputs = {}
    for y in range(2023, 2027):
        inputs, checks = ranges(raw, y)
        outputs[str(y)] = dict(water=checks)
        if y == 2026:
            wa, info = washington(raw)
            outputs[str(y)]["washington"] = evaluate(wa, info, inputs, params, checks)
            rows, info = oregon2026(raw)
        else:
            rows = [
                r
                for r in data
                if r["day"].year == y and r["day"].month == 8 and r["day"].day <= 21 and r["anglers"] >= 10
            ]
            info = dict(kind=quality[str(y)]["kind"], omitted=21 - len(rows))
        outputs[str(y)]["oregon"] = evaluate(rows, info, inputs, params, checks)
    return dict(
        captures=extra, years=outputs, oregon_pass=all(x["oregon"]["passed"] for x in outputs.values())
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw", type=Path)
    output = run(p.parse_args().raw)
    intake.write_or_check(HERE / "results.json", output)
    for y, r in output["years"].items():
        print(y, "water", r["water"]["wins"], r["water"]["passed"])
        for state in ("oregon", "washington"):
            if state not in r:
                continue
            s = r[state]
            print(state, s["source"], s["dates"], s["effort"], s["passed"], s["omit_each_date"])
            for b in s["bands"]:
                print(
                    b["days"],
                    [round(b[k]["rmse"], 3) for k in ("flat", "week", "tide")] if b["n"] else "missing",
                )
