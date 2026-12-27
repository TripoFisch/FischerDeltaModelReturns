"""Replay public support and compare paired score semantics, without changing any issued data."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from fdmr_plugins.biology import fishing
from humboldt_water import REGION, HERE, checked, read, save
from humboldt_fish import cases

REGIONS = [
    "sf-bay-delta",
    "columbia",
    "puget-sound",
    "ny-harbor",
    "rhine-meuse",
    "bosporus",
    "mississippi-atchafalaya",
    "humboldt-bay",
    "venice-lagoon",
]
BAY = REGIONS[0]


def check_days(root, name):
    index = read(root / (name + "-index.json"))
    assert index["region"] == name.removeprefix("ours-")
    now = index["now"]
    result = dict(issue=now)
    if not index.get("fishing"):
        assert name == "rhine-meuse"
        return result
    assert index["fishing"] == "fishing.json"
    fx = read(root / (name + "-fishing.json"))
    assert now == fx["now"] == fx["generated_for_cycle"]
    result["dates"] = len(fx["days"])
    support = Counter()
    for sp in fx["species"].values():
        assert [d["date"] for d in sp["days"]] == fx["days"]
        for d in sp["days"]:
            if sp["kind"] != "target":
                support["protected_days"] += 1
                continue
            adv = d["bite_advisory"]
            shut = (
                d["closed"]
                or bool(d["legal_zones"])
                and not any(z["targeting_allowed"] for z in d["legal_zones"].values())
            )
            if shut:
                assert adv["bite_state"] == "closed_season"
                support["closed"] += 1
            elif d["best_score"] is None:
                support["open_missing"] += 1
                support["missing_shown_as_zero"] += adv["bite_score"] == 0
            else:
                support["zero" if d["best_score"] == 0 else "positive"] += 1
    result["counts"] = dict(support)
    if name.endswith(BAY):
        (delta,) = [r for r in index["reaches"] if r["id"] == "delta"]
        result["delta_fields"] = delta["quality_fields"]
        result["delta_days"] = {
            k: sum("delta" in d["reaches"] for d in sp["days"]) for k, sp in fx["species"].items()
        }
    return result


def snapshot(root):
    receipts = checked(root, "fetch.jsonl")
    records = {r: check_days(root, r) for r in REGIONS}
    legacy = records[BAY]
    records[BAY] = check_days(root, "ours-" + BAY)
    assert legacy["issue"] == records[BAY]["issue"]
    assert (
        read(root / (BAY + "-fishing.json"))["days"] == read(root / ("ours-" + BAY + "-fishing.json"))["days"]
    )
    counts = sum((Counter(v.get("counts", {})) for v in records.values()), Counter())
    return dict(receipts=receipts, regional=records, bay_comparison=legacy, totals=dict(counts))


def paired(variant):
    digest = sha256()
    changes = Counter()
    totals = Counter()
    for region in REGIONS:
        rules = fishing.load(REGION.parent / region) or {}
        assert bool(rules) == (region != "rhine-meuse")
        for species, cfg in rules.items():
            if cfg.get("kind") != "target":
                continue
            totals["targets"] += 1
            for month in range(1, 13):
                day = f"2026-{month:02}-01"
                zones = {r: fishing.evaluate_legal_zone(cfg, r, day) for r in cfg["reaches"]}
                closed = fishing.closed_on(cfg, day)
                shut = closed or not any(z["targeting_allowed"] for z in zones.values())
                for top in (None, 0, 80):
                    for ssc in (None, 10000):
                        env = dict(tissue_hangover_warnings=[dict(test=True)], ssc_mg_l=ssc)
                        spawn, advice = fishing.evaluate_spawning_and_bite(
                            cfg,
                            day=day,
                            closed=closed,
                            migrating=month in cfg.get("migration_months", []),
                            habitat_top_score=top,
                            cues=cfg.get("evolutionary_cues", {}),
                            env_context=env,
                            legal_by_reach=zones,
                        )
                        key = (
                            "closed" if shut else "missing" if top is None else "positive" if top else "zero"
                        )
                        totals[key] += 1
                        if key == "missing":
                            changes[region] += 1
                            if variant:
                                assert (
                                    advice["bite_score"] is None
                                    and advice["bite_state"] == "habitat_unavailable"
                                )
                                assert advice["active_cues"] and "habitat" in advice["active_cues"][0].lower()
                            else:
                                assert advice["bite_score"] == 0
                            for field in ("bite_score", "bite_state", "active_cues"):
                                del advice[field]
                        elif shut:
                            assert advice["bite_state"] == "closed_season"
                        values = [region, species, day, top, ssc, zones, spawn, advice]
                        digest.update(json.dumps(values, sort_keys=True, allow_nan=False).encode())
    return dict(controls_sha256=digest.hexdigest(), counts=dict(totals), open_missing_by_region=dict(changes))


def compare(root, variant):
    result = dict(
        synthetic=paired(variant),
        published=snapshot(root),
        fixtures=cases(),
        code_sha256=sha256(Path(fishing.__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
    )
    if variant:
        old = read(HERE / "control.json")
        assert old["synthetic"] == result["synthetic"] and old["published"] == result["published"]
        for name, values in result["fixtures"].items():
            if values["halibut_habitat"] is not None:
                assert old["fixtures"][name] == values
            else:
                assert values == dict(
                    old["fixtures"][name], halibut_advisory=None, state="habitat_unavailable"
                )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--candidate", action="store_true")
    args = parser.parse_args()
    result = compare(args.folder, args.candidate)
    save(HERE / ("candidate.json" if args.candidate else "control.json"), result)
    print(result["synthetic"], result["published"]["totals"])
    print({k: v.get("counts", {}) for k, v in result["published"]["regional"].items()})
