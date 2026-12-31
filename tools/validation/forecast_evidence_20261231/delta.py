"""Rolling comparison on the Delta overlap of the published forecast archive."""
import argparse
import csv
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
from statistics import median

from fdmr_runner import contest, ledger

AREA = "sf-bay-delta"
PARAMETERS = {
    "discharge": ("River flow · Delta", "Flow", "m³/s"),
    "salinity": ("Salinity", "Salinity", "PSU"),
    "specific_conductance": ("Conductivity", "Conductivity", "µS/cm"),
}


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def collect(store, regions, end):
    """Reuse the frozen complete-fortnight matcher with an explicit verification time."""
    path = Path(__file__).resolve().parent.parent / "forecast_horizons" / "score.py"
    spec = importlib.util.spec_from_file_location("horizons", path)
    horizons = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(horizons)
    horizons.END = end
    horizons.START = end - 30 * horizons.DAY
    horizons.REGIONS = (AREA,)
    result = horizons.run(store, regions)
    return [r for r in result["complete"][AREA] if r[2] == "delta" and r[5] in PARAMETERS]


def metadata(db, rows):
    """Fail closed when the archived comparison lacks matching publication and source clocks."""
    names = {(s, i): n or i for s, i, n in db.execute(
        "SELECT source,site,name FROM points WHERE reach='delta' ORDER BY id")}
    issues = {a[0] for r in rows if r[1] == "DSM2" for a in r[15]}
    for issue in issues:
        releases = {}
        for kind, made, pub in db.execute(
                "SELECT kind,made,published FROM cycles JOIN publication_receipts USING(cycle,kind) "
                "WHERE cycle=? AND kind IN ('live','live:ours')", (issue,)):
            detail = ledger._made(made)
            expected = "ours" if kind == "live:ours" else "dsm2"
            if not detail or detail.get("version") != expected:
                raise ValueError("Unidentified model variant")
            delta = next(r for r in detail["reaches"] if r["id"] == "delta")
            releases[kind] = pub, delta["now"], delta["flow_source"].split()[-1]
        if len(releases) != 2 or releases["live"] != releases["live:ours"] or not all(releases["live"]):
            raise ValueError(f"Cannot establish common reference for {utc(issue)}")
    return names


def stats(rows):
    out = dict(pairs=sum(r[8] for r in rows), observed_site_times=sum(r[9] for r in rows),
               min_starts=min(r[10] for r in rows), max_starts=max(r[10] for r in rows),
               sturgeon_rmse=median(r[11] for r in rows))
    if rows[0][1] != "model":
        ours = out["sturgeon_rmse"]
        other = median(r[12] for r in rows)
        out.update(comparator_rmse=other, gap=ours - other,
                   gap_percent=100 * (ours - other) / other if other else None,
                   wins=sum(r[11] < r[12] for r in rows), ties=sum(r[11] == r[12] for r in rows),
                   losses=sum(r[11] > r[12] for r in rows))
    return out


def prepare(rows, names, end):
    cards, daily, stations = [], [], []
    for param, (label, quantity, unit) in PARAMETERS.items():
        selected = [r for r in rows if r[5] == param]
        by_key = {(r[0], r[1], r[3], r[4]): r for r in selected}
        if len(by_key) != len(selected):
            raise ValueError("Ambiguous physical series")
        # The chart represents the area where every comparison has coverage.
        # The separate station report retains the wider, unpaired forecast population.
        populations = [{(r[3], r[4]) for r in selected if r[1] == test} for test in ("DSM2", "hold")]
        # Persistence has its own data requirements. Missing snapshots cannot
        # disqualify a matched forecast from the head-to-head comparison.
        sites = sorted(populations[0])
        if len({s for _, s in sites}) != len(sites):
            raise ValueError(f"Ambiguous physical sites for {param}")
        if not sites:
            cards.append(dict(parameter=param, label=label, unit=unit, complete=False,
                              unavailable="no-complete-matches", days=[], sites={}, names={}, dates=[]))
            continue
        for test, population in zip(("DSM2", "hold"), populations):
            if any((day, test, p, s) not in by_key for p, s in population for day in range(1, 15)):
                raise ValueError(f"Incomplete {test} series for {param}")
        dates = sorted({utc(a[0])[:10] for r in selected if r[1] == "DSM2" for a in r[15]})
        card = dict(parameter=param, label=label, unit=unit, complete=True,
                    days=[], dates=dates, sites={s: [] for _, s in sites},
                    names={s: names[p, s] for p, s in sites})
        for day in range(1, 15):
            info = dict(quantity=quantity, unit=unit, day=day, hours_after_exclusive=24*(day-1),
                        through_hour_inclusive=24*day)
            paired = [by_key[day, "DSM2", p, s] for p, s in sites]
            base = stats(paired)
            summary = dict(**info, stations=len(sites), **{k: base[k] for k in (
                "pairs", "observed_site_times", "min_starts", "max_starts", "sturgeon_rmse")})
            point = dict(error=base["sturgeon_rmse"], stations=len(sites), pairs=base["pairs"],
                         targets=base["observed_site_times"], minDates=base["min_starts"], maxDates=base["max_starts"])
            for test in ("DSM2", "hold"):
                available = [by_key[day, test, p, s] for p, s in sites if (day, test, p, s) in by_key]
                if not available:
                    point[test] = None
                    continue
                values = stats(available)
                summary.update({test + "_" + k: v for k, v in values.items()})
                point[test] = dict(ours=values["sturgeon_rmse"], theirs=values["comparator_rmse"],
                                   wins=values["wins"], ties=values["ties"], stations=len(available))
            daily.append(summary)
            card["days"].append(point)
            for provider, site in sites:
                row = by_key[day, "DSM2", provider, site]
                card["sites"][site].append([row[8], row[11], row[13], row[14], row[12]])
                output = dict(**info, source=provider, site_id=site, station=names[provider, site],
                              sturgeon_rmse=row[11], signed_error_p10=row[13], signed_error_p90=row[14])
                for test in ("DSM2", "hold"):
                    r = by_key.get((day, test, provider, site))
                    if r is None:
                        continue
                    values = stats([r])
                    prefix = test + "_"
                    for k in ("pairs", "observed_site_times", "sturgeon_rmse", "comparator_rmse", "gap", "gap_percent"):
                        output[prefix + k] = values[k]
                    output[prefix + "result"] = "win" if values["wins"] else "tie" if values["ties"] else "loss"
                    output[prefix + "starts"] = r[10]
                    output[prefix + "issues_utc"] = " | ".join(utc(a[0]) for a in r[15])
                stations.append(output)
        cards.append(card)
    return dict(cutoff=end, regions={AREA: cards}), daily, stations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("regions", type=Path)
    parser.add_argument("output", type=Path, help="Empty destination for this snapshot")
    parser.add_argument("--as-of", required=True, help="Completed UTC half day, e.g. 2026-12-31T00:00:00Z")
    args = parser.parse_args()
    clock = datetime.strptime(args.as_of, "%Y-%m-%dT%H:00:00Z").replace(tzinfo=timezone.utc)
    if clock.hour not in (0, 12) or clock > datetime.now(timezone.utc):
        parser.error("use a completed UTC half day")
    end = int(clock.timestamp())
    rows = collect(args.store, args.regions, end)
    db = contest._read_only(args.store / "ledger" / (AREA + ".sqlite"))
    try:
        names = metadata(db, rows)
    finally:
        db.close()
    data, daily, stations = prepare(rows, names, end)
    args.output.mkdir(exist_ok=True)
    if any(args.output.iterdir()):
        raise ValueError("choose an empty destination for this snapshot")
    for filename, table in (("daily.csv", daily), ("stations.csv", stations)):
        with (args.output / filename).open("x", encoding="utf-8-sig", newline="") as f:
            # Only missing baselines produce blank cells. Even an empty
            # report has an explicit header, never an invented zero.
            fields = list(dict.fromkeys(k for row in table for k in row))
            writer = csv.DictWriter(f, fields or ["quantity", "unit", "day"], lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    with (args.output / "sturgeon-dsm2.json").open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    main()
