"""Score the archived Delta channel means at exact CDEC instants.

Inputs: observation snapshot, local ssc.npz, ordered channel IDs and a
private output folder. Only the summary is retained in the public evidence.
"""
import csv
from collections import Counter
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import tomllib

import numpy as np

from fdmr_plugins.turbidity import ssc_from_turbidity

ROOT = Path(__file__).resolve().parents[3]
CONFIG = ROOT / "regions/sf-bay-delta/dsm2.toml"
PRIOR = ROOT / "tools/validation/delta_heat_mud_20261230/results.json"
ORIGIN = 1795089600
END = 1796284800
DAY = 86400
SNAPSHOT = "5fe13ba5f3590d169d702021c0195232bdf259c5934d1cb12b9cd2489c0c11da"
UNITS = {"turbidity_ntu": "NTU", "turbidity_fnu": "FNU"}


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def station(db, spec, ids, times, predicted):
    number = spec["channel"]
    col = ids.index(number)
    if ids.count(number) != 1:
        raise ValueError("duplicate channel")
    sensor = spec["parameter"]
    unit = UNITS[sensor]
    series_id, measured_unit = db.execute(
        "SELECT id,unit FROM series WHERE source=? AND site=? AND parameter=?",
        (spec["source"], spec["site"], sensor)).fetchone()
    if unit != measured_unit:
        raise ValueError("unexpected turbidity unit")
    rows = db.execute(
        "SELECT t,value,qualifier,fetched_at FROM obs WHERE series_id=? AND t BETWEEN ? AND ? ORDER BY t",
        (series_id, ORIGIN - 25 * 3600, END)).fetchall()
    valid = [(t, v, flag, fetched) for t, v, flag, fetched in rows
             if v is not None and np.isfinite(v) and 0 <= v <= 4000]
    first = [r for r in valid if r[0] <= ORIGIN]
    after = [r for r in valid if r[0] > ORIGIN]
    a, b = spec["relation"]["a"], spec["relation"]["b"]

    def convert(value):
        return ssc_from_turbidity(value, a, b)

    held = convert(first[-1][1]) if first else None
    meta = dict(site=spec["site"], name=spec["name"], channel=number, column=col, parameter=sensor,
                native_unit=unit, conversion=spec["relation"], invalid_count=len(rows)-len(valid),
                flags=dict(Counter(str(row[2]) for row in after)), valid_after=len(after),
                last_t=first[-1][0] if first else None, last_retrieval=first[-1][3] if first else None,
                held=held, preissue_records_retrieved_in_time=sum(r[3] <= ORIGIN for r in first))
    matched = []
    for t, value, flag, fetched in after:
        if t not in times:
            continue
        v = float(predicted[times[t], col])
        if not np.isfinite(v) or v < 0:
            raise ValueError("invalid predicted sediment")
        matched.append(dict(t=t, site=spec["site"], channel=number, column=col,
                            observed=convert(value), raw=value, unit=unit, qualifier=flag,
                            fetched_at=fetched, held=held, baseline=v))
    meta.update(off_grid=len(after)-len(matched), matched=len(matched),
                missing_quarters=sum(t > ORIGIN for t in times) - len(matched))
    return meta, matched


def score(pred, actual):
    err = np.asarray(pred) - np.asarray(actual)
    return dict(bias=float(err.mean()), mae=float(abs(err).mean()),
                rmse=float(np.sqrt(np.mean(err**2))))


def blocks(series, times, day=DAY):
    return {k+1: series[(times > k*day) & (times <= (k+1)*day)] for k in range(14)}


def flat_runs(t, raw):
    # Compare adjacent scheduled quarters only. A gap breaks the run.
    parts = np.split(np.arange(len(t)), np.flatnonzero((np.diff(t) != 900) | (np.diff(raw) != 0)) + 1)
    flagged = np.zeros(len(t), bool)
    for part in parts:
        if len(part) >= 24:
            flagged[part] = True
    return flagged


def report(rows):
    if not rows:
        return {"missing": True}
    target, pred, t, raw = (np.array([r[k] for r in rows]) for k in ("observed", "baseline", "t", "raw"))
    held = rows[0]["held"]
    daily = []
    by_mean = 0.
    for day, pairs in blocks(np.column_stack((pred, target)), t - ORIGIN).items():
        if not len(pairs):
            daily.append(dict(day=day, count=0))
            continue
        x, y = pairs.T
        item = dict(day=day, count=len(x), model=score(x, y))
        if held is not None:
            item["held"] = score(held, y)
        by_mean += len(y) * item["model"]["bias"] ** 2
        daily.append(item)
    flagged = flat_runs(t, raw)
    total = float(np.sum((target-pred)**2))
    out = dict(count=len(rows), model=score(pred, target), model_median=float(np.median(pred)),
               proxy_median=float(np.median(target)), model_mean=float(pred.mean()), proxy_mean=float(target.mean()),
               model_sd=float(pred.std()), proxy_sd=float(target.std()),
               daily_offset_share=by_mean / total if total else None,
               flat_quarters=int(flagged.sum()), lead_days=daily)
    if held is not None:
        out["held"] = score(held, target)
    if flagged.any() and not flagged.all():
        out["without_flat"] = score(pred[~flagged], target[~flagged])
    return out


def run(archive, replay, index, out):
    cfg = tomllib.loads(CONFIG.read_text())
    receipt = json.loads(PRIOR.read_bytes())
    if sha(archive) != SNAPSHOT:
        raise ValueError("archive identity mismatch")
    ids = json.loads(index.read_bytes())
    with np.load(replay) as f:
        clock, values = f["times"], f["channels"]
    baseline = receipt["first_solved"]["ssc"]
    if (values.shape != (len(clock), len(ids)) or baseline["digest"] != hashlib.sha256(values.astype("<f4").tobytes()).hexdigest()
            or len(ids) != baseline["channels"] or not np.array_equal(clock, np.arange(baseline["started"], END+1, 900))):
        raise ValueError("wrong model or times")
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    times = {int(t): i for i, t in enumerate(clock)}
    forced = {(s["source"], s["site"]) for s in cfg["sediment"]["water"]}
    direct = [dict(source=src, site=site, parameter=k, unit=u, n=n, used_for_input=(src, site) in forced)
              for src, site, k, u, n in db.execute(
                  """SELECT s.source,s.site,s.parameter,s.unit, COUNT(o.value) FROM series s JOIN obs o
                     ON o.series_id=s.id WHERE (s.parameter LIKE '%sediment%' OR s.parameter='ssc')
                     AND o.t > ? AND o.t <= ? GROUP BY s.id""", (ORIGIN, END))]
    records, sites = [], []
    for spec in cfg["sediment_checks"]:
        if (spec["source"], spec["site"]) in forced:
            raise ValueError("input gauge cannot serve as independent verification")
        meta, rows = station(db, spec, ids, times, values)
        sites.append({**meta, "scores": report(rows)})
        records.extend(rows)
    db.close()
    if not records:
        raise ValueError("no matched readings")
    out.mkdir(exist_ok=True, parents=True)
    pairs = out / "pairs.csv"
    with pairs.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    common = [st["scores"] for st in sites if "held" in st["scores"]]
    result = dict(archive_sha256=SNAPSHOT, channel_ids_sha256=sha(index), config_sha256=sha(CONFIG),
                  replay_digest=baseline["digest"], pairs_sha256=sha(pairs), issue=ORIGIN, end=END,
                  inputs=[list(x) for x in sorted(forced)], direct=direct, sites=sites, matched=len(records),
                  paired_stations=len(common), units="derived suspended concentration in mg/L",
                  aggregate={method: {metric: float(np.mean([r[method][metric] for r in common]))
                                      for metric in ("mae", "rmse", "bias")} for method in ("held", "model")} if common else {})
    (out / "scores.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(result["matched"], result["aggregate"], direct)
    for st in sites:
        s = st["scores"]
        print(st["site"], st["column"], st["matched"], st["last_t"], st["held"], s.get("model"),
              s.get("held"), s.get("model_mean"), s.get("proxy_mean"), s.get("daily_offset_share"))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
