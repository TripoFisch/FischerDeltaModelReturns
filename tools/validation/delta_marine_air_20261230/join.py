"""Independent forecast joins for observed air and wind. Freeze first, verify separately."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from fetch import DAYS, load, stamp
from forcing import weather
from freeze import AIR, CODES, CONFIG, connect, select, stations
from join_report import BANDS, describe
from memory import ARCHIVE
from sources import STEPS, extract
from verify import match, measurements, metric

HERE = Path(__file__).resolve().parent
CODES_BY_FIELD = {"air_temperature": "temperature_2m", "wind_speed": "wind_speed_10m"}


def timelines(v, h, observed, at_issue, nonnegative):
    if np.min(h) <= 0:
        raise ValueError("Forecast times must follow issue")

    def ramp(ref, period):
        series = v + (observed - ref) * np.maximum(0.0, 1.0 - h / period)
        return np.maximum(0.0, series) if nonnegative else series

    out = {"current": ramp(v[0], 24), "raw": v, "short": ramp(v[0], 6), "aligned": ramp(at_issue, 24)}
    for series in out.values():
        np.testing.assert_array_equal(series[h >= 24], v[h >= 24])
    np.testing.assert_array_equal(out["short"][h >= 6], v[h >= 6])
    return out


def fingerprint(fields):
    return hashlib.sha256(
        b"".join(np.ascontiguousarray(fields[k], dtype="<f8").tobytes() for k in sorted(fields))
    ).hexdigest()


def prepare(day, work, prior, scratch, db):
    sky, arrays, _, source = extract(day, prior, scratch)
    proof = load(HERE / "forecasts.json")["runs"][day]
    assert source["raw_digest"] == load(HERE / "sources.json")[day]["raw_digest"]
    file = (
        prior / "season/09-18/operated-quality.json"
        if day == "09-18"
        else (work if day == "11-19" else work / day) / "wired/operated-quality.json"
    )
    assert stamp(file) == proof["packet"]
    packet = load(file)
    issue = proof["issue"]
    assert issue == sky["origin"] == packet["issue"]
    with np.load(scratch / (day + ".npz"), allow_pickle=False) as f:
        old = {k: f[k] for k in f.files}
    assert fingerprint(old) == proof["fields_sha256"]
    times = old["times"]
    h = (times - issue) / 3600
    cut = (issue - packet["start"]) // 900
    idx = (times - packet["start"]) // 900
    model, _ = weather(packet, sky)
    age = (issue - sky["cycle"]) // 3600
    assert age in (6, 8) and np.array_equal(h, STEPS - age)
    fields = {"times": times}
    receipt = {"issue": issue, "cycle_age_h": age, "first_h": int(h[0]), "held": {}}
    for f, code in CODES_BY_FIELD.items():
        raw = arrays["center"][code][STEPS]
        at_issue = np.interp(age, [6, 9], arrays["center"][code][[6, 9]])
        options = timelines(raw, h, packet["weather"][f][cut], at_issue, f == "wind_speed")
        np.testing.assert_array_equal(options["current"], np.array(model["weather"][f])[idx])
        for mode, v in options.items():
            fields[f + "_" + mode] = np.tile(v[:, None], (1, len(CODES)))
        fields[f + "_site"] = np.column_stack([arrays[s][code][STEPS] for s in CODES])
        if f == "air_temperature":
            np.testing.assert_array_equal(fields[f + "_current"], old[f + "_L"])
            np.testing.assert_array_equal(fields[f + "_site"], old[f + "_site"])
            fields[f + "_I"] = old[f + "_I"]
            fields[f + "_Iraw"] = old[f + "_I"] - old[f + "_L"] + old[f + "_center"]
            fields[f + "_Iraw"][h >= 24] = fields[f + "_I"][h >= 24]
        hold = np.full(len(CODES), np.nan)
        held = {}
        for i, site in enumerate(CODES):
            observed, _ = select(db, stations()[site], f, issue - 5401, issue)
            if observed:
                t = max(observed)
                hold[i], s, fetched = observed[t]
                held[site] = {
                    "lag_s": issue - t,
                    "source": s,
                    "proven": bool(fetched and 0 < fetched <= issue),
                }
        fields[f + "_hold"] = hold
        receipt["held"][f] = held
    # Joint removal is the Cartesian product. No wind term enters the air series or vice versa.
    receipt["series_sha256"] = fingerprint(fields)
    np.savez(scratch / (day + "-join.npz"), **fields)
    return receipt


def freeze(work, prior, scratch, training):
    assert stamp(training) == AIR and stamp(CONFIG) == load(HERE / "forecasts.json")["config_sha256"]
    db = connect(training)
    try:
        result = {day: prepare(day, work, prior, scratch, db) for day in DAYS}
    finally:
        db.close()
    (scratch / "join-frozen.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


def verify(db, folder, day, receipt, old):
    with np.load(folder / (day + "-join.npz"), allow_pickle=False) as data:
        fields = {k: data[k] for k in data.files}
    assert receipt["series_sha256"] == fingerprint(fields)
    issue = receipt["issue"]
    times = fields["times"]
    h = (times - issue) / 3600
    output = {}
    for f in CODES_BY_FIELD:
        v = {k.removeprefix(f + "_"): arr for k, arr in fields.items() if k.startswith(f + "_")}
        out = output[f] = {"scores": {}, "availability": {}}
        for j, s in enumerate(CODES):
            raw, report = measurements(db, stations()[s], f, issue, issue + 336 * 3600)
            out["availability"][s] = report
            for width in ("1800", "900"):
                obs, report[width] = match(raw, times, int(width))
                stats = out["scores"].setdefault(width, {})
                for band, (lo, hi) in BANDS.items():
                    group = stats.setdefault(
                        band, {"possible": int(np.sum((lo < h) & (h <= hi))), "sites": {}}
                    )
                    valid = (lo < h) & (h <= hi) & np.isfinite(obs)
                    row = group["sites"][s] = {"n": int(valid.sum())}
                    if valid.any():
                        y = obs[valid]
                        for mode, arr in v.items():
                            if mode == "hold":
                                if np.isfinite(arr[j]):
                                    row[mode] = metric(y, np.full_like(y, arr[j]))
                            else:
                                row[mode] = metric(y, arr[valid, j])
                        if f == "air_temperature" and band in old[f]["scores"][width]:
                            check = old[f]["scores"][width][band]["sites"][s]
                            for key, method in (
                                ("current", "L"),
                                ("raw", "center"),
                                ("site", "site"),
                                ("I", "I"),
                                ("hold", "hold"),
                            ):
                                assert row.get(key) == check.get(method)
                        if lo >= 24:
                            assert row["current"] == row["raw"] == row["short"] == row["aligned"]
    return output


def score(folder, ref):
    assert stamp(ref) == ARCHIVE
    frozen = load(folder / "join-frozen.json")
    old = load(HERE / "scores.json")["cases"]
    db = connect(ref)
    try:
        cases = {d: verify(db, folder, d, frozen[d], old[d]) for d in DAYS}
    finally:
        db.close()
    (folder / "join-scores.json").write_text(json.dumps(cases, separators=(",", ":"), allow_nan=False) + "\n")
    (folder / "join-summary.json").write_text(json.dumps(describe(cases), indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    {"freeze": freeze, "score": score}[sys.argv[1]](*map(Path, sys.argv[2:]))
