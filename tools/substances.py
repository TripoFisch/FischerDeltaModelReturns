"""The substance library (#32): check substances/*.toml and write the viewer's
copy, ui/public/substances.json.

substances/substances.toml holds what can be released, each substance with
its sourced properties; substances/banks.toml the bank types a floating
substance can strand on. This tool checks that every number a substance's
processes use carries a source (a `ref:` key; tools/references.py checks the
keys), that every bank type named is described, and works out what the
viewer's worker needs in its units: an oil's refloat half-life from its
shore's removal rate, a sewage's ultimate oxygen demand from its BOD5, each
companion's amount per litre.

Usage:
  python tools/substances.py           write ui/public/substances.json
  python tools/substances.py --check   fail if the library has a problem or the file is out of date

Standard library only.
"""

from __future__ import annotations

import json
import math
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "ui" / "public" / "substances.json"
VERSION = 1
BANK_TYPES = 8  # fdmr_math::fate::BANK_TYPES
PLACE_TYPES = 4  # fdmr_math::fate::PLACE_TYPES
# A part shown on the plume's scale (log10 of mg/L, map.ts): bacteria, a count per m3, as per 100 mL / 10^4.
BACTERIA_DISPLAY = 1e-4 * 1e-4 / 1000


def sourced(v, where: str, problems: list[str]) -> float:
    """A number given as {value, source}; a problem if it has no source."""
    if not isinstance(v, dict) or "value" not in v:
        problems.append(f"{where}: give it as {{ value = ..., source = \"ref:...\" }}")
        return float("nan")
    if not str(v.get("source", "")).startswith("ref:"):
        problems.append(f"{where}: no source")
    return float(v["value"])


def build(root: Path = ROOT) -> tuple[dict, list[str]]:
    problems: list[str] = []
    banks = tomllib.loads((root / "substances" / "banks.toml").read_text(encoding="utf-8"))["bank"]
    place_types = tomllib.loads((root / "substances" / "places.toml").read_text(encoding="utf-8"))["place"]
    lib = tomllib.loads((root / "substances" / "substances.toml").read_text(encoding="utf-8"))
    if len(banks) > BANK_TYPES:
        problems.append(f"{len(banks)} bank types: the engine takes at most {BANK_TYPES}")
    ids = [b["id"] for b in banks]
    if len(set(ids)) != len(ids):
        problems.append("a bank type id is given twice")
    out = {
        "version": VERSION,
        "place_types": [{"id": p["id"], "name": p["name"], "note": p.get("note", "")} for p in place_types],
        "bank_types": [{"id": b["id"], "name": b["name"], "esi": b["esi"], "note": b.get("note", ""),
                        # The bank's Manning's n (#139): with the channel's own, its shear velocity.
                        "manning": sourced(b.get("manning"), f"bank type {b['id']} manning", problems),
                        "source": ["ref:white2026esi"] + ([b["manning"]["source"]] if isinstance(b.get("manning"), dict) else [])}
                       for b in banks],
        "fallback": lib["fallback"],
        "substances": [],
    }
    for s in lib["substance"]:
        sid = s["id"]
        d = {
            "id": sid,
            "name": s["name"],
            "kind": s["kind"],
            "note": s.get("note", ""),
            "amount": s["amount"],
            "floats": bool(s.get("floats", False)),
            "companions": [],
            "shores": {},
            "parts": [],
            "sources": s.get("sources", []),
        }
        for k, sh in s.get("shores", {}).items():
            if k not in ids:
                problems.append(f"{sid}: shore {k!r} is not a bank type (substances/banks.toml)")
            if not str(sh.get("source", "")).startswith("ref:"):
                problems.append(f"{sid}: shore {k}: no source")
            kf = float(sh["removal_per_day"])
            lo, hi = sh.get("range", [kf, kf])
            if not lo <= kf <= hi:
                problems.append(f"{sid}: shore {k}: removal {kf} outside its range {lo}-{hi}")
            d["shores"][k] = {"stick": float(sh["stick"]), "refloat_hours": round(math.log(2) / kf * 24, 3) if kf > 0 else None}
        if len(place_types) > PLACE_TYPES:
            problems.append(f"{len(place_types)} kinds of place: the engine takes at most {PLACE_TYPES}")
        place_ids = [p["id"] for p in place_types]
        if "kd" in s:
            d["kd_l_kg"] = sourced(s["kd"], f"{sid}.kd", problems)
        elif "koc" in s:
            # Sticking to the mud's organic carbon: Kd = Koc foc, foc the region's (places.json).
            d["koc_l_kg"] = sourced(s["koc"], f"{sid}.koc", problems)
        for k, a in s.get("areal", {}).items():
            if k not in place_ids:
                problems.append(f"{sid}: areal {k!r} is not a kind of place (substances/places.toml)")
            d.setdefault("areal", {})[k] = {"k20_m_yr": sourced(a["k20_m_yr"], f"{sid}.areal.{k}.k20_m_yr", problems),
                                            "theta": sourced(a["theta"], f"{sid}.areal.{k}.theta", problems)}
        if r := s.get("risk"):
            d["risk"] = {}
            if t := r.get("tissue"):
                if "chain" in t:
                    # Up the food web (#135): the factor is the product of its links, each sourced
                    # (water to particles, particles to prey, prey to the fish).
                    factor = math.prod(sourced(c, f"{sid}.risk.tissue.chain[{i}]", problems) for i, c in enumerate(t["chain"]))
                    chain = [{"what": c.get("what", ""), "value": float(c["value"])} for c in t["chain"]]
                elif "factor_l_kg" in t:
                    factor, chain = sourced(t["factor_l_kg"], f"{sid}.risk.tissue.factor_l_kg", problems), None
                elif t.get("needs_share"):
                    factor, chain = 1.0, None  # all of it from the region (its places.toml chain)
                else:
                    problems.append(f"{sid}.risk.tissue: no factor, chain or needs_share")
                    factor, chain = float("nan"), None
                d["risk"]["tissue"] = {"factor_l_kg": factor,
                                       # The share of it in the form fish take up is the region's (mercury's methylated share).
                                       "needs_share": bool(t.get("needs_share", False)),
                                       "criterion_mg_kg": sourced(t["criterion_mg_kg"], f"{sid}.risk.tissue.criterion_mg_kg", problems),
                                       "what": t["what"]}
                if chain:
                    d["risk"]["tissue"]["chain"] = chain
                if "ke_per_day" in t:
                    # How fast a fish loses it (#135): its tissue follows the water's steady state at this rate.
                    d["risk"]["tissue"]["ke_per_day"] = sourced(t["ke_per_day"], f"{sid}.risk.tissue.ke_per_day", problems)
                if "water_share" in t:
                    d["risk"]["tissue"]["water_share"] = sourced(t["water_share"], f"{sid}.risk.tissue.water_share", problems)
            if w := r.get("water"):
                d["risk"]["water"] = {"criterion_ug_l": sourced(w["criterion_ug_l"], f"{sid}.risk.water.criterion_ug_l", problems), "what": w["what"]}
        if s["kind"] in ("metal", "pesticide", "nutrient", "pfas"):
            c = s.get("carrier", {})
            br = c.get("breakdown")
            if br and "half_life_days" in br:
                # A half-life at 20 C with no temperature factor given: none applied (theta 1).
                k20, th = math.log(2) / sourced(br["half_life_days"], f"{sid}.carrier.breakdown.half_life_days", problems), 1.0
            elif br:
                k20 = sourced(br["k20_per_day"], f"{sid}.carrier.breakdown.k20_per_day", problems)
                th = sourced(br["theta"], f"{sid}.carrier.breakdown.theta", problems)
            d["carrier"] = {"id": c.get("id", sid), "oxygen": 0.0,
                            **({"breakdown": {"k20_per_day": round(k20, 9), "theta": th}} if br else {})}
            if "mg_l" in c:
                # The amount is a volume of a mixture (a foam concentrate): the carrier's concentration in it.
                d["carrier"]["mg_per_l"] = sourced(c["mg_l"], f"{sid}.carrier.mg_l", problems)
            d["parts"] = [{"id": c.get("id", sid), "name": c.get("name", s["name"]), "unit": "kg", "engine": 0, "display": 1.0}]
            if "kd" in s or "koc" in s:
                d["parts"].append({"id": "dissolved", "name": "Dissolved", "unit": "kg", "engine": 5, "display": 1.0})
            if tr := s.get("transformation"):
                d["transformation"] = {
                    "id": tr["id"],
                    "do_threshold_mg_l": sourced(tr["do_threshold_mg_l"], f"{sid}.transformation.do_threshold_mg_l", problems),
                    "k20_anoxic_per_day": sourced(tr["k20_anoxic_per_day"], f"{sid}.transformation.k20_anoxic_per_day", problems),
                    "k20_oxic_per_day": sourced(tr["k20_oxic_per_day"], f"{sid}.transformation.k20_oxic_per_day", problems),
                    "theta": sourced(tr["theta"], f"{sid}.transformation.theta", problems),
                }
                d["parts"].append({"id": tr["id"], "name": tr["name"], "unit": "kg", "engine": 7, "display": 1.0})
            if s.get("companion"):
                if "mg_l" not in c:
                    problems.append(f"{sid}: companions need the carrier's mg_l")
                companions(s, sid, d, problems)
        elif s["kind"] == "debris":
            # What floats and does not weather (#114): its leeway, the wind's and the waves' drift together.
            lw = s["leeway"]
            if not str(lw.get("source", "")).startswith("ref:"):
                problems.append(f"{sid}.leeway: no source")
            d["windage"] = [float(lw["range"][0]), float(lw["range"][1])]
            d["leeway"] = True
            d["carrier"] = {"id": sid, "oxygen": 0.0}
            d["parts"] = [{"id": sid, "name": s["name"], "unit": "kg", "engine": 0, "display": 1.0}]
        elif s["kind"] == "oil":
            d["density_kg_m3"] = sourced(s.get("density"), f"{sid}.density", problems)
            if cu := lib.get("cleanup"):
                d["cleanup"] = {"boom_m_s": sourced(cu["boom_m_s"], "cleanup.boom_m_s", problems),
                                "efficiency": sourced(cu["efficiency"], "cleanup.efficiency", problems),
                                "skim_delay_h": sourced(cu["skim_delay_h"], "cleanup.skim_delay_h", problems)}
            ev = s.get("evaporation")
            if ev:
                if not str(ev.get("source", "")).startswith("ref:"):
                    problems.append(f"{sid}.evaporation: no source")
                d["evaporation"] = {"law": ev["law"], "a": ev["a"], "b": ev["b"], "most": ev["most"]}
            if em := s.get("emulsion"):
                if not str(em.get("source", "")).startswith("ref:"):
                    problems.append(f"{sid}.emulsion: no source")
                d["emulsion"] = {"onset": em["onset"], "y_max": em["y_max"]}
            if wd := s.get("windage"):
                if not str(wd.get("source", "")).startswith("ref:"):
                    problems.append(f"{sid}.windage: no source")
                d["windage"] = [float(wd["range"][0]), float(wd["range"][1])]
            d["carrier"] = {"id": "oil", "oxygen": 0.0}
            d["parts"] = [{"id": "oil", "name": "Oil", "unit": "kg", "engine": 0, "display": 1.0}]
            if "emulsion" in d:
                # The water its emulsion takes up (#137), m3: the engine's share is m3 of water per m3 of oil.
                rho = d["density_kg_m3"]
                d["parts"].append({"id": "emulsion", "name": "Water in its emulsion", "unit": "m3", "engine": 6,
                                   "display": round(1000.0 / rho, 6)})
        else:
            c = s["carrier"]
            bod5 = sourced(c["bod5_mg_l"], f"{sid}.carrier.bod5_mg_l", problems)
            k1 = sourced(c["k20_per_day"], f"{sid}.carrier.k20_per_day", problems)
            theta = sourced(c["theta"], f"{sid}.carrier.theta", problems)
            # The five-day test's share of the whole demand: 1 - e^(-5 k1) (Chapra 1997 Lecture 19).
            l0 = bod5 / (1 - math.exp(-5 * k1))
            d["carrier"] = {"id": c["id"], "mg_per_l": round(l0, 3), "oxygen": float(c["oxygen"]), "breakdown": {"k20_per_day": k1, "theta": theta}}
            d["parts"].append({"id": c["id"], "name": c["name"], "unit": "kg", "engine": 0, "display": 1.0})
            companions(s, sid, d, problems)
            if r := s.get("reaeration"):
                d["reaeration"] = {"theta": sourced(r["theta"], f"{sid}.reaeration.theta", problems)}
                d["parts"].append({"id": "deficit", "name": "Oxygen taken from the water", "unit": "kg", "engine": 4, "display": 1.0})
        out["substances"].append(d)
    return out, problems


def companions(s: dict, sid: str, d: dict, problems: list[str]) -> None:
    """A substance's companions (`[[substance.companion]]`), carried with its carrier in fixed
    proportion at release and each lost at its own rate: into `d`'s companions and parts."""
    for i, m in enumerate(s.get("companion", [])):
        if i >= 2:
            problems.append(f"{sid}: at most two companions (fdmr_math::fate::COMPANIONS)")
            break
        cw = f"{sid}.companion.{m['id']}"
        if m["law"] == "bacteria":
            per_l = sourced(m["per_100ml"], f"{cw}.per_100ml", problems) * 10
            d["companions"].append({"id": m["id"], "per_l": per_l, "law": "bacteria", "oxygen": 0.0})
            d["parts"].append({"id": m["id"], "name": m["name"], "unit": "count", "engine": i + 1, "display": BACTERIA_DISPLAY})
        else:
            d["companions"].append({
                "id": m["id"],
                "per_l": sourced(m["mg_l"], f"{cw}.mg_l", problems) * 1e-6,
                "law": "first-order",
                "k20_per_day": sourced(m["k20_per_day"], f"{cw}.k20_per_day", problems),
                "theta": sourced(m["theta"], f"{cw}.theta", problems),
                "oxygen": sourced(m["oxygen"], f"{cw}.oxygen", problems),
            })
            d["parts"].append({"id": m["id"], "name": m["name"], "unit": "kg", "engine": i + 1, "display": 1.0})


def main(argv: list[str]) -> int:
    lib, problems = build()
    text = json.dumps(lib, indent=1, ensure_ascii=False) + "\n"
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            problems.append(f"{OUT.relative_to(ROOT).as_posix()} is out of date: run python tools/substances.py")
        for p in problems:
            print(p)
        print(f"substances: {len(lib['substances'])} substances, {len(lib['bank_types'])} bank types, {len(problems)} problems")
        return 1 if problems else 0
    for p in problems:
        print(p)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT).as_posix()}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
