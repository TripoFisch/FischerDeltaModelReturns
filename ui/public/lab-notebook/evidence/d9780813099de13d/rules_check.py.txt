"""The fishing forecast's rules (regions/sf-bay-delta/fishing.toml) against
the surveys' and anglers' history (#183, #147). Records and scores; changes
no rule itself. Some rules' months and ranges are read from these surveys
since #190 (the owner's decision, 1 Dec 2026), so for those the check shows
that the rule follows the record, not an independent test.

For each species of the rules:

1. Presence by month and reach, from the surveys' samples (LTMRdata's ten
   surveys, ref:ltmrdata, but salvage, which is not a place's catch): the
   share of samples that caught the species (frequency of occurrence), all
   sizes and adult-size apart (fish.LIFE_STAGE_MM), against the rule's months
   (`months`), or, for a season given month by month (`monthly_catch_percent`,
   `monthly_season`), against each open month's factor relative to the
   largest (closed months left out: they are the regulations', not the fish's).
   Apart, the export facilities' salvage (LTMRdata's, daily since 1993): the
   months each species is met in the south Delta's water, against a protected
   species' flagged months.
2. Anglers' catch by month, from the Central Valley Angler Survey
   (ref:cdfw_cvas, 2009-2016): catch (kept and released) per angler-hour and
   each month's share of the catch, summed over the years and the sections
   in the rule's reaches, against the rule's season factor
   (fdmr_plugins.biology.fishing.season_of). A month or section without effort is
   missing, not zero. Closed months (the rule's `closed_months`) are left out
   of the comparison: the survey's years had other seasons.
3. The water where each species is caught, from each sample's own temperature
   and salinity: catch per sample in each of the rule's bands, relative to
   the best band, against the band's score relative to the best score, over
   all months and in the season's main months (a factor at least half the
   largest), which judge the band, since over all months a band also takes
   in the season (warm water is summer's); for a
   protected species, the share of its catch inside the ranges the rule flags
   against the share of samples inside them.

Scored with the standard measures (fdmr_plugins.measures; the observed is
the history, the modelled the rule) and said in words where a rule and the
history disagree: a month outside the rule's months with at least half the
peak month's occurrence; a rule month with under a tenth of it; a month
whose factor, or a band whose relative score, differs from the relative
occurrence or catch by more than 0.3.

Each source's terms decide where its numbers go (fish.SOURCES): those that
may be published go into results.json beside this file; the rest only into
<out>/rules_check_all.json, outside the repository, until the data's owners
agree (then name them with --publish).

usage:  python -I rules_check.py [--out DIR] [--publish cdfw-cvas,...] [--rules OLD.toml --results OUT.json]
reads   <out>/ltmr_samples.csv.gz, ltmr_catch.csv.gz, cvas_monthly.csv.gz (the importers')
writes  results.json here (publishable sources only) and <out>/rules_check_all.json
"""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fish  # noqa: E402

sys.path.insert(0, str(fish.ROOT / "python"))
from fdmr_plugins import measures  # noqa: E402

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"
NOT_A_PLACE = {"Salvage"}  # the export facilities' salvage: fish drawn to the pumps, not a place's catch
PRESENT, ABSENT = 0.5, 0.1  # occurrence, as a share of the peak month's, that disagrees with a rule's months
BAND_GAP = 0.3  # relative catch against relative score
FEW = 30  # fewer samples with the species than this: too few to judge, not scored
# What these data cannot test, by rule: the surveys and the anglers' records do
# not tell Chinook's runs apart, and almost all the surveys' Chinook are
# juveniles, so only the fall run's angler catch (most of the rivers'
# fishery) is compared.
NOT_TESTED = {
    "winter_run_chinook": "the runs are not told apart in these data (the surveys' Chinook are mostly juveniles of every run; the anglers' are mostly fall run)",
    "spring_run_chinook": "the runs are not told apart in these data (the surveys' Chinook are mostly juveniles of every run; the anglers' are mostly fall run)",
}
# Survey presence of all sizes says where juveniles are, which a target's rule
# (adults' months) does not describe: only its adult-size presence counts. So
# too for the bands of the species whose bands are the adults' (white
# sturgeon's come from habitat use at every age to 18, so all sizes count).
ADULTS_ONLY = {"fall_run_chinook", "american_shad", "white_sturgeon", "striped_bass"}
ADULT_BANDS = {"fall_run_chinook", "american_shad", "striped_bass"}
MEASURES = ("n", "bias", "rmse", "correlation", "willmott")


def rules(path: Path | None = None) -> dict:
    cfg = tomllib.loads(Path(path or fish.REGION / "fishing.toml").read_text(encoding="utf-8"))
    return {k: v for k, v in cfg.items() if isinstance(v, dict) and "kind" in v}


FACTORS = ("monthly_catch_percent", "monthly_season")  # a season given month by month, not as months in or out


def season_of(w: dict, month: int) -> float:
    """As fdmr_plugins.biology.fishing.season_of (tested equal): the month's share of
    catch, or its factor, over the largest month's, or 1 in the species'
    months; 0 when closed."""
    if month in w.get("closed_months", []):
        return 0.0
    for key in FACTORS:
        if key in w:
            return w[key][month - 1] / max(w[key])
    return 1.0 if month in w["months"] else 0.0


def season_months(w: dict) -> list[int]:
    """The months the season counts most: a factor at least half the largest."""
    top = max(season_of(w, m) for m in range(1, 13))
    return [m for m in range(1, 13) if top and season_of(w, m) >= 0.5 * top]


def rule_months(w: dict) -> list[int]:
    for key in FACTORS:
        if key in w:
            return [m for m in range(1, 13) if w[key][m - 1] > 0]
    return list(w["months"])


def data_species(rule_key: str) -> str | None:
    return next((k for k, v in fish.SPECIES.items() if rule_key in v["rules"]), None)


def score(o, m) -> dict:
    s = measures.standard(o, m)
    return {k: (round(s[k], 3) if isinstance(s[k], float) else s[k]) for k in MEASURES}


def in_reaches(reach: str, wanted: list[str]) -> bool:
    return any(r in wanted for r in str(reach or "").split("|"))


# ---- 1. Presence by month ---------------------------------------------------------------


def presence(samples, catch, rule: dict, sp: str) -> dict:
    """Frequency of occurrence by calendar month, in the rule's reaches."""
    import pandas as pd

    s = samples[~samples["survey"].isin(NOT_A_PLACE) & samples["reach"].map(lambda r: in_reaches(r, rule["reaches"]))]
    c = catch[(catch["species"] == sp) & catch["sample_id"].isin(s["sample_id"])]
    hit = set(c["sample_id"])
    adult = set(c.loc[c["life_stage"] == "adult-size", "sample_id"])
    month = pd.to_numeric(s["date"].str[5:7], errors="coerce")
    rows = []
    for m in range(1, 13):
        ids = s.loc[month == m, "sample_id"]
        n = len(ids)
        rows.append({"month": m, "samples": n, "with_catch": int(ids.isin(hit).sum()),
                     "with_adult_size": int(ids.isin(adult).sum()),
                     "fo": round(ids.isin(hit).mean(), 5) if n else None,
                     "fo_adult_size": round(ids.isin(adult).mean(), 5) if n else None})
    out = {"reaches": rule["reaches"], "rule_months": rule_months(rule), "samples": int(len(s)),
           "years": [s["date"].min()[:4], s["date"].max()[:4]] if len(s) else None, "months": rows}
    for key, n_key in (("fo", "with_catch"), ("fo_adult_size", "with_adult_size")):
        vals = [r[key] for r in rows]
        peak = max((v for v in vals if v is not None), default=0) or 0
        n_hit = sum(r[n_key] for r in rows)
        if peak <= 0 or n_hit < FEW:
            out[key] = {"peak": peak, "samples_with_catch": n_hit, "too_few": True, "disagree": []}
            continue
        rel = [None if v is None else v / peak for v in vals]
        rm = out["rule_months"]
        absent = 1e-12 if rule["kind"] == "protected" else ABSENT  # a protected species' month is wrong only if it is never met
        dis = []
        if any(k in rule for k in FACTORS):
            # A season month by month: each open month's factor (relative to the
            # largest) against its occurrence; a closed month is the regulations', not the fish's.
            closed = set(rule.get("closed_months", []))
            rule_rel = [None if m in closed else season_of(rule, m) for m in range(1, 13)]
            top = max((v for v in rule_rel if v), default=0) or 1.0
            rule_rel = [None if v is None else v / top for v in rule_rel]
            obs = [None if m in closed else r for m, r in enumerate(rel, start=1)]
            dis = [f"month {m}: occurrence {o:.2f} of the peak, rule {r:.2f}" for m, o, r in zip(range(1, 13), obs, rule_rel)
                   if o is not None and r is not None and abs(o - r) > BAND_GAP]
            against = score(obs, rule_rel)
        else:
            for m, r in enumerate(rel, start=1):
                if r is None:
                    continue
                if m not in rm and r >= PRESENT:
                    dis.append(f"month {m}: outside the rule's months, occurrence {r:.2f} of the peak")
                if m in rm and r < absent:
                    dis.append(f"month {m}: a rule month, occurrence only {r:.2f} of the peak")
            rule_rel = [1.0 if m in rm else 0.0 for m in range(1, 13)]
            against = score(rel, rule_rel)
        inside = [v for m, v in enumerate(vals, start=1) if v is not None and m in rm]
        outside = [v for m, v in enumerate(vals, start=1) if v is not None and m not in rm]
        out[key] = {"peak": round(peak, 5), "samples_with_catch": n_hit, "relative": [None if r is None else round(r, 3) for r in rel],
                    "rule_relative": [None if v is None else round(v, 3) for v in rule_rel],
                    "mean_in_rule_months": round(sum(inside) / len(inside), 5) if inside else None,
                    "mean_outside": round(sum(outside) / len(outside), 5) if outside else None,
                    "against_rule": against, "disagree": dis}
    return out


def salvage(samples, catch, rule: dict, sp: str) -> dict | None:
    """Met at the south Delta's export facilities, by calendar month (all sizes):
    not a place's catch, so apart from presence, but a record of the species in
    the south Delta's water every day since 1993. For a protected species, the
    months it is met in against the months it is flagged in."""
    import pandas as pd

    v = samples[samples["survey"].isin(NOT_A_PLACE)]
    if v.empty:
        return None
    c = catch[(catch["species"] == sp) & catch["sample_id"].isin(v["sample_id"])]
    hit = set(c["sample_id"])
    month = pd.to_numeric(v["date"].str[5:7], errors="coerce")
    rows = []
    for m in range(1, 13):
        ids = v.loc[month == m, "sample_id"]
        rows.append({"month": m, "samples": int(len(ids)), "with_catch": int(ids.isin(hit).sum()),
                     "fo": round(float(ids.isin(hit).mean()), 6) if len(ids) else None})
    n_hit = sum(r["with_catch"] for r in rows)
    peak = max((r["fo"] for r in rows if r["fo"] is not None), default=0) or 0
    rel = [None if r["fo"] is None or not peak else round(r["fo"] / peak, 3) for r in rows]
    out = {"samples": int(len(v)), "years": [v["date"].min()[:4], v["date"].max()[:4]], "samples_with_catch": n_hit,
           "too_few": n_hit < FEW, "months": rows, "relative": rel, "months_met": [r["month"] for r in rows if r["with_catch"]], "disagree": []}
    if rule["kind"] == "protected" and n_hit >= FEW:
        rm = rule_months(rule)
        out["against_rule"] = score(rel, [1.0 if m in rm else 0.0 for m in range(1, 13)])
        out["disagree"] = [f"month {m}: met at the export facilities, not a flagged month" for m in out["months_met"] if m not in rm]
    return out


# ---- 2. Anglers' catch by month ------------------------------------------------------------


def angler(cvas, rule: dict, sp: str) -> dict | None:
    """Catch per angler-hour and share of catch by calendar month, in the rule's reaches."""
    d = cvas[(cvas["species"] == sp) & cvas["reach"].map(lambda r: in_reaches(r, rule["reaches"]))].copy()
    if d.empty:
        return None
    d["value"] = d["value"].astype(float)
    w = d.pivot_table(index=["date", "place"], columns="measure", values="value", aggfunc="sum")
    if "angler_hours" not in w:
        return None
    w = w[w["angler_hours"] > 0]  # no effort: no rate (missing, not zero)
    caught = [c for c in ("kept", "released") if c in w]
    w["catch"] = w[caught].sum(axis=1, min_count=1)
    w = w[w["catch"].notna()]
    w["month"] = [int(i[0][5:7]) for i in w.index]
    g = w.groupby("month")[["catch", "angler_hours"]].sum()
    closed = set(rule.get("closed_months", []))
    rows, cpue, share = [], {}, {}
    total = g["catch"].sum()
    for m in range(1, 13):
        if m in g.index and g.loc[m, "angler_hours"] > 0:
            cpue[m] = g.loc[m, "catch"] / g.loc[m, "angler_hours"]
            share[m] = g.loc[m, "catch"] / total if total else None
        rows.append({"month": m, "angler_hours": round(float(g.loc[m, "angler_hours"]), 1) if m in g.index else None,
                     "catch": round(float(g.loc[m, "catch"]), 1) if m in g.index else None,
                     "catch_per_hour": round(cpue[m], 5) if m in cpue else None,
                     "share_of_catch": round(share[m], 4) if share.get(m) is not None else None,
                     "rule_season": round(season_of(rule, m), 3), "closed_in_rule": m in closed})
    open_months = [m for m in range(1, 13) if m not in closed]
    out = {"reaches": rule["reaches"], "sections": sorted({i[1] for i in w.index}, key=lambda s: float(s) if s.replace(".", "").isdigit() else 99),
           "months_with_effort": sorted(cpue), "by_month": rows}
    for key, vals in (("catch_per_hour", cpue), ("share_of_catch", share)):
        peak = max((vals[m] for m in open_months if vals.get(m) is not None), default=0)
        rel = [vals[m] / peak if peak and vals.get(m) is not None and m in open_months else None for m in range(1, 13)]
        rule_rel = [season_of(rule, m) if m in open_months else None for m in range(1, 13)]
        peak_r = max((v for v in rule_rel if v), default=0)
        rule_rel = [v / peak_r if v is not None and peak_r else v for v in rule_rel]
        if rule["kind"] == "protected":  # months it is met in, against the months it is flagged in
            dis = [f"month {m}: history {o:.2f} of the peak, " + ("a rule month" if r else "outside the rule's months")
                   for m, o, r in zip(range(1, 13), rel, rule_rel)
                   if o is not None and r is not None and ((r and o <= 0) or (not r and o >= PRESENT))]
        else:
            dis = [f"month {m}: history {o:.2f} of the peak, rule {r:.2f}" for m, o, r in zip(range(1, 13), rel, rule_rel)
                   if o is not None and r is not None and abs(o - r) > BAND_GAP]
        out[key] = {"relative": [None if v is None else round(v, 3) for v in rel], "rule_relative": [None if v is None else round(v, 3) for v in rule_rel],
                    "against_rule": score(rel, rule_rel), "disagree": dis}
    # by section and month, for where
    sec = w.groupby(["month"] + [w.index.get_level_values("place")])[["catch", "angler_hours"]].sum()
    out["by_section"] = [{"month": int(m), "section": s, "catch": round(float(r["catch"]), 1),
                          "angler_hours": round(float(r["angler_hours"]), 1),
                          "catch_per_hour": round(float(r["catch"] / r["angler_hours"]), 5)} for (m, s), r in sec.iterrows()]
    return out


# ---- 3. The water where it is caught ------------------------------------------------------


def bands(samples, catch, rule: dict, sp: str, field: str, which: str, stage: str | None) -> dict | None:
    """Catch per sample in each band of `which` (salinity_bands, temperature_bands),
    in and out of the rule's migration months where scores differ."""
    import numpy as np
    import pandas as pd

    if which not in rule:
        return None
    s = samples[~samples["survey"].isin(NOT_A_PLACE) & samples["reach"].map(lambda r: in_reaches(r, rule["reaches"]))]
    s = s[pd.to_numeric(s[field], errors="coerce").notna()].copy()
    c = catch[(catch["species"] == sp) & catch["sample_id"].isin(s["sample_id"])]
    if stage:
        c = c[c["life_stage"] == stage]
    n_by = c.groupby("sample_id")["value"].sum()
    s["catch"] = s["sample_id"].map(n_by).fillna(0.0)
    s["x"] = pd.to_numeric(s[field], errors="coerce")
    s["month"] = pd.to_numeric(s["date"].str[5:7], errors="coerce")
    mig = set(rule.get("migration_months", []))
    has_mig = any("score_in_migration" in b for b in rule[which])
    groups = [("migration months", s["month"].isin(mig)), ("other months", ~s["month"].isin(mig))] if has_mig else [("all months", s["month"].notna())]
    sm = season_months(rule)
    if not has_mig and len(sm) < 12:
        # The bands where they count: a score is the season times the band, so in
        # the season's main months; over all months a band also takes in the season.
        groups.append(("season months", s["month"].isin(sm)))
    out = {"field": field, "stage": stage or "all sizes", "groups": {}}
    for name, sel in groups:
        t = s[sel]
        lo, rows = -np.inf, []
        for b in rule[which]:
            inb = t[(t["x"] >= lo) & (t["x"] < b["below"])]
            sc = b.get("score_in_migration", b["score"]) if name == "migration months" else b["score"]
            rows.append({"from": None if lo == -np.inf else lo, "below": b["below"], "score": sc, "samples": int(len(inb)),
                         "with_catch": int((inb["catch"] > 0).sum()), "fish": round(float(inb["catch"].sum()), 1),
                         "catch_per_sample": round(float(inb["catch"].mean()), 5) if len(inb) else None})
            lo = b["below"]
        peak = max((r["catch_per_sample"] for r in rows if r["catch_per_sample"] is not None and r["samples"] >= 30), default=0)
        speak = max(r["score"] for r in rows)
        for r in rows:
            r["relative_catch"] = round(r["catch_per_sample"] / peak, 3) if peak and r["catch_per_sample"] is not None and r["samples"] >= 30 else None
            r["relative_score"] = round(r["score"] / speak, 3)
        few = int((t["catch"] > 0).sum()) < FEW
        dis = [] if few else [f"{name}, {r['from'] if r['from'] is not None else ''}-{r['below']}: relative catch {r['relative_catch']:.2f}, relative score {r['relative_score']:.2f}"
                              for r in rows if r["relative_catch"] is not None and abs(r["relative_catch"] - r["relative_score"]) > BAND_GAP]
        out["groups"][name] = {"samples": int(len(t)), "fish": round(float(t["catch"].sum()), 1),
                               "samples_with_catch": int((t["catch"] > 0).sum()), "too_few": few, "bands": rows,
                               "against_rule": score([r["relative_catch"] for r in rows], [r["relative_score"] for r in rows]),
                               "disagree": dis}
    return out


def ranges(samples, catch, rule: dict, sp: str, stage: str | None) -> dict | None:
    """A protected species: the share of its catch inside the rule's flagged
    ranges, against the share of samples inside them."""
    import pandas as pd

    lim = {"temperature_c": rule.get("temperature_c"), "salinity_psu": rule.get("salinity_psu")}
    lim = {k: v for k, v in lim.items() if v}
    if not lim:
        return None
    s = samples[~samples["survey"].isin(NOT_A_PLACE) & samples["reach"].map(lambda r: in_reaches(r, rule["reaches"]))].copy()
    for k in lim:
        s = s[pd.to_numeric(s[k], errors="coerce").notna()]
    c = catch[(catch["species"] == sp) & catch["sample_id"].isin(s["sample_id"])]
    if stage:
        c = c[c["life_stage"] == stage]
    s["catch"] = s["sample_id"].map(c.groupby("sample_id")["value"].sum()).fillna(0.0)
    s["month"] = pd.to_numeric(s["date"].str[5:7], errors="coerce")
    inside = pd.Series(True, index=s.index)
    for k, (lo, hi) in lim.items():
        x = pd.to_numeric(s[k], errors="coerce")
        inside &= (x >= lo) & (x <= hi)
    fish_n = float(s["catch"].sum())
    in_months = s["month"].isin(rule.get("months", range(1, 13)))
    beyond = {}
    for k, (lo, hi) in lim.items():
        x = pd.to_numeric(s[k], errors="coerce")
        beyond[f"{k}_below"] = round(float(s.loc[x < lo, "catch"].sum() / fish_n), 4) if fish_n else None
        beyond[f"{k}_above"] = round(float(s.loc[x > hi, "catch"].sum() / fish_n), 4) if fish_n else None
    return {"ranges": lim, "stage": stage or "all sizes", "samples": int(len(s)), "fish": round(fish_n, 1),
            "share_of_fish_beyond": beyond,
            "share_of_samples_inside": round(float(inside.mean()), 4) if len(s) else None,
            "share_of_fish_inside": round(float(s.loc[inside, "catch"].sum() / fish_n), 4) if fish_n else None,
            "share_of_fish_in_rule_months": round(float(s.loc[in_months, "catch"].sum() / fish_n), 4) if fish_n else None}


def caught_range(samples, catch, rule: dict, sp: str) -> dict | None:
    """A target's `caught_temperature_c`: the share of its catch outside it."""
    import pandas as pd

    if "caught_temperature_c" not in rule:
        return None
    lo, hi = rule["caught_temperature_c"]
    s = samples[~samples["survey"].isin(NOT_A_PLACE) & samples["reach"].map(lambda r: in_reaches(r, rule["reaches"]))].copy()
    s["x"] = pd.to_numeric(s["temperature_c"], errors="coerce")
    s = s[s["x"].notna()]
    c = catch[(catch["species"] == sp) & catch["sample_id"].isin(s["sample_id"])]
    s["catch"] = s["sample_id"].map(c.groupby("sample_id")["value"].sum()).fillna(0.0)
    f = s[s["catch"] > 0]
    return {"range": [lo, hi], "fish": round(float(f["catch"].sum()), 1),
            "temperature_of_catch": [round(float(f["x"].min()), 1), round(float(f["x"].max()), 1)] if len(f) else None,
            "share_of_fish_outside": round(float(f.loc[(f["x"] < lo) | (f["x"] > hi), "catch"].sum() / f["catch"].sum()), 4) if len(f) else None}


# ---- Putting it together --------------------------------------------------------------------


def check(out: Path, rules_path: Path | None = None) -> dict:
    import pandas as pd

    rd = lambda n: pd.read_csv(out / n, dtype=str, keep_default_na=False) if (out / n).exists() else None  # noqa: E731
    samples, catch, cvas = rd("ltmr_samples.csv.gz"), rd("ltmr_catch.csv.gz"), rd("cvas_monthly.csv.gz")
    if catch is not None:
        catch["value"] = pd.to_numeric(catch["value"])
    res = {"made": date.today().isoformat(), "by": "tools/validation/fish_history/rules_check.py",
           "rules": "regions/sf-bay-delta/fishing.toml" if rules_path is None else str(rules_path), "thresholds": {"present": PRESENT, "absent": ABSENT, "band_gap": BAND_GAP},
           "sources": {}, "species": {}}
    if samples is not None:
        res["sources"]["ltmrdata-github"] = {"samples": int(len(samples)), "catch_rows": int(len(catch)),
                                             "years": [samples["date"].min()[:4], samples["date"].max()[:4]]}
    if cvas is not None:
        res["sources"]["cdfw-cvas"] = {"rows": int(len(cvas)), "months": [cvas["date"].min(), cvas["date"].max()]}
    for key, rule in rules(rules_path).items():
        sp = data_species(key)
        if sp is None:
            continue
        r: dict = {"name": rule["name"], "kind": rule["kind"], "data_species": sp}
        if key in NOT_TESTED:
            res["species"][key] = {**r, "not_tested": NOT_TESTED[key]}
            continue
        if samples is not None:
            r["presence"] = {"source": "ltmrdata-github", **presence(samples, catch, rule, sp)}
            sv = salvage(samples, catch, rule, sp)
            if sv:
                r["salvage"] = {"source": "ltmrdata-github", **sv}
            for which, field in (("salinity_bands", "salinity_psu"), ("temperature_bands", "temperature_c")):
                for stage in (None, "adult-size"):
                    b = bands(samples, catch, rule, sp, field, which, stage)
                    if b:
                        r.setdefault(which, {})[b["stage"]] = {"source": "ltmrdata-github", **b}
            for stage in (None, "adult-size"):
                g = ranges(samples, catch, rule, sp, stage) if rule["kind"] == "protected" else None
                if g:
                    r.setdefault("ranges", {})[g["stage"]] = {"source": "ltmrdata-github", **g}
            cr = caught_range(samples, catch, rule, sp)
            if cr:
                r["caught_temperature"] = {"source": "ltmrdata-github", **cr}
        if cvas is not None:
            a = angler(cvas, rule, sp)
            if a:
                r["anglers"] = {"source": "cdfw-cvas", **a}
        res["species"][key] = r
    res["findings"] = findings(res)
    return res


def findings(res: dict) -> list[dict]:
    """Each disagreement, in words, with its source."""
    out = []
    for key, r in res["species"].items():
        p = r.get("presence")
        if p:
            for k, what in (("fo", "presence, all sizes"), ("fo_adult_size", "presence, adult-size")):
                if k == "fo" and key in ADULTS_ONLY:
                    continue  # juveniles: not what the rule's months describe
                for d in p.get(k, {}).get("disagree", []):
                    out.append({"species": key, "check": what, "source": p["source"], "text": d})
        for d in r.get("salvage", {}).get("disagree", []):
            out.append({"species": key, "check": "met at the export facilities", "source": r["salvage"]["source"], "text": d})
        for which in ("salinity_bands", "temperature_bands"):
            for stage, b in r.get(which, {}).items():
                if stage == "all sizes" and key in ADULT_BANDS:
                    continue  # mostly juveniles: not what an adults' band describes
                for gname, g in b["groups"].items():
                    if gname == "all months" and "season months" in b["groups"]:
                        continue  # the season's months judge the band; all months mix in the season
                    for d in g["disagree"]:
                        out.append({"species": key, "check": f"{which.split('_')[0]}, {stage}", "source": b["source"], "text": d})
        a = r.get("anglers")
        if a:
            for k in ("catch_per_hour", "share_of_catch"):
                for d in a[k]["disagree"]:
                    out.append({"species": key, "check": f"anglers' {k.replace('_', ' ')}", "source": a["source"], "text": d})
    return out


def publishable(res: dict, allowed: set[str]) -> dict:
    """Only the parts whose source may be published; the rest named as withheld."""
    ok = lambda src: fish.SOURCES.get(src.split(":")[0], {}).get("publish") or src.split(":")[0] in allowed  # noqa: E731
    out = json.loads(json.dumps(res))
    withheld = set()
    for r in out["species"].values():
        for k in list(r):
            v = r[k]
            if isinstance(v, dict) and "source" in v and not ok(v["source"]):
                withheld.add(v["source"])
                del r[k]
    out["findings"] = [f for f in out["findings"] if ok(f["source"])]
    for s in list(out["sources"]):
        if not ok(s):
            withheld.add(s)
            del out["sources"][s]
    out["withheld"] = [{"source": s, "terms": fish.SOURCES[s]["terms"],
                        "why": "its terms do not let what is made from it be published yet: kept outside the repository"}
                       for s in sorted(withheld)]
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out")
    ap.add_argument("--publish", default="", help="sources whose owners have agreed to publication, comma-separated")
    ap.add_argument("--results", default=str(RESULTS))
    ap.add_argument("--rules", help="another fishing.toml to score (such as the rules before a change); default the region's")
    a = ap.parse_args(argv)
    o = fish.out_dir(a.out)
    res = check(o, Path(a.rules) if a.rules else None)
    (o / "rules_check_all.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    pub = publishable(res, {s for s in a.publish.split(",") if s})
    Path(a.results).write_text(json.dumps(pub, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {o / 'rules_check_all.json'} (everything, kept outside the repository) and {a.results} "
          f"(withheld: {', '.join(w['source'] for w in pub['withheld']) or 'nothing'})")
    for f in res["findings"]:
        print(f"- {f['species']}, {f['check']} [{f['source']}]: {f['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
