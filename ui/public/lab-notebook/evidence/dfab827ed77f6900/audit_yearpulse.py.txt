"""Verify exact score support and unchanged air inputs."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from audit_yearsignal import CORE, judge
from records import finish, load


def same(folder, study):
    ref = load(ROOT / "yearsignal.json")
    raw = load(folder / (study + ".json"))
    scores = judge(raw)
    for group, rows in raw["records"].items():
        for k, a in rows.items():
            b = ref["records"][group][k]
            assert (a["n"], a["hours"]) == (b["n"], b["hours"])
            for m in ("rmse", "mae", "hourly", "bias"):
                assert all(
                    abs(x - y) < 1e-10 for x, y in zip(a[m][:4], b[m][:4], strict=True)
                )
    return raw, scores


def inspect(folder):
    raw, scores = same(folder, "yearpulse")
    names = [s for sites in CORE["groups"].values() for s in sites]
    assert [raw["evidence"][name] for name in names] == CORE["active"]
    for row in scores.values():
        for key, t in row["methods"].items():
            t["checks"]["short"] = all(
                row["scores"][b][m][key] < row["scores"][b][m]["short"]
                for b in ("all", "week2", "day14")
                for m in ("rmse", "mae", "hourly")
            )
            t["passes"] = all(t["checks"].values())
    return scores


if __name__ == "__main__":
    finish("yearpulse", inspect)
