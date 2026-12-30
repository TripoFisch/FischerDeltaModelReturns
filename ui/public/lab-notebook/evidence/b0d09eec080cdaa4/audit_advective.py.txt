"""Check signed pulse energy, thermal closure and exact point comparisons."""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from audit_networklag import validate_inputs
from weather_review import campaign, finish, load


def inspect(folder):
    controls = {
        k + str(h): (("hold", "damped") if not h else ("hold4", "local4"))
        for h in (0, 4)
        for k in ("pulse", "swing", "change")
    }
    raw, out = campaign(folder, "advective", tuple(controls), controls)
    frozen = load(ROOT / "dailyrange.json")
    direct = load(ROOT / "shortweather.json")
    evidence = {"max_relative_error": 0, "nonlinear": 0, "limited": 0, "samples": 0}
    for d, v in raw["issues"].items():
        m = v["meta"]
        validate_inputs(m, d)
        r = m["response"]
        assert r["all"] == direct["issues"][d]["meta"]["modes"]["channel"]
        for k in ("hot", "cold"):
            q = r[k]
            assert all(
                q[t] == r["all"][t]
                for t in (
                    "issue",
                    "driver",
                    "water",
                    "projected_steps",
                    "hash_previous",
                    "cycle",
                )
            )
            assert 0 <= q["relative_error"] < 1e-7
            e = q["impulse"]
            assert e["t"] == m["issue"] + 300
            assert math.isclose(
                e["total_J"], e["surface_J"] + e["input_J"], rel_tol=1e-12
            )
            evidence["max_relative_error"] = max(
                evidence["max_relative_error"], q["relative_error"]
            )
        assert r["hot"]["impulse"]["input_J"] > 0
        assert math.isclose(
            r["hot"]["impulse"]["input_J"],
            -r["cold"]["impulse"]["input_J"],
            rel_tol=1e-10,
        )
        evidence["nonlinear"] = max(evidence["nonlinear"], r["asymmetry"])
        evidence["limited"] += r["limited"]
        evidence["samples"] += r["size"]
        assert r["size"] == len(r["offsets"]) * int(m["hours"] * 4)
        for s, row in v["scores"].items():
            assert all(s not in m["clocks" + h]["fallback"] for h in ("0", "4"))
            for b, points in row.items():
                if not points:
                    continue
                new = dict(zip(raw["methods"], points[1:], strict=True))
                old = dict(
                    zip(
                        frozen["methods"],
                        frozen["issues"][d]["scores"][s][b][1:],
                        strict=True,
                    )
                )
                for h in ("0", "4"):
                    assert abs(new["original" + h] - old["combined" + h]) < 1e-9
    for group in ("earlier", "additional"):
        values = out[group]["all"]["mean"]
        for key, test in out[group]["tests"].items():
            gates = test["criteria"]
            gates["symmetry"] = evidence["nonlinear"] <= 0.1
            gates["harmonic"] = values[key] < values["original" + key[-1]]
            test["passes"] = all(gates.values())
    out["physical"] = evidence
    return out


if __name__ == "__main__":
    finish("advective", inspect)
