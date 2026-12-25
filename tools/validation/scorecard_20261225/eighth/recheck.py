"""Recreate every decision from archived results with the Python standard library."""

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("FDMR_RESULTS", str(HERE / "evidence"))
sys.path.insert(0, str(HERE.parent / "seventh"))

from gates import OUT, read
from verdict import verify

from coastal import assess
from periods import NEW, OLD
from ranking import PRIOR, score


def evaluate():
    experiment = json.loads((HERE / "experiments.json").read_bytes())
    result = {
        "sandy": assess(),
        "preferred": {"sandy": "unchanged"},
        "rmse_order": ["original", "previous", "candidate"],
    }
    for group, region, before in (
        ("nl", "rotterdam", "local"),
        ("bay", "benicia", "energy"),
    ):
        trials = {}
        selection = experiment[group]["selection"]
        for method, names in experiment[group]["runs"].items():
            # Verify stored trace statistics on the exact readings used.
            for p in names:
                x = read(f"{group}_{method}_{p}")
                if method == "base":
                    continue
                field = "scores" if group == "nl" else "all"
                if method == before and p in OLD[group]:
                    prior = read(
                        ("nl_wave_local_" if group == "nl" else "bay_energy_") + p,
                        PRIOR,
                    )
                    assert x[field] == prior[field]
                    if group == "nl":
                        assert x["tides"] == prior["tides"]
                    if p == "flood":
                        assert x["tidal"] == prior["tidal"]
                if "trace" in x:
                    compare = x["last5"] if p == "flood" else x[field]
                    for sensor in ("upper", "middle", "lower"):
                        if sensor in compare:
                            verify(x["trace"][sensor], compare[sensor])
                if method == selection and "trace" in x and p != "mar23bay":
                    old = read(f"{group}_{before}_{p}")
                    for name in ("upper", "middle", "lower"):
                        if name in x["trace"]:
                            assert (
                                x["trace"][name]["observed"]
                                == old["trace"][name]["observed"]
                            )
            if method in ("base", before):
                continue
            full = set(OLD[group]) <= set(names)
            metrics = score(group, method, partial=not full)
            trials[method] = dict(
                development_periods=len(metrics["rows"])
                - int("last5" in metrics["rows"]),
                full=full,
                **{k: v for k, v in metrics.items() if k != "rows"},
            )
        result[group + "_trials"] = trials
        development = score(group, selection)
        result[region + "_development"] = development
        if not development["misses"]:
            final = score(group, selection, extra=True)
            assert all(p in final["rows"] for p in NEW[group])
        else:
            final = development
        result[region] = final
        result["preferred"][region] = selection if final["qualified"] else before
    result["overlap"] = [
        read("bay_" + m + "_mar23bay")["all"]
        for m in ("base", "energy", experiment["bay"]["selection"])
    ]
    return result


if __name__ == "__main__":
    result = evaluate()
    if "--save" in sys.argv:
        (OUT / "decisions.json").write_text(
            json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8"
        )
    else:
        assert result == read("decisions")
    print(result["preferred"])
