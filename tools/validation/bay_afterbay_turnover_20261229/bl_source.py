"""Reuse two calendar-specific archives without modifying their protocols."""

import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

import az_records
import numpy as np
from az_model import clean, inputs
from forcing_source import launch
from hz_source import digest, sample
from hz_source import source as spring
from prepare_spawn import weather

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AZ = HERE.parent / "bay_afterbay_fall_20261229"
HZ = HERE.parent / "bay_afterbay_heat_20261229"
PLANS = {
    "broad-plan.md": "d46bf6ab0bdedd3c01b5053315ebb300cdfde176ad6f265a4c166628645d2ce8",
    "budget-plan.md": "a9d114bce8cd26def7c7f46c8381e4b64cc6f2a3f136d6f585b2ec82aedc1967",
    "cold-plan.md": "52516e76527fb420f3ad3a0a01b04903ad74efc7fb64f92dcf375d86f4fb06a3",
    "cycle-plan.md": "3f1c480f90fbc420818bb1c54fa3dc45ca10b809a854cb6c94d24a504a28695c",
    "decomposition-plan.md": "7f0ea77601d6c9b33b33b78e80921cb8fc2049ce5aaac715426cf9ab7863b01e",
    "exposure-plan.md": "6983711c41000c2009eb4d84609c17e3286be6a9eb83093321403356a65e4288",
    "overturn-plan.md": "569035c2158d73a174035b28e676019aa02d3ad6bff0c8241a8546653c9011e7",
    "reference-plan.md": "ae43b58c6b3da3b1dae1dbac2eaa6e852c3c8074deffc41a479808e0be6e60a3",
    "transition-plan.md": "18c3ff9035d2e406cc5d88d20fe83b9e1f044218c433d8d06036674e4e186f7d",
}
YEARS = (2023, 2024, 2026)
SEASONS = ("spring", "later")


def read(k, folder=HERE):
    return json.loads((folder / (k + ".json")).read_bytes())


def save(k, obj):
    p = HERE / (k + ".json")
    raw = (
        json.dumps(obj, allow_nan=False, indent=1, default=lambda a: a.tolist()) + "\n"
    )
    if p.exists():
        assert raw == p.read_text(), k
    else:
        p.write_text(raw)


def protocol():
    inputs = {}
    deps = {}
    for study in (HZ, AZ):
        doc = read("evaluated", study)
        inputs.update(doc["inputs"])
        deps.update(doc["dependencies"])
        for path, h in doc.get("records", {}).items():
            inputs["AZRAW/" + path] = h
        for f, h in doc["files"].items():
            if f.endswith(".py") or f.startswith("scores-"):
                deps[str((study / f).relative_to(ROOT))] = h
        p = study / "evaluated.json"
        deps[str(p.relative_to(ROOT))] = digest(p)
    for k, h in inputs.items():
        key, name = k.split("/")
        assert digest(Path(os.environ[key]) / name) == h, k
    for k, h in deps.items():
        assert digest(ROOT / k) == h, k
    return {"dependencies": deps, "inputs": inputs, "host_plans": PLANS}


def check(k):
    d = read(k)
    assert d == d | protocol()
    for name, h in d["files"].items():
        assert digest(HERE / name) == h, name


def seal(k):
    assert not (HERE / (k + ".json")).exists()
    save(
        k,
        {
            "files": {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()},
            **protocol(),
        },
    )


def calendar(y, season, mode):
    assert y in YEARS and season in SEASONS
    if season == "spring":
        f, obs = spring(y, mode)
        met = weather(y)
        if mode == "main":
            packed, _answers = sample(y)
            _, history, base, last = packed
            models = {
                "base": base,
                "last": np.broadcast_to(last[..., None], base.shape),
                "mean": np.broadcast_to(history[:, :, -1:], base.shape),
            }
        else:
            models = {"base": f["branch"], "last": f["hold"], "mean": f["mean"]}
        truth = obs["temp"]
        valid = obs["clean"]
        targets = f["issue"][:, None] + np.arange(1, 15) * 86400
    else:
        with patch.object(az_records, "CACHE", Path(os.environ["AZRAW"])):
            water, _ = az_records.records(y)
        f, targets, truth, count, earlier = inputs(y, mode, water)
        previous = launch(y, "summer", mode)[0]
        pos = np.searchsorted(previous["time"], f["issue"])
        met = previous["met"][pos]
        valid = (count == 24) & clean(y, targets)
        models = {
            "base": earlier["pulse"],
            "last": earlier["last"],
            "mean": earlier["mean"],
        }
    np.testing.assert_allclose(met.mean(-1), f["air"], rtol=0, atol=1e-12)
    assert (targets > f["issue"][:, None]).all()
    return f, met, models, truth, valid, targets


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "pre":
        seal("pre")
    elif mode == "choose":
        check("pre")
        seal("chosen")
    elif mode == "end":
        check("chosen")
        seal("evaluated")
    elif mode == "check":
        check("chosen")
    else:
        raise RuntimeError("unexpected action")
