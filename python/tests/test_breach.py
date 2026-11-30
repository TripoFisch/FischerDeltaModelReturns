"""A breached levee as DSM2 input tables (#130, fdmr_plugins.dsm2.breach):
the tables read as HYDRO and our driver read them, the rule opens the
breach at its time, and on our own solver the island fills through it, then
follows the tide."""

import math
from pathlib import Path

import pytest

from fdmr_plugins.dsm2 import breach, driver, oprule
from fdmr_plugins.dsm2.network import ACRE, FT

T = oprule.pst_seconds("03JUN2026", "12:00")  # the breach, UTC s
B = breach.Breach("whatif_upper_jones", (-4.0,), (2.5e7,), 120, 100.0, -2.0, 0.4, T, 60)


def study(tmp_path: Path) -> Path:
    """A main file as study.build leaves it, then the breach added."""
    (tmp_path / "hydro.inp").write_text("GRID\nEND\n\nINITIAL_CONDITION\nEND\n\nOPERATION\nEND\n", encoding="utf-8")
    # As DWR's qual_ec.inp is: no GRID block (QUAL takes its grid from the tidefile).
    (tmp_path / "qual_ec.inp").write_text("TIDEFILE\nEND\n", encoding="utf-8")
    notes = breach.add(tmp_path, ["hydro.inp", "qual_ec.inp"], [B])
    assert "whatif_upper_jones" in notes[0]["input"] and "100 m wide" in notes[0]["how"]
    return tmp_path


def test_the_tables_read_as_hydro_reads_them(tmp_path):
    inputs = driver.read(study(tmp_path) / "hydro.inp")
    (res,) = inputs.rows("RESERVOIR")
    assert res["NAME"] == "whatif_upper_jones" and float(res["BOT_ELEV"]) == pytest.approx(-4.0 / FT, abs=1e-3)
    assert float(res["AREA"]) * 1e6 * FT**2 == pytest.approx(2.5e7, rel=1e-6)
    vol = inputs.rows("RESERVOIR_VOL")
    assert [round(float(r["ELEV"]) * FT, 2) for r in vol] == [-4.0, breach.TOP_M]  # a flat floor, then its levees
    assert all(float(r["AREA"]) * ACRE == pytest.approx(2.5e7, rel=1e-5) for r in vol)
    (gate,) = inputs.rows("GATE")
    assert (gate["FROM_OBJ"], gate["FROM_IDENTIFIER"], gate["TO_NODE"]) == ("reservoir", "whatif_upper_jones", "120")
    (dev,) = inputs.rows("GATE_WEIR_DEVICE")
    assert float(dev["WIDTH"]) * FT == pytest.approx(100.0, abs=1e-3) and float(dev["ELEV"]) * FT == pytest.approx(-2.0, abs=1e-3)
    assert float(dev["CF_FROM_NODE"]) == 0.0 and float(dev["CF_TO_NODE"]) == 0.0  # shut until the rule opens it
    (ic,) = inputs.rows("RESERVOIR_IC")
    assert float(ic["STAGE"]) * FT == pytest.approx(-4.0 + breach.START_DEPTH_M, abs=1e-3)  # nearly dry: QUAL refuses zero depth
    rules = inputs.rows("OPERATING_RULE")
    assert [r["NAME"] for r in rules] == ["whatif_upper_jones_breach_opens"]
    assert all("DATETIME >= 03JUN2026 12:00" in r["TRIGGER"] for r in rules)
    # QUAL's main is left alone: it takes the island from HYDRO's tidefile and refuses a GRID block.
    assert (tmp_path / "qual_ec.inp").read_text(encoding="utf-8") == "TIDEFILE\nEND\n"


def test_the_rule_opens_the_breach_at_its_time_over_its_ramp(tmp_path):
    inputs = driver.read(study(tmp_path) / "hydro.inp")

    class Model:
        time, dt = T - 900, 300

        def has(self, kind, x):
            return True

    V = oprule.Variable
    v = {("gate_coef", "whatif_upper_jones_breach", "breach", d): V("coef", 0.0, False) for d in ("to_node", "from_node")}
    v[("gate_install", "whatif_upper_jones_breach")] = V("install", 1.0, False)
    m = Model()
    rules = oprule.Rules(v, m)
    for r in inputs.rows("OPERATING_RULE"):
        rules.add(r["NAME"], r["ACTION"], r["TRIGGER"])
    coef = v[("gate_coef", "whatif_upper_jones_breach", "breach", "to_node")]
    for _ in range(3):  # to the breach's time: shut
        m.time += m.dt
        rules.before_step()
        rules.after_step()
    assert coef.value == 0.0
    for _ in range(14):  # an hour's ramp, and a step either side
        m.time += m.dt
        rules.before_step()
        rules.after_step()
    assert coef.value == pytest.approx(0.4)


def test_a_bad_breach_is_refused():
    with pytest.raises(ValueError, match="invert"):
        breach.tables([breach.Breach("x", (-4.0,), (1e6,), 1, 10.0, -5.0, 0.4, T)])
    with pytest.raises(ValueError, match="rise"):
        breach.tables([breach.Breach("x", (-4.0, -5.0), (1e6, 2e6), 1, 10.0, -3.0, 0.4, T)])


def test_on_our_solver_the_island_fills_through_the_breach_then_follows_the_tide():
    fdmr_py = pytest.importorskip("fdmr_py")
    # A 1 km2 island floored at -4 m behind a 50 m breach to -1 m, on a node
    # held to a tide of 1 m about +0.5 m: shut for 6 hours, then open.
    dt, steps, area = 300.0, 576, 1e6
    tide = [0.5 + 1.0 * math.sin(2 * math.pi * (k + 1) * dt / 44_712) for k in range(steps)]
    pool = (([-4.0, 10.0], [area, area]), [(0, 0.0, 0.0, -1, [])], -1)
    weir = (0, 50.0, -1.0, 9999.0, 1.0, 0.4, 0.4, 1.0, 1.0)
    shut_for = 72
    op = [0.0] * shut_for + [1.0] * (steps - shut_for)
    settings = [[1.0] * steps] + [[x] * steps for x in weir[1:7]] + [op, op]  # stands, then the device's eight
    params = [(0, k, s) for k, s in enumerate(settings)]
    z, q, e, _ = fdmr_py.saint_venant_run(1, [], [pool], [], [], ([tide[0]], [], [[-4.0, 0.0, 0.0]]), dt, steps, 1, 0.6,
                                          1e-8, [(0, tide)], [], params, pool_gates=[(0, 0, [weir], 0)])
    level = [row[0] for row in e]
    assert max(level[:shut_for]) == pytest.approx(-4.0, abs=1e-6)  # dry until the breach
    first_day, second_day = level[shut_for:288], level[400:]
    assert max(first_day) > -1.0  # filled past the breach's invert
    # Then tidal: its level rises and falls with the tide, within it.
    assert max(second_day) - min(second_day) > 0.5 and max(second_day) <= max(tide) + 0.05
    water = [row[-1] for row in e]
    assert water[-1] == pytest.approx(area * (level[-1] + 4.0), rel=1e-3)
