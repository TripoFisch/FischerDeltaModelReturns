"""Read the CDEC archive with strict quality, units and two explicit clocks."""

from datetime import datetime
import numpy as np
from archives import INITIAL, packet, proof, digest, source, emit
from comparison216 import ZONES

FOOT = 0.3048
ZERO = source("reference.json")["forward"]["usgs"]["converted_m"]
FLOW = FOOT**3


def measure(t, raw, zone, sensor):
    spec = {1: ("RIV STG", "FEET"), 20: ("FLOW", "CFS")}
    values = {}
    exclusions = 0
    for p in raw:
        assert (
            p["stationId"] == "YBY" and p["SENSOR_NUM"] in spec and p["durCode"] == "E"
        )
        if p["SENSOR_NUM"] != sensor:
            continue
        assert (p["sensorType"], p["units"]) == spec[sensor]
        at = datetime.strptime(p["obsDate"], "%Y-%m-%d %H:%M").replace(tzinfo=zone)
        seconds = (at - t).total_seconds()
        if abs(seconds) > 1800:
            continue
        v = p.get("value")
        if (
            v is None
            or not np.isfinite(v)
            or p["dataFlag"].strip()
            or (v < 0 if sensor == 20 else v < -100)
        ):
            exclusions += 1
            continue
        assert seconds not in values
        values[seconds] = float(v)
    before = [k for k in values if k <= 0]
    after = [k for k in values if k >= 0]
    result = dict(flagged=exclusions, n=len(values), supported=bool(before and after))
    if before and after:
        a, b = max(before), min(after)
        v = values[a] if a == b else (values[a] * b - values[b] * a) / (b - a)
        assert min(values[a], values[b]) - 1e-8 <= v <= max(values[a], values[b]) + 1e-8
        result.update(
            before_s=a, after_s=b, value=v * FOOT + ZERO if sensor == 1 else v * FLOW
        )
    return result


def both(t, raw, zone):
    h, q = (measure(t, raw, zone, k) for k in (1, 20))
    out = dict(height=h, flow=q, supported=h["supported"] and q["supported"])
    if out["supported"]:
        out.update(stage=h["value"], discharge=q["value"])
    return out


def difference(row, h, q):
    return dict(
        stage_m=row["stage"] - h,
        flux_m3s=row["discharge"] - q,
        relative=abs(row["discharge"] - q) / max(10.0, q),
        changed=(row["discharge"] > 100.0) != (q > 100.0),
    )


def summarize(values):
    stats = {}
    for mode in ("federal", "field"):
        pairs = [(k, v[mode]) for k, v in values.items() if mode in v]
        if not pairs:
            continue
        days, rows = zip(*pairs)
        result = stats[mode] = dict(
            n=len(rows),
            years=sorted(set(k[:4] for k in days)),
            changed=sum(r["changed"] for r in rows),
        )
        for key in ("stage_m", "flux_m3s", "relative"):
            y = np.array([r[key] for r in rows])
            result[key] = dict(
                mean_abs=float(np.mean(abs(y))),
                median_abs=float(np.median(abs(y))),
                worst_abs=float(max(abs(y))),
                worst_date=days[abs(y).argmax()],
            )
        result["met"] = bool(
            result["n"] >= 10
            and len(result["years"]) >= 2
            and result["stage_m"]["median_abs"] < 0.03
            and result["relative"]["median_abs"] < 0.10
            and result["changed"] <= 0.10 * result["n"]
        )
    return stats


def main():
    result = dict(
        prior={
            k: digest(proof(k + ".json"))
            for k in ("stage", "gauge", "widths", "reference")
        },
        time_series={},
        comparisons={},
    )
    widths = source("widths.json")["measured"]
    for record in source("stage.json")["rows"]:
        t = datetime.fromisoformat(record["when"])
        day = t.date().isoformat()
        raw, receipt = packet(day, INITIAL)
        assert record["height_ft"]["supported"] and record["flow_cfs"]["supported"]
        h = record["height_ft"]["value"] * FOOT + ZERO
        q = record["flow_cfs"]["value"] * FLOW
        key = record["when"]
        assert q >= 0 and key not in result["time_series"]
        a = result["time_series"][key] = dict(
            archive=receipt,
            group="field" if record["item"] == "field" else "image",
            q=q,
            h=h,
        )
        for z, zone in ZONES.items():
            row = a[z] = both(t, raw, zone)
            if row["supported"]:
                row["federal"] = difference(row, h, q)
                if record["item"] == "field":
                    meta = widths[key]
                    row["field"] = difference(row, meta["stage"], meta["discharge"])
                    row["quality"] = meta["rated"]
                    row["branches"] = len(meta["names"])
    for zone in ZONES:
        out = result["comparisons"][zone] = {}
        for group in ("all", "field", "image", "high", "low"):
            subset = {
                k: r[zone]
                for k, r in result["time_series"].items()
                if group == "all"
                or r["group"] == group
                or (group == "high" and r["q"] > 100.0)
                or (group == "low" and r["q"] <= 100.0)
            }
            out[group] = summarize(subset)
    return result


if __name__ == "__main__":
    r = main()
    for key, metrics in r["comparisons"].items():
        print(key, metrics["all"])
        for group in ("image", "high", "low"):
            print(
                group,
                metrics[group].get("federal", {}).get("n"),
                metrics[group].get("federal", {}).get("met"),
            )
    emit(r, "support")
