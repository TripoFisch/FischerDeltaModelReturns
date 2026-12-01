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


def _run_rules(tmp_path: Path, b: breach.Breach, steps: int, start: int):
    """The breach's rules run as our driver runs them, every 5 minutes from
    `start`; yields (time, coefficient to the node, width in m) after each step."""
    (tmp_path / "hydro.inp").write_text("GRID\nEND\n\nINITIAL_CONDITION\nEND\n\nOPERATION\nEND\n", encoding="utf-8")
    breach.add(tmp_path, ["hydro.inp"], [b])
    inputs = driver.read(tmp_path / "hydro.inp")
    (dev,) = inputs.rows("GATE_WEIR_DEVICE")

    class Model:
        time, dt = start, 300

        def has(self, kind, x):
            return True

    V = oprule.Variable
    g = f"{b.name}_breach"
    v = {("gate_coef", g, "breach", d): V("coef", 0.0, False) for d in ("to_node", "from_node")}
    v[("gate_install", g)] = V("install", 1.0, False)
    w0 = float(dev["WIDTH"])
    v[("gate_width", g, "breach")] = V("width", w0, True, oprule.const(w0))
    m = Model()
    rules = oprule.Rules(v, m)
    for r in inputs.rows("OPERATING_RULE"):
        rules.add(r["NAME"], r["ACTION"], r["TRIGGER"])
    for _ in range(steps):
        m.time += m.dt
        rules.before_step()
        rules.after_step()
        yield m.time, v[("gate_coef", g, "breach", "to_node")].value, v[("gate_width", g, "breach")].value * FT


def test_a_widening_breach_opens_narrow_and_widens_to_its_width(tmp_path):
    # #159: opens 20 m wide at its time and widens to 100 m over three hours.
    b = breach.Breach("w", (-4.0,), (2.5e7,), 120, 100.0, -2.0, 0.4, T, 60, start_width_m=20.0, widen_min=180)
    seen = list(_run_rules(tmp_path, b, 60, T - 900))
    before = [w for t, _, w in seen if t <= T]
    assert before and all(w == pytest.approx(20.0, abs=1e-3) for w in before)  # its starting width in the table
    mid = next(w for t, _, w in seen if t >= T + 90 * 60 + 300)
    assert 40.0 < mid < 80.0  # half way, roughly
    t_end, cf_end, w_end = seen[-1]
    assert t_end > T + 3 * 3600 and w_end == pytest.approx(100.0, abs=1e-2) and cf_end == pytest.approx(0.4)


def test_a_breach_shut_again_closes_at_its_time(tmp_path):
    # #158: the 2004 breach was shut on 30 June; here three hours after it opens.
    b = breach.Breach("s", (-4.0,), (2.5e7,), 120, 100.0, -2.0, 0.4, T, 60, closes=T + 3 * 3600)
    seen = list(_run_rules(tmp_path, b, 60, T - 900))
    assert max(cf for _, cf, _ in seen) == pytest.approx(0.4)
    assert [cf for t, cf, _ in seen if t > T + 3 * 3600 + 300] and all(cf == 0.0 for t, cf, _ in seen if t > T + 3 * 3600 + 300)
    text = (tmp_path / "hydro.inp").read_text(encoding="utf-8")
    assert "whatif" in text and len(driver.read(tmp_path / "hydro.inp").rows("OPERATING_RULE")) == 2


def test_a_bad_breach_is_refused():
    with pytest.raises(ValueError, match="invert"):
        breach.tables([breach.Breach("x", (-4.0,), (1e6,), 1, 10.0, -5.0, 0.4, T)])
    with pytest.raises(ValueError, match="rise"):
        breach.tables([breach.Breach("x", (-4.0, -5.0), (1e6, 2e6), 1, 10.0, -3.0, 0.4, T)])
    with pytest.raises(ValueError, match="narrower"):
        breach.tables([breach.Breach("x", (-4.0,), (1e6,), 1, 10.0, -3.0, 0.4, T, start_width_m=20.0, widen_min=60)])
    with pytest.raises(ValueError, match="shut before"):
        breach.tables([breach.Breach("x", (-4.0,), (1e6,), 1, 10.0, -3.0, 0.4, T, closes=T + 600)])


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


# Tidal pools missing from DWR's grid (#163): always open, no rule.
P = breach.TidalPool("mcw", (-0.5, 0.5, 1.5), (0.0, 2e6, 4e6), 1.2,
                     (breach.Opening(258, 99.9, 0.82, 0.65), breach.Opening(258, 99.9, 1.21, 0.65), breach.Opening(260, 50.0, 1.0, 0.4)))


def test_a_tidal_pool_reads_as_hydro_reads_it_and_is_always_open(tmp_path):
    (tmp_path / "hydro.inp").write_text("GRID\nEND\n\nINITIAL_CONDITION\nEND\n\nOPERATION\nEND\n", encoding="utf-8")
    notes = breach.add_pools(tmp_path, ["hydro.inp"], [P])
    assert "node 258 over 99.9 m at 0.82 m" in notes[0]["how"]
    main = (tmp_path / "hydro.inp").read_text(encoding="utf-8")
    assert "tidal pools missing from DWR's grid (#163)" in main and "breached" not in main
    inputs = driver.read(tmp_path / "hydro.inp")
    (res,) = inputs.rows("RESERVOIR")
    assert res["NAME"] == "mcw" and float(res["BOT_ELEV"]) * FT == pytest.approx(-0.5, abs=1e-3)
    vol = inputs.rows("RESERVOIR_VOL")
    assert [round(float(r["ELEV"]) * FT, 2) for r in vol] == [-0.5, 0.5, 1.5, breach.TOP_M]
    assert [round(float(r["AREA"]) * ACRE / 1e6, 3) for r in vol] == [0.0, 2.0, 4.0, 4.0]
    # One gate per node, a weir device per opening, open both ways from the start.
    assert sorted((g["NAME"], g["TO_NODE"]) for g in inputs.rows("GATE")) == [("mcw_258", "258"), ("mcw_260", "260")]
    devs = inputs.rows("GATE_WEIR_DEVICE")
    assert len(devs) == 3 and all(d["DEFAULT_OP"] == "gate_open" for d in devs)
    assert sorted(float(d["CF_FROM_NODE"]) for d in devs) == [0.4, 0.65, 0.65]
    assert sorted(round(float(d["ELEV"]) * FT, 2) for d in devs) == [0.82, 1.0, 1.21]
    (ic,) = inputs.rows("RESERVOIR_IC")
    assert float(ic["STAGE"]) * FT == pytest.approx(1.2, abs=1e-3)
    assert not inputs.rows("OPERATING_RULE")
    # Our solver's driver takes them as it takes DWR's restored sites' weirs: open, both ways.
    gates = {g.name: g for g in driver.gate_tables(inputs).gates}
    assert gates["mcw_258"].reservoir and [d.cf_from for d in gates["mcw_258"].devices] == [0.65, 0.65]


def test_a_bad_tidal_pool_is_refused():
    with pytest.raises(ValueError, match="opening"):
        breach.pool_tables([breach.TidalPool("x", (0.0, 1.0), (0.0, 1.0), 0.5, ())])
    with pytest.raises(ValueError, match="shrink"):
        breach.pool_tables([breach.TidalPool("x", (0.0, 1.0), (2.0, 1.0), 0.5, P.openings)])


def test_mccormack_williamson_is_open_to_the_tide():
    from fdmr_runner.delta import tidal_pools

    region = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta"
    (pool,), centres = tidal_pools(region / "tidal_pools.toml", region)
    assert pool.name == "mccormack_williamson" and "mccormack_williamson" in centres
    area = lambda z: next(a for lv, a in zip(pool.levels[::-1], pool.areas[::-1]) if lv <= z)  # noqa: E731
    # The tide's mean level outside (Benson's Ferry, dry autumn 2024), where it starts; 3DEP's cells hold
    # about 5.5 km2 there, against DWR's 1,200 acres (4.86 km2) below 5.1 ft (1.55 m) and the radar's 3.4 to 4.3 km2.
    assert pool.start_m == 1.46 and 5.2e6 < area(1.46) < 5.7e6
    assert pool.areas[-1] == pytest.approx(627 * 99.9**2, rel=1e-6)
    # Its openings, the levee works as built (ground.toml): the south-west degrade at 0.76 m open to the tide
    # (node 260), the Mokelumne breach at 2.13 m (258), the east weir at 3.38 m (258, 449).
    low = {(o.node, round(o.crest_m, 2)) for o in pool.openings}
    assert low == {(260, 0.76), (258, 2.13), (258, 3.38), (258, 3.87), (449, 3.38)}
    assert sum(o.width_m for o in pool.openings if o.crest_m < 1.0) == pytest.approx(3 * 99.9)
    grid, _ = breach.pool_tables([pool])  # HYDRO takes it: at most 50 rows
    assert grid.count("mccormack_williamson  ") >= len(pool.levels)
