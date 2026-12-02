"""Write the validation reports, docs/validation/<region>.md, one per region
(issue #103), from the register of checks (tools/validation/checks.toml), the
published skill of other models (tools/validation/benchmarks.toml), each
check's own results file, and the standard measures (fdmr_plugins.measures).
So a report cannot say anything its checks' files do not.

Live checks (the prediction ledger, each cycle's station checks, the
experiments) are read from a snapshot taken on the model runner
(tools/validation/snapshot.py, committed as tools/validation/snapshots/<region>.json).

Usage:
  python tools/validation_doc.py           write docs/validation/*.md
  python tools/validation_doc.py --check   fail if any is out of date
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python"))

from fdmr_plugins import measures  # noqa: E402

OUT = ROOT / "docs" / "validation"
VAL = ROOT / "tools" / "validation"
CFS = 0.3048 ** 3  # m3/s per cfs

# The model kinds the issue asks to be checked, against the reach kinds that have them.
KINDS = [("river routing", "river-routing"), ("tidal network", "1d-tidal-network"), ("Bay mesh", "2d-field"),
         ("canals", "canal-network"), ("particle spreading", "river-routing"), ("forecasts", None)]

MEASURES = [
    ("n", "pairs compared", ""),
    ("bias", "mean of modelled less observed: positive, the model is too high", ""),
    ("rmse", "root-mean-square error", ""),
    ("crmse", "centred RMS error, the error once each series' mean is taken off (rmse² = bias² + crmse²)", ""),
    ("correlation", "Pearson's r", ""),
    ("nse", "Nash-Sutcliffe efficiency: 1 perfect, 0 no better than the observed mean", "ref:nash1970"),
    ("kge", "Kling-Gupta efficiency, from r, the ratio of spreads and the ratio of means; none where the observed mean is near zero (a tidal flow)", "ref:gupta2009"),
    ("willmott", "Willmott's index of agreement d, 0 to 1", "ref:willmott1981"),
    ("skill", "1 − RMSE / a baseline's RMSE on the same pairs (persistence, the unmodified source model): above 0 beats it", ""),
    ("timing", "the lag of best cross-correlation (positive: the model is late); tidal phase and amplitude by harmonic fit", "ref:pawlowicz2002"),
    ("CF", "central frequency, the share of errors within ±X (NOAA's criterion: at least 90%)", "ref:hess2003"),
]


def linked(s: str) -> str:
    return re.sub(r"\bref:([a-z][a-z0-9_]*)", r"[\1](../references.md#\1)", s)


def rel(path: str) -> str:
    """A repository path as a link from docs/validation/ (plain, if it is not there yet)."""
    return f"[{path}](../../{path})" if (ROOT / path).exists() else f"`{path}` (not yet)"


def cell(v, nd: int = 3) -> str:
    if v is None:
        return "–"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if abs(v) >= 100:
            return f"{v:.0f}"
        return f"{v:.1f}" if abs(v) >= 10 else f"{v:.{nd}f}"
    return str(v).replace("|", "\\|")


def row(cells) -> str:
    return "| " + " | ".join(cells) + " |"


def table(head: list[str], rows: list[list[str]]) -> list[str]:
    return [row(head), row(["---"] * len(head)), *(row(r) for r in rows)]


# ---- Renderers: each check's results, from its own file --------------------------------


def render_dye(check: dict, snap: dict | None) -> list[str]:
    path = ROOT / check["results"]
    if not path.exists():
        return ["No results file yet."]
    res = json.loads(path.read_text(encoding="utf-8"))
    rows, lines = [], []
    for reach, rs in res["reaches"].items():
        meas = rs[0]
        for i, r in enumerate(rs):
            rows.append([reach if i == 0 else "", r["run"], *(cell(r[k]) for k in ("centroid_d", "spread_d", "skew", "peak_d")),
                         cell(r["shape_rmse_per_d"])])
        free, held = rs[1]["shape_rmse_per_d"], rs[2]["shape_rmse_per_d"]
        lines.append(f"- {reach}: with storage the centroid is {rs[2]['centroid_d'] - meas['centroid_d']:+.3f} d from the measured "
                     f"(without, {rs[1]['centroid_d'] - meas['centroid_d']:+.3f} d), the peak {rs[2]['peak_d'] - meas['peak_d']:+.2f} d, "
                     f"and the shape RMSE {100 * (1 - held / free):.0f}% lower.")
    return [f"Run by {res['engine']}.", "",
            *table(["Reach", "Run", "Centroid (d)", "Spread (d)", "Skew", "Peak (d)", "Shape RMSE (1/d)"], rows), "", *lines]


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def render_lag_rule(check: dict, snap: dict | None) -> list[str]:
    lr = _load(ROOT / check["results"])
    rows = []
    for rel_, q, br, reach, ram, sob, sig in lr.LAGS:
        mid = (ram + sob) / 2
        unc = ((abs(ram - sob) / 2) ** 2 + sig ** 2) ** 0.5
        rows.append((br, mid, unc, lr.lag(br, q), lr.at(lr.BETA[br], 2400)))
    out = []
    for name, sel in (("Waal and Lek", lambda r: r[0] != "IJssel"), ("IJssel", lambda r: r[0] == "IJssel"), ("All", lambda r: True)):
        s = [r for r in rows if sel(r)]
        obs = [r[1] for r in s]
        for label, pred in (("no storage", [0.0] * len(s)), ("one beta per branch", [r[4] for r in s]),
                            ("beta(Q) switched by velocity head (adopted)", [r[3] for r in s])):
            st = measures.standard(obs, pred)
            within = sum(abs(p - r[1]) <= r[2] for p, r in zip(pred, s))
            out.append([name, label, cell(st["n"]), cell(st["bias"]), cell(st["rmse"]), cell(st["correlation"]),
                        cell(st["willmott"]), f"{within}/{len(s)}"])
    return ["The measured lag coefficient (the mean of its two flow times) against each predictor.", "",
            *table(["Branches", "Predictor", "n", "Bias", "RMSE", "r", "Willmott d", "Within uncertainty"], out)]


def render_maryland_dye(check: dict, snap: dict | None) -> list[str]:
    res = json.loads((ROOT / check["results"]).read_text(encoding="utf-8"))
    rows, spread = [], []
    for name, s in res["streams"].items():
        for f in s["folds"]:
            h = f["held_out_rel_shape_rmse"]
            rows.append([name, s["dates"][str(f["held_out"])], cell(f["beta"], 1), cell(h["no storage"]), cell(h["fitted beta"])])
        sites = [x for f in s["folds"] for x in f["sites"]["no storage"]]
        ratio = sorted(x["spread_h"][1] / x["spread_h"][0] for x in sites)
        skm, skp = sorted(x["skew"][0] for x in sites), sorted(x["skew"][1] for x in sites)
        spread.append([name, cell(len(sites)), cell(ratio[len(ratio) // 2], 2), f"{cell(ratio[0], 2)} to {cell(ratio[-1], 2)}",
                       cell(skm[len(skm) // 2], 2), cell(skp[len(skp) // 2], 2)])
    laws, by_law = res.get("laws", []), []
    for name, s in res["streams"].items():
        for c, by in s.get("no_storage_by_law", {}).items():
            by_law.append([name, s["dates"][c], *(cell(sum(r["rel_shape_rmse"] for r in by[law]) / len(by[law])) for law in laws)])
    before_after = ([f"No storage, the lateral mixing before and after #145 ({' against '.join(laws)}): relative shape RMSE, "
                     "mean of the release's later sites.", "",
                     *table(["Stream", "Release", *laws], by_law), ""] if by_law else [])
    return [f"Run by {res['engine']}. Relative shape RMSE: the RMSE of the unit-area curve over the measured peak, "
            "mean of the release's later sites.", "", *before_after,
            "Storage, one ratio per stream, with the engine's lateral mixing:", "",
            *table(["Stream", "Held out", "Storage ratio fitted on the other two", "No storage", "With it"], rows), "",
            "Without storage, the predicted cloud against the measured, at every later site:", "",
            *table(["Stream", "Curves", "Spread ratio (median)", "Range", "Skew measured (median)", "Skew predicted"], spread)]


def _snapshot_missing(region: str) -> list[str]:
    return [f"No snapshot committed yet: run `tools/validation/snapshot.py` on the model runner and commit "
            f"`tools/validation/snapshots/{region}.json`."]


def render_lead_days(check: dict, snap: dict | None) -> list[str]:
    if not snap or not snap.get("lead_days"):
        return _snapshot_missing(check["region"])
    groups: dict[tuple, dict] = {}
    for d in snap["lead_days"]:
        groups.setdefault((d["kind"], d["reach"], d["parameter"]), {})[d["lead_day"]] = d
    days = list(range(1, 15))
    sk, rm = [], []
    for (kind, reach, par), by in groups.items():
        sk.append([kind, reach, par, cell(by.get(1, {}).get("model", {}).get("n")),
                   *(cell(by[d]["skill_vs_persistence"], 2) if d in by else "–" for d in days)])
        rm.append([kind, reach, par, *(cell(by[d]["model"]["rmse"], 3) if d in by else "–" for d in days)])
    head = ["Kind", "Reach", "Quantity", "n (day 1)", *(f"d{d}" for d in days)]
    cl = [[kind, reach, par, cell(by.get(1, {}).get("climatology", {}).get("n")),
           *(cell(by[d].get("skill_vs_climatology"), 2) if d in by else "–" for d in days)]
          for (kind, reach, par), by in groups.items() if any("skill_vs_climatology" in v for v in by.values())]
    clim = (["", "Skill against the gauge's climatology (each day of the year's mean over the years before the window, from "
             "the store; `fdmr_runner.ledger.climatology`, #132):", "", *table(head, cl)] if cl else
            ["", "No climatology yet: the store holds less than three years at every check point (#132; the "
             "Bay-Delta's USGS and CDEC gauges are backfilled by `tools/validation/backfill_history.py`)."])
    return [f"Snapshot of {snap['taken']}, the last {snap['window_days']} days "
            f"(cycles kept: {', '.join(f'{k} {v}' for k, v in snap.get('ledger_cycles', {}).items())}). "
            "Day 1 is 0 to 24 hours ahead.", "",
            "Skill against persistence (1 − RMSE / persistence's RMSE, same pairs):", "",
            *table(head, sk), "", "RMSE of the model, in the quantity's stored units:", "",
            *table(["Kind", "Reach", "Quantity", *(f"d{d}" for d in days)], rm), *clim]


def _flat(d: dict, prefix: str = "") -> dict:
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out |= _flat(v, f"{prefix}{k}.")
        elif isinstance(v, (int, float, str)) and not isinstance(v, bool):
            out[prefix + k] = v
    return out


def _generic(items: list[dict], key_first=("name", "station", "site")) -> list[str]:
    flats = [_flat(i) for i in items if isinstance(i, dict)]
    if not flats:
        return []
    cols = [k for k in key_first if any(k in f for f in flats)][:1]
    nums = []
    for f in flats:
        for k, v in f.items():
            if isinstance(v, (int, float)) and k not in nums:
                nums.append(k)
    cols += nums[:8]
    return table(cols, [[cell(f.get(c)) for c in cols] for f in flats])


def render_stations(check: dict, snap: dict | None) -> list[str]:
    if not snap or not snap.get("station_checks"):
        return _snapshot_missing(check["region"])
    sc = snap["station_checks"]
    out = [f"The cycle of {snap.get('cycle')}, as it published its checks (differences as each check states them)."]
    for r in sc.get("reaches", []):
        if r["kind"] == "quality_correction":  # each station before the correction, and left out of it
            rows = [[f, site, cell(v.get("misfit")), cell(v.get("left_out")), "yes" if v.get("check_only") else ""]
                    for f, q in r["checks"].items() if isinstance(q, dict)
                    for site, v in (q.get("stations") or {}).items() if isinstance(v, dict)]
            if rows:
                out += ["", f"**{r['reach']}, its correction toward stations, each station left out in turn** "
                        "(measured less modelled; `left out`: the miss when the correction is made from the other "
                        "stations alone, a held-out check)", "",
                        *table(["Quantity", "Station", "Before correction", "Left out", "Check only"], rows)]
            continue
        items = r["checks"] if isinstance(r["checks"], list) else [r["checks"]]
        t = _generic(items)
        if t:
            out += ["", f"**{r['reach']}, `{r['kind']}`**", "", *t]
    st = [{"name": s["name"], "model_reach": s.get("model_reach"), **(c if isinstance(c, dict) else {})}
          for s in sc.get("stations", []) for c in (s["checks"] if isinstance(s["checks"], list) else [s["checks"]])]
    if st:
        out += ["", "**Map stations against the model that covers them** (measured less modelled)", "", *_generic(st)]
    lv = sc.get("level_checks") or []
    if lv:
        out += ["", "**Tidal levels** (each series' own mean taken off; `lag_min`, how late the model's tide runs, "
                "by cross-correlation; `range_ratio`, the model's tidal range over the station's)", "",
                *table(["Station", "Reach", "Steps", "RMS (m)", "Range ratio", "Lag (min)"],
                       [[c["name"], c["model_reach"], cell(c.get("steps")), cell(c.get("rms_m")), cell(c.get("range_ratio")),
                         cell(c.get("lag_min"))] for c in lv])]
    for iso in sc.get("isohalines") or []:
        ch = iso.get("check") or {}
        pairs = [(d["km"], d["model_km"]) for d in ch.get("days", []) if d.get("km") is not None and d.get("model_km") is not None]
        if pairs:
            m = measures.standard([a for a, _ in pairs], [b for _, b in pairs])
            out += ["", f"**The isohaline (X2){': ' + iso['name'] if iso.get('name') else ''}**, the stations' daily "
                    f"crossing against the model's: {m['n']} days, bias {cell(m['bias'])} km (positive: the model's "
                    f"lies further up), RMSE {cell(m['rmse'])} km."]
    return out


def known_misfits(snap: dict | None) -> list[str]:
    """Misfits recorded, not tuned away: each experiment station's `known`, once."""
    seen: dict[str, list[str]] = {}
    for e in (snap or {}).get("experiments", []):
        for s in e.get("stations", []):
            if s.get("known"):
                seen.setdefault(s["known"], [])
                if s["station"] not in seen[s["known"]]:
                    seen[s["known"]].append(s["station"])
    return [f"- **{', '.join(sts)}:** {text}" for text, sts in seen.items()]


def render_experiments(check: dict, snap: dict | None) -> list[str]:
    if not snap or not snap.get("experiments"):
        return _snapshot_missing(check["region"])
    out = []
    for e in snap["experiments"]:
        rows = []
        for s in e["stations"]:
            j = s["scenarios"].get(e["as_built"], {}).get("judged", {})
            m = j.get("measures") or {}
            rows.append([s["station"], s["quantity"], cell(j.get("days")), cell(m.get("bias", j.get("mean_difference"))),
                         cell(m.get("rmse")), cell(j.get("mean_abs_difference")), cell(m.get("correlation")),
                         cell(m.get("nse")), cell(m.get("willmott"))])
        out += ["", f"**{e['title']}**, as built, judged {e['judged'][0]} to {e['judged'][1]} (daily means)", "",
                *table(["Station", "Quantity", "Days", "Bias", "RMSE", "MAE", "r", "NSE", "Willmott d"], rows)]
    return out[1:]


def render_land_drains(check: dict, snap: dict | None) -> list[str]:
    path = ROOT / check["results"]
    if not path.exists():
        return ["No results yet: the experiments' runs that record the drains have not been scored."]
    res = json.loads(path.read_text(encoding="utf-8"))
    keys = ("n", "bias", "rmse", "correlation", "kge", "willmott")
    same, season, suisun = [], [], []
    for law, r in res["laws"].items():
        a, b = r["same_days"].get("all") or {}, r["season"]["all"]
        same.append([law, *(cell(a.get(k)) for k in keys), cell(a.get("observed_mean")), cell(a.get("modelled_mean"))])
        season.append([law, cell(len(r["season"]["islands"])), *(cell(b.get(k)) for k in keys),
                       cell(b.get("observed_mean")), cell(b.get("modelled_mean"))])
        u = r.get("suisun_2018")
        if u:
            sh = u["shares"]
            def pct(m):
                a, b = sh[m]["above_2ppt"], sh[m]["above_9ppt"]
                return "not judged" if a is None else f"{100 * a:.0f}% / {100 * b:.0f}%"

            def yes(v):
                return "–" if v is None else "yes" if v else "no"

            suisun.append([law, *(pct(m) for m in ("Apr", "May", "Jul")), yes(u["within"]["May"]),
                           yes(u["within"]["Apr-Jul"])])
    head = ["Law", "n", "Bias", "RMSE", "r", "KGE", "Willmott d", "Measured mean", "Modelled mean"]
    on = ("on each experiment's judged days (the channels' first months, still filling with salt, left out)"
          if res.get("days") == "judged" else "on every day of the runs")
    out = [f"Scored {res.get('made', '')} on the experiments' as-built runs, {on}. uS/cm.", "",
           *([res["note"], ""] if res.get("note") else []),
           "**Same days** (Mayberry Farms, Sherman Island, 2014-15; Arbor Road, 2022-23): each sample against that day's drain.", "",
           *table(head, same), "",
           "**Season by island** (MWQI, 1985-2004): each island's median in a calendar month against its modelled drain's "
           "mean over that month in the four runs.", "",
           *table(["Law", "Islands", *head[1:]], season)]
    if suisun:
        out += ["", "**Suisun's managed wetlands, 2018**: the share of their area whose drain's monthly mean is above 2 ppt "
                "/ above 9 ppt, against USGS's bounds across 2016-2019 (May: 81-95% / 5-21%; April to July: 64-100% / at "
                "most 42%).", "",
                *table(["Law", "April", "May", "July", "May within", "April-July within"], suisun)]
    return out


def render_notes(check: dict, snap: dict | None) -> list[str]:
    return [f"Results kept as prose in {rel(check['results'])}; not yet in the standard measures."]


def _scored(s: dict | None) -> list[str]:
    s = s or {}
    return [cell(s.get(k)) for k in ("n", "bias", "rmse", "correlation", "willmott")]


def render_fishing_history(check: dict, snap: dict | None) -> list[str]:
    """The fishing rules against the surveys' history (tools/validation/fish_history/rules_check.py).
    Observed: the history, relative to its best month or band; modelled: the rule, likewise."""
    path = ROOT / check["results"]
    if not path.exists():
        return ["No results file yet."]
    res = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for key, r in res["species"].items():
        if r.get("not_tested"):
            rows.append([r["name"], "not tested", r["not_tested"], *["–"] * 5])
            continue
        p = r.get("presence", {})
        for k, what in (("fo", "presence by month, all sizes"), ("fo_adult_size", "presence by month, adult-size")):
            q = p.get(k)
            if q:
                rows.append([r["name"], what, f"{q.get('samples_with_catch', 0)} samples with it" + (": too few" if q.get("too_few") else ""),
                             *_scored(q.get("against_rule"))])
        sv = r.get("salvage")
        if sv:
            rows.append([r["name"], "met at the export facilities by month, all sizes",
                         f"{sv['samples_with_catch']} of {sv['samples']} counts, {sv['years'][0]}-{sv['years'][1]}; met in "
                         f"{len(sv['months_met'])} months" + (": too few" if sv.get("too_few") else ""), *_scored(sv.get("against_rule"))])
        for which in ("salinity_bands", "temperature_bands"):
            for stage, b in r.get(which, {}).items():
                for g, gg in b["groups"].items():
                    rows.append([r["name"], f"{which.split('_')[0]} bands, {stage}, {g}",
                                 f"{gg['samples_with_catch']} samples with it" + (": too few" if gg.get("too_few") else ""),
                                 *_scored(gg.get("against_rule"))])
        for stage, g in r.get("ranges", {}).items():
            rows.append([r["name"], f"flagged ranges, {stage}", f"{cell(g['fish'])} fish: {cell(g['share_of_fish_inside'])} inside "
                         f"(samples: {cell(g['share_of_samples_inside'])})", *["–"] * 5])
        if r.get("caught_temperature"):
            c = r["caught_temperature"]
            rows.append([r["name"], "caught temperatures", f"{cell(c['fish'])} fish, {cell(c['share_of_fish_outside'])} outside "
                         f"{c['range'][0]}-{c['range'][1]} °C", *["–"] * 5])
    out = [f"Made {res['made']} by `{res['by']}` from {', '.join(linked(fish_ref(s)) for s in res['sources'])}. "
           "Observed: the history, each month or band relative to its best; modelled: the rule, likewise "
           "(the season factor, 1 in a rule month, the band's score).", "",
           *table(["Species", "Comparison", "Data", "n", "Bias", "RMSE", "r", "Willmott d"], rows), ""]
    for w in res.get("withheld", []):
        out.append(f"- **Withheld:** what is made from {linked(fish_ref(w['source']))} ({w['terms']}): kept outside the repository.")
    if res.get("findings"):
        out += ["", "Where a rule and the history disagree:", ""]
        out += [f"- {f['species'].replace('_', ' ')}, {f['check']}: {f['text']}." for f in res["findings"]]
    return out


def fish_ref(source: str) -> str:
    return {"ltmrdata-github": "ref:ltmrdata", "cdfw-cvas": "ref:cdfw_cvas", "cdfw-bay-study": "ref:cdfw_baystudy",
            "swg21-foodwebs-baystudy": "ref:swg21_foodwebs", "ceden-tissue": "ref:ceden_tissue"}.get(source, source)


def render_survey_wq(check: dict, snap: dict | None) -> list[str]:
    """The model's temperature and salinity at the surveys' samples (tools/validation/survey_wq/compare.py)."""
    path = ROOT / check["results"]
    if not path.exists():
        return ["Not yet run on the runner: the observation side is built (`observations.py`); the comparison runs where "
                "the published cycles and hindcasts are kept, and against the Delta's historical run on DWR's historical "
                "inputs, 2015-2024 (`historical.py`; its README gives the commands)."]
    res = json.loads(path.read_text(encoding="utf-8"))
    rows = [[r["kind"], r["quantity"], f"{r['position']} ({r['model_layer']})", r["reach"], *_scored(r), cell(r.get("r2"))]
            for r in res.get("by_reach", [])]
    out = [f"Made {res['made']}: {res['readings']} readings in the {res['cycles']} cycles' period "
           f"({' to '.join(res['cycles_period'] or ['none'])}), {res['pairs']} pairs. Modelled less observed, °C and psu. "
           "\"historical\" is the Delta run on DWR's historical inputs (tools/validation/survey_wq/historical.py). "
           f"The benchmark: MacWilliams et al. 2016 ({linked('ref:macwilliams2016')}), a 3-D model's surface salinity against "
           "5,542 survey readings over 35 years.", ""]
    if rows:
        out += table(["Cycle", "Quantity", "Position", "Reach", "n", "Bias", "RMSE", "r", "Willmott d", "r²"], rows)
    else:
        out.append("No reading falls in the model's history yet.")
    return out


def _med(xs) -> float | None:
    v = sorted(x for x in xs if isinstance(x, (int, float)))
    return None if not v else (v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2)


def render_long_reruns(check: dict, snap: dict | None) -> list[str]:
    """DSM2 on DWR's historical inputs, years at a time (tools/validation/long_reruns, #132)."""
    path = ROOT / check["results"]
    if not path.exists():
        return ["Not yet run on the runner: the plan (`plan.toml`: water years 2015 to 2024, every class in both valleys, "
                "three floods and two droughts) and the tools are built; the commands are in the tool's README."]
    res = json.loads(path.read_text(encoding="utf-8"))
    units = res.get("units", {})
    out = [f"Made {res['made']}. DSM2's HYDRO and QUAL on DWR's historical inputs, each water year from 120 days before it "
           "(QUAL starts at EC 0); every 15 minutes, modelled less observed. Filtered: Godin's filter of both. Stage: each "
           "series' own mean off (the gauges' datums differ). `Clim. skill`: the daily means' skill against the gauge's own "
           "climatology (the other years' mean for the day, the scored year left out); above 0 beats it. `Lag` and `M2 phase`: "
           "negative when the model's tide comes early. Bias over the mean is not given for stage, whose mean is taken off. "
           f"Water-year classes from DWR's indices ({linked('ref:dwr_wsihist')}), Sacramento then San Joaquin.", ""]
    out += table(["Water year", "Class", "Scored", "Inputs", "Spin-up (d)", "Run (min)"],
                 [[c["chunk"], c["class"], f"{c['from']} to {c['to']}", c["inputs"], cell(c["spin_up_days"]),
                   cell(c["total_s"] / 60)] for c in res["chunks"]])
    if res.get("not_run"):
        out += ["", "Not run: " + "; ".join(f"{c['chunk']} ({c['class']}), {c['why']}" for c in res["not_run"]) + "."]
    if res.get("note"):
        out += ["", res["note"]]
    for q in ("flow", "stage", "ec"):
        rows = [[p["station"], cell(p["years"]), cell(p["raw"]["n"]), cell(p["raw"]["bias"]), cell(p["raw"]["rmse"]),
                 cell(p["raw"]["willmott"]), cell(p["filtered"]["bias"]), cell(p["filtered"]["rmse"]), cell(p["filtered"]["nse"]),
                 cell(p["filtered"]["willmott"]), cell(p["timing_min_median"]), cell(p["m2_amplitude_ratio_median"]),
                 cell(p["m2_phase_error_min_median"]), cell(p["skill_vs_climatology_median"])]
                for p in res["pooled"] if p["quantity"] == q]
        if rows:
            out += ["", f"**{q.upper() if q == 'ec' else q.capitalize()}** ({units.get(q, '')}), every year's pairs together; "
                    "timing, M2 and climatology skill the median of the years:", "",
                    *table(["Station", "Years", "n", "Bias", "RMSE", "Willmott d", "Filtered bias", "Filtered RMSE", "Filtered NSE",
                            "Filtered Willmott d", "Lag (min)", "M2 amp. ratio", "M2 phase (min)", "Clim. skill"], rows)]
    if res.get("by_class"):
        out += ["", "**By water-year class** (Sacramento index), the median over the stations' years:", "",
                *table(["Quantity", "Class", "Years", "Station-years", "Willmott d", "Filtered NSE", "Filtered Willmott d",
                        "Filtered bias / mean", "M2 amp. ratio", "Clim. skill"],
                       [[b["quantity"], b["class"], ", ".join(b["years"]), cell(b["station_years"]), cell(b["raw_willmott_median"]),
                         cell(b["filtered_nse_median"]), cell(b["filtered_willmott_median"]), cell(b["filtered_bias_over_mean_median"]),
                         cell(b["m2_amplitude_ratio_median"]), cell(b["skill_vs_climatology_median"])] for b in res["by_class"]])]
    ev: dict[tuple, list] = {}
    for e in res.get("events", []):
        ev.setdefault((e["event"], e["kind"], e["quantity"]), []).append(e)
    if ev:
        out += ["", "**Floods and droughts**, each on its own days, the median over the stations:", "",
                *table(["Event", "Kind", "Quantity", "Stations", "Willmott d", "Filtered NSE", "Filtered Willmott d", "Filtered bias / mean"],
                       [[k[0], k[1], k[2], cell(len(es)), cell(_med([e["raw"]["willmott"] for e in es])),
                         cell(_med([e["filtered"]["nse"] for e in es])), cell(_med([e["filtered"]["willmott"] for e in es])),
                         cell(_med([e["filtered"]["bias"] / abs(e["filtered"]["observed_mean"]) for e in es
                                    if k[2] != "stage" and e["filtered"].get("bias") is not None and e["filtered"].get("observed_mean")]))]
                        for k, es in ev.items()])]
    return out


def render_tables(check: dict, snap: dict | None) -> list[str]:
    """A check's printed tables, as tools/validation/results_file.py read them into its results.json."""
    path = ROOT / check["results"]
    if not path.exists():
        return ["No results file yet."]
    res = json.loads(path.read_text(encoding="utf-8"))
    out = [f"The tables of {rel(res['from'])}, as its check printed them (`tools/validation/results_file.py`)."
           + (f" {res['note']}" if res.get("note") else "")]
    for t in res["tables"]:
        out += ["", f"**{t['title']}**", "", row(t["head"]), row(["---"] * len(t["head"])), *(row(r) for r in t["rows"])]
    return out


def render_shadow(check: dict, snap: dict | None) -> list[str]:
    """Our own solver beside DSM2's HYDRO, each recorded cycle's shadow.json (tools/validation/solver/shadow_record.py)."""
    path = ROOT / check["results"]
    if not path.exists():
        return ["No cycle recorded yet."]
    cycles = json.loads(path.read_text(encoding="utf-8"))["cycles"]
    ran = [c for c in cycles if c.get("ok")]
    out = [f"{len(cycles)} cycle(s) recorded, {len(ran)} ran" + (f": {', '.join(c['run'] for c in cycles)}." if cycles else ".")]
    if not ran:
        return out + [f"- {c['run']}: {c.get('error', 'did not run')}" for c in cycles]
    c = ran[-1]
    w, ov = c["window"], c["overall"]
    lv, fl = ov["level_rms_m"], ov["flow_rms_over_tidal_spread"]
    out += ["", f"The newest, {c['run']}: our solver from {w['start']} to {w['end']} ({w['days']} days, {w['step_s']} s steps), "
            f"from HYDRO's state at the start, DWR's gates on DWR's rules, then DWR's QUAL on its flows. Model against model, "
            f"ours less HYDRO's. At all {ov['channel_ends']} channel ends: the level's RMS difference median {cell(lv['median'], 4)} m "
            f"(largest {cell(lv['max'], 4)} m, channel {lv['max_channel']}); the flow's, over HYDRO's tidal spread there, median "
            f"{cell(fl['median'], 4)} (largest {cell(fl['max'], 4)}, channel {fl['max_channel']}).", "",
            *table(["Check", "At", "Kind", "Unit", "Values", "HYDRO mean", "Ours mean", "Bias", "RMS difference", "Net difference"],
                   [[k["name"], k["at"], k["kind"], k.get("unit", ""), cell(k.get("values")), cell(k.get("hydro_mean")),
                     cell(k.get("ours_mean")), cell(k.get("mean_difference")), cell(k.get("rms_difference")),
                     cell(k.get("net_difference"))] if "error" not in k else [k["name"], k.get("at", ""), k["kind"], "", "", "", "", "",
                                                                             f"not made: {k['error']}", ""]
                    for k in c["checks"]])]
    if len(ran) > 1:
        by: dict[str, list] = {}
        for cy in ran:
            for k in cy["checks"]:
                if k.get("rms_difference") is not None:
                    by.setdefault(f"{k['name']} ({k['kind']})", []).append(k["rms_difference"])
        out += ["", f"The RMS difference over the {len(ran)} cycles that ran:", "",
                *table(["Check", "Cycles", "Median", "Largest"], [[n, cell(len(v)), cell(_med(v)), cell(max(v))] for n, v in by.items()])]
    return out


RENDER = {"long_reruns": render_long_reruns, "tables": render_tables, "shadow": render_shadow, "dye": render_dye, "maryland_dye": render_maryland_dye, "lag_rule": render_lag_rule, "lead_days": render_lead_days, "stations": render_stations,
          "experiments": render_experiments, "land_drains": render_land_drains, "notes": render_notes,
          "fishing_history": render_fishing_history, "survey_wq": render_survey_wq}


# ---- The report --------------------------------------------------------------------------


def stat_text(stats: dict) -> str:
    parts = []
    for k, v in stats.items():
        s = f"{k.replace('_', ' ')} {cell(float(v))}"
        if "_cfs" in k:
            s += f" ({cell(float(v) * CFS)} m³/s)"
        parts.append(s)
    return "; ".join(parts)


def build(region: str, checks: list[dict], benches: list[dict]) -> str:
    rp = ROOT / "regions" / region / "region.toml"
    # A region with no folder is a set of validation rivers: data that test the engine where no map is published.
    rt = tomllib.loads(rp.read_text(encoding="utf-8")) if rp.exists() else {"name": "Validation rivers (no published map)"}
    rkinds = {r.get("kind") for r in rt.get("reaches", [])}
    sp = VAL / "snapshots" / f"{region}.json"
    snap = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else None
    mine = [c for c in checks if c["region"] == region]
    out = [f"# Validation: {rt.get('name', region)}", "",
           "Every check of this region's models against measurements: what it tests, the data, whether those data",
           "were held out from fitting, the period, how to run it, and its numbers in the standard measures.",
           "Generated by `tools/validation_doc.py` from `tools/validation/checks.toml`, `tools/validation/benchmarks.toml`",
           "and each check's results file (issue #103). Do not edit by hand.", "",
           "## The standard measures", "",
           "One set for every check, from `fdmr_plugins.measures`. The error is modelled less observed. Tidally",
           "filtered (Godin's filter, [godin1972](../references.md#godin1972)) and raw are reported apart.", "",
           *table(["Measure", "What it is", "Source"], [[f"`{n}`", w, linked(s)] for n, w, s in MEASURES]), "",
           "## The checks", "",
           *table(["Check", "Model kind", "Quantity", "Held out", "Period", "Results"],
                  [[f"[{c['id']}](#{c['id']})", c["kind"], c["quantity"], linked(c["held_out"]), c["period"],
                    rel(c["results"])] for c in mine]), ""]
    covered = " ".join(c["kind"] for c in mine)
    gaps = [k for k, rk in KINDS if (rk is None or rk in rkinds) and k not in covered] if rp.exists() else []
    if gaps:
        out += ["**No check yet** for: " + ", ".join(gaps) + ".", ""]
    for c in mine:
        out += [f"### {c['id']}", "",
                f"- **Tests:** {c['kind']}: {c['quantity']}.",
                f"- **Data:** {linked(c['data'])}.",
                f"- **Held out:** {linked(c['held_out'])}.",
                f"- **Period:** {c['period']}.",
                f"- **Run:** {c['run']}.",
                f"- **Results:** {rel(c['results'])}.", "",
                *RENDER[c["render"]](c, snap), ""]
    km = known_misfits(snap)
    if km:
        out += ["## Misfits recorded, not tuned away", "",
                "Each with what is known of its cause and what was ruled out, from the experiments' own records "
                "(`regions/<id>/experiments.toml`, `known`).", "", *km, ""]
    bs = [b for b in benches if b["region"] in (region, "all")]
    if bs:
        out += ["## Published skill to compare with", "",
                "Other models' skill as their makers published it, so ours can be judged beside what the field accepts.",
                "Units as published.", "",
                *table(["Model", "Quantity", "Station", "Series", "Published", "Source"],
                       [[b["model"], b["quantity"], b["station"], "filtered" if b["filtered"] else "raw",
                         stat_text(b["stats"]) + (f". {b['note']}" if b.get("note") else ""), linked(b["source"])] for b in bs]), ""]
    return "\n".join(out).rstrip() + "\n"


def main() -> int:
    checks = tomllib.loads((VAL / "checks.toml").read_text(encoding="utf-8"))["check"]
    benches = tomllib.loads((VAL / "benchmarks.toml").read_text(encoding="utf-8"))["benchmark"]
    regions = sorted({c["region"] for c in checks})
    want = {OUT / f"{r}.md": build(r, checks, benches) for r in regions}
    if "--check" in sys.argv:
        bad = [p for p, t in want.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        bad += [p for p in OUT.glob("*.md") if p not in want]
        for p in bad:
            print(f"{p.relative_to(ROOT).as_posix()} is out of date: run python tools/validation_doc.py")
        sys.path.insert(0, str(VAL))
        import results_file

        for c in checks:  # a results.json read from a check's printed tables, older than they are
            if c["render"] == "tables" and (ROOT / c["results"]).exists():
                why = results_file.stale(ROOT / c["results"])
                if why:
                    print(f"{c['results']}: {why}")
                    bad.append(ROOT / c["results"])
        print(f"validation reports: {len(want)} regions, {len(checks)} checks: {'FAILED' if bad else 'ok'}")
        return 1 if bad else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for p, t in want.items():
        p.write_text(t, encoding="utf-8", newline="\n")
        print(f"wrote {p.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
