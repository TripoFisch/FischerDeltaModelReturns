"""Add issued tidal gauge errors to the ordinary issue-by-target calendar.

The archive records exact matches only. Keep a distinct kind so the ledger's
river baselines, replay scores and counted stations never absorb tidal targets.
"""

from __future__ import annotations

import math
import time

from . import ledger
from .tidal_scores import DAY, gauges_for

KIND = "tidal"
PARAMETER = {
    "flow": "discharge",
    "level": "water_level_cm",
    "change": "hourly_change_cm",
}


def date(epoch: int) -> str:
    return time.strftime("%Y-%m-%d", time.gmtime(epoch))


def extend(forecasts, report, region_dir):
    """Attach one row per station, UTC publication day and target day.

    Older reports can support next-day cells only. Never infer issuance
    dates from short/medium/long lead-band aggregates spanning several days.
    """
    generated = forecasts["generated"]
    if (
        report["schema"] != 1
        or report["region"] != region_dir.name
        or forecasts["region"] != report["region"]
        or not generated - DAY <= report["generated"] <= generated
        or report["window_days"] != forecasts["window_days"]
        or tuple(forecasts["columns"]) != ledger.FORECAST_COLUMNS
    ):
        raise ValueError("stale or incompatible tidal report")
    sites = {g.site: g for g in gauges_for(region_dir)}
    points, rows = [], []
    for station in report["stations"]:
        g = sites.pop(station["site"], None)
        if g is None or any(station[k] != v for k, v in vars(g).items()):
            raise ValueError("tidal station identity mismatch")
        cells = station.get("issued_days")
        if cells is None:
            # The old report certifies a single calendar date of issue
            # for each next-day score. Earlier files with totals have none.
            cells = (station["scores"]["next_day"] or {}).get("daily", [])
            if any(d["first_issue"] // DAY + 1 != d["day"] // DAY for d in cells):
                raise ValueError("invalid next-day timing")
        if not cells:
            continue
        point = len(forecasts["points"]) + len(points)
        # A regional section is directly sampled but lacks a holdout.
        # Keep it separate from both independent stations and nearby proxies.
        role = "section" if g.section is not None and g.role == "regional" else g.role
        label = "gauge section, no independent holdout" if role == "section" else role
        points.append(
            {
                "reach": "tidal",
                "source": g.source,
                "site": g.site,
                "role": role,
                **({"section": g.section} if g.section is not None else {}),
                "parameter": PARAMETER[g.measure],
                "name": f"{g.name} ({label})",
            }
        )
        seen = set()
        for d in cells:
            first, last = d["first_target"], d["last_target"]
            start, stop = d["first_issue"], d["last_issue"]
            target = d["day"]
            issued = start // DAY * DAY
            lead = (target - issued) // DAY
            if (
                target % DAY
                or (issued, target) in seen
                or not 0 <= lead <= 2
                or not start <= stop < issued + DAY
                or first - start > 2 * DAY
                or last - stop > 2 * DAY
                or first % 900
                or last % 900
                or start >= first
                or stop >= last
                or not target <= first <= last < target + DAY
                or last > report["generated"]
                or type(d["n"]) is not int
                or not 0 < d["n"] <= (last - first) // 900 + 1
                or not math.isfinite(d["rmse"])
                or not math.isfinite(d["bias"])
                or d["rmse"] < 0
                or abs(d["bias"]) > d["rmse"] + 0.001
            ):
                raise ValueError("invalid or duplicated tidal cell")
            seen.add((issued, target))
            if first <= generated - forecasts["window_days"] * DAY:
                continue  # do not guess a partial cell from aggregate moments
            values = {
                "point": point,
                "kind": KIND,
                "issue_day": date(issued),
                "target_day": date(target),
                "lead_days": lead,
                "n": d["n"],
                "bias": d["bias"],
                "rmse": d["rmse"],
                "persistence_n": 0,
                "source_n": 0,
            }
            rows.append([values.get(k) for k in ledger.FORECAST_COLUMNS])
    if sites or any(r[1] == KIND for r in forecasts["rows"]):
        raise ValueError("incomplete or duplicate tidal history")
    forecasts["points"].extend(points)
    forecasts["rows"].extend(rows)
    forecasts["tidal_generated"] = report["generated"]
    return len(rows)
