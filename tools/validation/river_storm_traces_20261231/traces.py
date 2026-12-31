"""Evaluate the ensemble beyond the deterministic horizon."""
from collections import Counter, defaultdict
from contextlib import closing
import csv
from datetime import datetime, timezone
from io import BytesIO, TextIOWrapper
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from fdmr_adapters import cnrfc_hefs
from fdmr_runner import contest
from grade import measured, station_table
from pairs import digest
from river_guidance_20261231.verify import save
from river_recession_20261231.recession import LOCK, rollup
from trace_archive import GROUPS, ROOT, issues

METHODS = ("shift_median", "shift_mean", "rejoin")
H = 3600


def published(folder, start, points, audit):
    """Use actual file rosters, without assigning historical years."""
    tag = datetime.fromtimestamp(start-12*H, timezone.utc).strftime("%Y%m%d%H")
    matches = defaultdict(list)
    for group in GROUPS:
        base = folder / f"{tag}_{group}"
        meta = json.loads(base.with_suffix(".json").read_bytes())
        if (meta["group"], meta["issue"], meta["url"]) != (group, tag, ROOT+base.name+"_hefs_csv_hourly.zip"):
            raise ValueError("agency identity changed")
        if "error" in meta:
            audit[base.name] = dict(error=meta["error"])
            continue
        f = base.with_suffix(".zip")
        if not start-12*H <= meta["modified"] <= start or digest(f) != meta["sha256"]:
            raise ValueError("version unavailable by start or changed on disk")
        data = f.read_bytes()
        with ZipFile(BytesIO(data)) as z:
            with z.open(base.name+"_hefs_csv_hourly.csv") as block:
                r = csv.reader(TextIOWrapper(block, encoding="utf-8-sig"))
                sites, kinds = next(r), next(r)
                wanted = points & {k for k, kind in zip(sites, kinds, strict=True) if kind == "QINE"}
        audit[base.name] = dict(modified=meta["modified"], sha256=meta["sha256"], points=sorted(wanted))
        if wanted:
            v = cnrfc_hefs.parse(data, group, tag, wanted)
            assert v.issue == start-12*H
            audit[base.name].update(count=len(v.members), last=v.targets[-1])
            for key in wanted:
                matches[key].append(v)
    return matches


def eligible(matches, point, start, boundary):
    options = matches.get(point, [])
    if len(options) != 1:
        return None, "ambiguous" if options else "absent"
    forecast = options[0]
    hours = min(336, (forecast.targets[-1]-start)//H)
    if hours < boundary + 24:
        return None, "too short"
    limit = 12+hours+1
    if forecast.targets[:limit] != tuple(range(start-12*H, start+(hours+1)*H, H)):
        return None, "missing time"
    data = np.asarray(forecast.flows[point][13:limit], float)
    if data.shape != (hours, len(forecast.members)) or data.shape[1] < 2:
        return None, "missing member"
    if not np.isfinite(data).all() or data.min() < 0:
        return None, "incomplete or negative"
    return data, "eligible"


def bands(x):
    low, high = np.quantile(x, [.1, .9], axis=1)
    return dict(low=low.tolist(), high=high.tolist())


def splice(control, end, raw):
    """Index end-1 is the last deterministic hour. Change only later times."""
    if not (0 < end <= len(raw)-24 and len(raw) <= len(control) == 336):
        raise ValueError("insufficient overlap")
    correction = control[end-1] - raw[end-1]
    late = raw[end:]
    shifted = np.maximum(0., late + correction)
    fade = np.maximum(0., 1.-np.arange(1, 1+len(late))/24.)[:, None]
    blended = np.maximum(0., late + fade*correction)
    variants = (np.median(shifted, axis=1), shifted.mean(axis=1), np.median(blended, axis=1))
    tracks = {}
    for key, z in zip(METHODS, variants, strict=True):
        out = np.r_[control[:end], np.pad(z, (0, 336-len(raw)), mode="edge")]
        assert np.isfinite(out).all() and out.min() >= 0 and np.array_equal(out[:end], control[:end])
        tracks[key] = out.tolist()
    stats = dict(mean=raw.mean(axis=1).tolist(), median=np.median(raw, axis=1).tolist(),
                 native=bands(raw), shifted=bands(shifted))
    return tracks, stats


def forecast(source, folder, output):
    if digest(source) != LOCK:
        raise ValueError("expected the frozen river archive")
    dates = defaultdict(list)
    for line in source.read_text().splitlines():
        r = json.loads(line)
        dates[r["start"]].append(r)
    output.mkdir()
    scores = output/"traces.jsonl"
    coverage, audit = [], {}
    with scores.open("x") as writer:
        for start, rows in sorted(dates.items()):
            matches = published(folder, start, {r["point"] for r in rows}, audit)
            for row in rows:
                case = dict(cohort=row["cohort"], start=start, site=row["site"], point=row["point"])
                if "missing" in row:
                    coverage.append(dict(case, status="no control", hours=0, members=0))
                    continue
                v = row.pop("values")
                n = len(v["cnrfc"])
                x = np.asarray(v["daily"])
                assert np.all(x[n:] == x[n-1])
                tracks = {k:v[k] for k in ("daily", "hold", "change", "join")}
                raw, why = eligible(matches, row["point"], start, n)
                ensemble = None
                if raw is not None:
                    out, ensemble = splice(x, n, raw)
                    tracks.update(out)
                else:
                    tracks.update({name:v["daily"] for name in METHODS})
                coverage.append(dict(case, status=why, hours=len(raw) if raw is not None else 0,
                                     members=raw.shape[1] if raw is not None else 0))
                record = dict(row, tracks=tracks, end=n, ensemble=ensemble, cnrfc=v["cnrfc"])
                writer.write(json.dumps(record, allow_nan=False)+"\n")
    if set(audit) != {tag+"_"+group for tag, group in issues()}:
        raise ValueError("unexpected vintage set")
    counts = Counter(r["status"] for r in coverage)
    save(output/"support.csv", coverage)
    receipt = dict(archive=LOCK, forecasts=digest(scores), coverage=counts, sources=audit)
    (output/"receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(receipt["forecasts"], counts)


def compare(row, measured_flow, groups, intervals):
    ens = row["ensemble"]
    if ens is None:
        return
    end, stop = row["end"], len(ens["mean"])
    cohort, site = row["cohort"], row["site"]
    for block, a, b in (("agency_shared", 0, end), ("agency_late", end, stop)):
        valid = np.isfinite(measured_flow[a:b])
        truth = measured_flow[a:b][valid]
        if not len(truth):
            continue
        methods = {**row["tracks"], "native_mean":ens["mean"], "native_median":ens["median"]}
        if not a:
            methods["deterministic"] = row["cnrfc"]
        for key, x in methods.items():
            groups[cohort, block, site, key].append(np.asarray(x[a:b])[valid]-truth)
        for key in (("native", "shifted") if a else ("native",)):
            j = 0 if key == "shifted" else a
            lo, hi = (np.asarray(ens[key][name][j:j+b-a])[valid] for name in ("low", "high"))
            intervals.append(dict(cohort=cohort, site=site, start=row["start"], block=block, band=key,
                                  pairs=len(truth), inside=int(((truth>=lo) & (truth<=hi)).sum()),
                                  width=float(np.mean(hi-lo))))


def decisions(report, stations, active, cohort):
    data = {(s["block"], s["model"]):s for s in report if s["cohort"] == cohort}
    sites = {(s["site"], s["model"]):s["rmse"] for s in stations
             if s["cohort"] == cohort and s["block"] == "full14"}
    result = {}
    for key in METHODS:
        failed = [block+" "+stat for block in ("beyond", "full14") for stat in ("mae", "rmse")
                  if data[block,key][stat] >= data[block,"daily"][stat]]
        if data["full14",key]["rmse"] >= data["full14","hold"]["rmse"]:
            failed.append("held reading")
        wins = sorted(s for s in active if sites[s,key] < sites[s,"daily"])
        damage = sorted(s for s in active if sites[s,key] > 1.10*sites[s,"daily"])
        if len(wins)*2 <= len(active):
            failed.append("majority")
        if damage:
            failed.append("protection")
        result[key] = dict(fail=failed, better=wins, exposed=sorted(active), worse10=damage)
    return result


def verify(output, dbfile, control):
    path = output/"traces.jsonl"
    assert digest(path) == json.loads((output/"receipt.json").read_bytes())["forecasts"]
    groups, active = defaultdict(list), defaultdict(set)
    cases, intervals = [], []
    with closing(contest._read_only(dbfile.resolve())) as db:
        for line in path.read_text().splitlines():
            row = json.loads(line)
            obs = measured(db, row)
            use = np.isfinite(obs)
            if use.reshape(14, 24).sum(axis=1).min() < 18:
                continue
            c, s = row["cohort"], row["site"]
            stamp = datetime.fromtimestamp(row["start"], timezone.utc)
            season = ("DJF", "MAM", "JJA", "SON")[(stamp.month % 12)//3]
            late = use & (np.arange(336) >= row["end"])
            compare(row, obs, groups, intervals)
            if row["ensemble"] is not None:
                active[c].add(s)
            for key, track in row["tracks"].items():
                error = track - obs
                groups[c, "full14", s, key].append(error[use])
                groups[c, "beyond", s, key].append(error[late])
                groups[c, season, s, key].append(error[late])
                k = np.argmax(np.where(late, abs(error), -1))
                cases.append(dict(cohort=c, site=s, method=key, start=stamp.date().isoformat(),
                                  eligible=row["ensemble"] is not None, pairs=int(late.sum()),
                                  late_rmse=float(np.sqrt(np.mean(error[late]**2))),
                                  worst_hour=int(k+1), error=float(error[k])))
    stations = list(station_table(groups))
    report = list(rollup(stations))
    index = {(s["cohort"], s["block"], s["site"], s["model"]):s for s in stations}
    with control.open() as f:
        controls = [s for s in csv.DictReader(f) if s["block"] in ("full14", "beyond")
                    and s["model"] in ("daily", "hold", "change", "join")]
    for s in controls:
        r = index[s["cohort"], s["block"], s["site"], s["model"]]
        assert r["pairs"] == int(s["pairs"]) and abs(r["rmse"]-float(s["rmse"])) < 1.e-10
    assert len(controls) == 208
    checks = {c:decisions(report, stations, active[c], c) for c in sorted({r["cohort"] for r in report})}
    save(output/"stations.csv", stations)
    save(output/"summary.csv", report)
    save(output/"cases.csv", cases)
    if intervals:
        save(output/"intervals.csv", intervals)
    (output/"checks.json").write_text(json.dumps(checks, indent=2)+"\n")
    print({k:v["fail"] for k,v in checks["monthly"].items()})


if __name__ == "__main__":
    {"seal":forecast, "verify":verify}[sys.argv[1]](*map(Path, sys.argv[2:]))
