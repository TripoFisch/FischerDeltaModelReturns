"""Reconcile period means, integrated water and depicted cumulative traces.
All mass-balance amounts use positive intake for this diagnostic alone.
"""

import json
import re
from datetime import datetime
from pathlib import Path

import numpy as np
import pypdfium2 as pdf

from alviso_source import STORE, freeze, sha
from fetch_gates import lock, put

FRAME = (74.517, 528.219, 348.869, 707.261)
BREAKS = (195.739, 213.775, 246.710)
COLORS = {"water": [190, 146, 45], "SS": [42, 86, 152]}
EXTENT = {"water": 250_000_000.0, "SS": 3.3}
SCALES = (3, 5)
ACRE = 4046.8564224


def document():
    r = json.loads(Path("receipt-a8.json").read_bytes())
    f = STORE / "a8.pdf"
    assert r["identity"] == freeze() and sha(f) == r["sha256"]
    book = pdf.PdfDocument(f)
    assert "10.3133/sir20225113" in book[3].get_textpage().get_text_bounded()
    return book


def read_table(book):
    txt = book[84].get_textpage().get_text_bounded().replace("\r", "").replace("−", "-")
    foot = txt.split("Table 7.")[-1]
    assert (
        "standard error of the daily" in foot
        and "Negative daily mean flux values represent flux into" in foot
    )
    assert "other two water conveyance structures" in txt
    out = {"water": [], "SS": []}
    for line in foot.splitlines():
        result = re.fullmatch(
            r"(Water|SS) ([A-D]) (\S+) (\S+) (\d+) (-[\d.]+) \(([\d.]+)\) (.+) In",
            line.strip(),
        )
        if result is None:
            continue
        measure, period, x, y, n, rate, se, units = result.groups()
        start, stop = [datetime.strptime(d, "%m/%d/%Y").date() for d in (x, y)]
        water = measure == "Water"
        assert units == ("(m3 x 1000)/d" if water else "t/d")
        f = 1000.0 if water else 1.0
        out["water" if water else "SS"].append(
            {
                "period": period,
                "from": start.isoformat(),
                "through": stop.isoformat(),
                "days": int(n),
                "end_minus_start": (stop - start).days,
                "mean_in": -float(rate) * f,
                "se": float(se) * f,
            }
        )
    for series in out.values():
        assert [r["period"] for r in series] == list("ABCD")
        assert all(
            r["days"] == r["end_minus_start"] and r["mean_in"] > 0 for r in series
        )
    return out


def curve(page, scale):
    left, low, right, high = FRAME
    z = page.render(scale=scale).to_pil().convert("RGB")
    y_min = 792 - high
    p = (
        int(np.ceil(scale * left)),
        int(np.ceil(scale * y_min)),
        int(np.floor(scale * right)),
        int(np.floor(scale * (792 - low))),
    )
    rgb = np.asarray(z.crop(p)).astype(int)
    lines = {}
    for marker, c in COLORS.items():
        i, j = np.where(np.max(abs(rgb - c), axis=2) <= 16)
        x = (p[0] + j + 0.5) / scale
        y = ((p[1] + i + 0.5) / scale - y_min) / (high - low)
        assert min(x) < 87 and max(x) > 334
        # First observation is cumulative from near zero, shown separately.
        points = [x.min(), *BREAKS, x.max()]
        result = []
        for xi in points:
            close = abs(x - xi) <= 1.5
            assert close.any()
            result.append(
                {
                    "x": xi,
                    "support": int(close.sum()),
                    "extent_fraction": float(np.median(y[close])),
                    "local_bounds": [float(y[close].min()), float(y[close].max())],
                }
            )
        lines[marker] = result
    return lines


def compare(table, rows):
    match = {}
    totals = {
        k: np.array([r["mean_in"] * r["days"] for r in t]) for k, t in table.items()
    }
    for kind, t in table.items():
        readings = np.array(
            [[point["extent_fraction"] for point in r[kind]] for r in rows.values()]
        )
        discrepancy = np.ptp(readings, axis=0)
        assert max(discrepancy) < 0.02, discrepancy
        line = readings.mean(0)
        amount = np.diff(line) * EXTENT[kind]
        tab = totals[kind]
        residual = amount - tab
        bound = 0.02 * EXTENT[kind] + np.array([2 * r["se"] * r["days"] for r in t])
        proportions = {
            k: float(np.sum(abs(amount / sum(amount) - v / sum(v))))
            for k, v in totals.items()
        }
        match[kind] = {
            "max_fraction_render_difference": max(discrepancy),
            "integrated_from_means": tab.tolist(),
            "sum_means": sum(tab),
            "endpoint_differences": amount.tolist(),
            "total_figure": sum(amount),
            "difference": residual.tolist(),
            "declared_flag_bound": bound.tolist(),
            "flagged": [t[i]["period"] for i in np.flatnonzero(abs(residual) > bound)],
            "shape_distance_L1": proportions,
            "implied_days_at_listed_mean": [
                v / r["mean_in"] for v, r in zip(amount, t, strict=True)
            ],
        }
    return match


def inventory(water, observed):
    d = np.array([r["days"] for r in water])
    durations = np.r_[d, d.sum()]
    se = np.array([r["se"] for r in water])
    rate = np.array([r["mean_in"] for r in water])
    figure = observed["endpoint_differences"]
    volumes = {
        "mean": rate * d,
        "minus_two_se": (rate - 2 * se) * d,
        "combined": 0.5 * (rate - 2 * se) * d,
        "as_printed": np.array(figure),
    }
    out = {}
    for label, area in [
        ("mapped", 5.36e6),
        *((str(k), k * ACRE) for k in (1280, 1400, 1440)),
    ]:
        cases = out[label] = {"area": area, "tests": {}}
        for tag, v in volumes.items():
            water_m3 = np.r_[v, sum(v)]
            equivalents = water_m3 / area
            evaporation = 0.01 if tag == "combined" else 0.0
            stress = {}
            for storage in (1, 2, 4):
                balance = water_m3 - area * (storage + evaporation * durations)
                stress[storage] = {
                    "residual_m3": balance.tolist(),
                    "minimum_other_outflow_m3_s": np.maximum(
                        0.0, balance / durations / 86400.0
                    ).tolist(),
                    "excess_depth_m": (balance / area).tolist(),
                    "required_loss_mm_day": np.maximum(
                        0.0, (equivalents - storage) * 1000.0 / durations
                    ).tolist(),
                }
            cases["tests"][tag] = {"rise_m": equivalents.tolist(), "storage_m": stress}
    return {
        "areas": out,
        "rate_m3s": (rate / 86400).tolist(),
        "omission_15min_10x_m3": (rate / 96 * 10).tolist(),
        "fraction_of_period": (10.0 / (96 * d)).tolist(),
        "days": durations.tolist(),
    }


def main():
    key = lock("budget.sha256")
    doc = document()
    table = read_table(doc)
    rows = {scale: curve(doc[85], scale) for scale in SCALES}
    doc.close()
    evidence = compare(table, rows)
    balance = inventory(table["water"], evidence["water"])
    output = {
        "identity": key,
        "convention": "Positive intake, m3 for water or t for suspended sediment.",
        "table": table,
        "endpoint_readings": rows,
        "comparison": evidence,
        "inventory": balance,
    }
    put(Path("budget.json"), output)
    for k, p in evidence.items():
        print(k, p["sum_means"], p["total_figure"], p["flagged"])
    print(
        "stress",
        balance["areas"]["1440"]["tests"]["combined"]["storage_m"][4][
            "minimum_other_outflow_m3_s"
        ],
    )


if __name__ == "__main__":
    main()
