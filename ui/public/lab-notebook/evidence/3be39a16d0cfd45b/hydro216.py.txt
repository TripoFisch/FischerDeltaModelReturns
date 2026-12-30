"""Archive only previously declared overpass and field times, then pair by the clock."""

import sys
import numpy as np
from pathlib import Path
from datetime import datetime
from sources216 import (
    HERE,
    CACHE,
    YEARS,
    read,
    digest,
    site_urls,
    report,
    SITE,
    catalog,
)
from water216 import intervals, get, url, key

PREV = HERE.parent / "delta_flood_onset_20261230"


def visits():
    d = Path(sys.argv[2])
    files = {}
    selected = {}
    for name in ("height", "flow"):
        p = d / (name + ".json")
        assert digest(p) in (PREV / "inputs.json").read_text()
        files[name] = digest(p)
        for item in read(p)["features"]:
            r = item["properties"]
            t = datetime.fromisoformat(r["time"])
            if t.year not in YEARS or t.month > 5:
                continue
            assert (
                r["monitoring_location_id"] == SITE
                and r["approval_status"] == "Approved"
            )
            assert r["unit_of_measure"] == ("ft" if name == "height" else "ft^3/s")
            branch = selected.setdefault(
                t, {"datum": r["vertical_datum"] if name == "height" else None}
            )
            assert name not in branch
            branch[name] = float(r["value"])
    assert all("flow" in r and "height" in r for r in selected.values())
    assert len(selected) == 14
    return selected, files


def records():
    paired, files = visits()
    for item, t in sorted(intervals(), key=lambda p: p[1]):
        yield item, t, None
    for target, observed in sorted(paired.items()):
        yield "field", target, observed


def bracket(t, raw, code):
    eligible = {}
    reasons = []
    for r in raw:
        if r["parameter_code"] != code:
            continue
        assert r["monitoring_location_id"] == SITE and r["statistic_id"] == "00011"
        assert r["unit_of_measure"] == ("ft" if code == "00065" else "ft^3/s")
        if r["approval_status"] != "Approved" or r["value"] is None or r["qualifier"]:
            reasons.append([r["approval_status"], r["qualifier"]])
            continue
        dt = (datetime.fromisoformat(r["time"]) - t).total_seconds()
        assert dt not in eligible and abs(dt) < 2800
        eligible[dt] = float(r["value"])
    before = [k for k in eligible if -1800 <= k <= 0]
    after = [k for k in eligible if 0 <= k <= 1800]
    if not (before and after):
        return dict(
            supported=False,
            missing="bracket",
            available=len(eligible),
            excluded=reasons,
        )
    a, b = max(before), min(after)
    assert b > a
    value = (eligible[a] * b - eligible[b] * a) / (b - a)
    return dict(
        supported=True,
        prior_s=a,
        later_s=b,
        prior=eligible[a],
        later=eligible[b],
        value=value,
        excluded=reasons,
    )


def inspect():
    fields, src = visits()
    site = read(CACHE / "site.json")["properties"]
    entries = read(CACHE / "metadata.json")["features"]
    metadata = {}
    for row in entries:
        p = row["properties"]
        if p["parameter_code"] in ("00065", "00060") and p["statistic_id"] == "00011":
            metadata[p["parameter_code"]] = dict(
                unit=p["unit_of_measure"], name=p["parameter_name"]
            )
    support = dict(
        field_inputs=src,
        stage_units=metadata,
        site={
            k: site[k]
            for k in (
                "monitoring_location_name",
                "altitude",
                "altitude_accuracy",
                "vertical_datum",
                "horizontal_positional_accuracy",
            )
        },
        inventory={
            k: dict(source=u, sha256=digest(CACHE / (k + ".json")))
            for k, u in site_urls().items()
        },
        catalog={yr: catalog(yr)[1] for yr in YEARS},
        rows=[],
    )
    for item, t, field in records():
        packet = dict(item=item, when=t.isoformat(), source=url(t))
        if key(t).is_file():
            raw = get(t)
            packet.update(
                sha256=digest(key(t)),
                height_ft=bracket(t, raw, "00065"),
                flow_cfs=bracket(t, raw, "00060"),
            )
            if field is not None:
                packet.update(measured=field)
                if packet["height_ft"]["supported"]:
                    packet["stage_delta_m"] = (
                        packet["height_ft"]["value"] - field["height"]
                    ) * 0.3048
        else:
            packet.update(available=False)
        support["rows"].append(packet)
    d = [r["stage_delta_m"] for r in support["rows"] if "stage_delta_m" in r]
    if d:
        support["field_differences_m"] = dict(
            n=len(d), mae=float(np.mean(np.abs(d))), maximum=float(np.max(np.abs(d)))
        )
    return support


if __name__ == "__main__":
    assert __debug__
    if "fetch" in sys.argv:
        for item, t, m in records():
            try:
                raw = get(t)
                print(t.date(), len(raw), flush=True)
            except (OSError, AssertionError, ValueError) as e:
                print(type(e).__name__, getattr(e, "code", None), flush=True)
                if getattr(e, "code", None) == 429:
                    break
    else:
        result = inspect()
        print(result.get("field_differences_m"))
        print(
            [
                (e["when"][:10], round(e["height_ft"].get("value", -1.0), 2))
                for e in result["rows"]
                if "height_ft" in e
            ][:40]
        )
        report(result, "stage")
