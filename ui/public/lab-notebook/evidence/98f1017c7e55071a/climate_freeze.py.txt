"""Lock one choice, calibration and tests before asking for earlier observations."""

import json
import os
from pathlib import Path

from thermal_memory import HERE, put
from transfer_lock import digest, snapshot


def state():
    checks = snapshot()
    names = [
        "climate_loader.py",
        "climate_freeze.py",
        "climate_score.py",
        "climate_memory.py",
        "heat_climate.py",
        "heat_waves.py",
        "wave_review.py",
        "climate_verify.py",
        "climate-coefficients.json",
        "climate-sensitivity.json",
        "delta-thermal-archive-plan.md",
        "delta-climate-release-plan.md",
        "delta-climate-lag-plan.md",
        "delta-heat-confidence-plan.md",
        "delta-thermal-inertia-plan.md",
        "delta-heat-annual-cycle-plan.md",
        "delta-heat-habitat-test-plan.md",
        "delta-heat-frozen-transfer-plan.md",
    ]
    names += [f"climate-{y}.{s}" for y in range(2019, 2023) for s in ("npz", "json")]
    names += [
        f"{study}-{y}-summary.json"
        for study in ("normals", "memory")
        for y in (2024, 2026)
    ]
    for k in names:
        p = HERE / k
        checks[str(p.relative_to(HERE.parents[2]))] = digest(p)
    options = {}
    for study in ("normals", "memory"):
        paired = [
            json.loads((HERE / f"{study}-{y}-summary.json").read_text())["guard"]
            for y in (2024, 2026)
        ]
        for method in paired[0]:
            rows = [v for season in paired for v in season[method].values()]
            if all(q["passes"] for q in rows):
                options[method] = sum(q["tests"][0] for q in rows) / len(rows)
    assert min(options, key=options.get) == "confidence"
    return {
        "inputs": checks,
        "selected": "confidence",
        "qualified": options,
        "rule": "Same nine metrics, both controls, less than five percent site or month loss or exactly five, spaced starts, positive remaining gain. Habitat intervals tested separately.",
    }


def verify():
    assert state() == json.loads((HERE / "climate-lock.json").read_text())


if __name__ == "__main__":
    assert not (HERE / "climate-lock.json").exists()
    assert not (Path(os.environ["RESEARCH"]) / "input/2023").exists()
    put("climate-lock.json", state())
    verify()
    print(digest(HERE / "climate-lock.json"))
