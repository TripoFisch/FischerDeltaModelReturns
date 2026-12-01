"""Clifton Court Forebay's guard (#184, fdmr_plugins.dsm2.study.ForebayGuard):
its levels from the forebay's own table, its rules added to the run's
operation, the gates opened for their design flow below the lower level
and given back to DWR's own rules above the upper one, and the forebay's
level as the rules read it on HYDRO's water and on our solver's."""

import math
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_plugins.dsm2 import inp, operate, oprule, study
from fdmr_plugins.dsm2.network import FT

# DWR's Clifton Court rows (reservoir_std_delta_grid.inp, gate_std_delta_grid.inp,
# oprule_historical_gate.inp; ref:dwr2026dsm2input).
CCF_VOL = [(-41.864, 0), (-32.808, 0.232), (-16.404, 2.641), (-3.281, 1721.65), (-1.64, 2060.27), (0, 2167.21),
           (1.64, 2189.21), (3.281, 2202.37), (4.921, 2213.73), (6.562, 2222.3), (8.202, 2228.79), (9.843, 2233.96),
           (13.123, 2243.77), (16.404, 2255.2), (19.685, 2258.39), (22.966, 2258.39)]
CCF_RULES = """OPERATING_RULE
NAME  ACTION  TRIGGER
clfct_gate_op          "SET gate_op(gate=clifton_court,device=reservoir_gates,direction=from_node) TO ts(name=clfct_op)"   TRUE
clfct_gate_nduplicate  "SET gate_nduplicate(gate=clifton_court,device=reservoir_gates) TO ts(name=clfct_nduplicate)"   TRUE
clfct_gate_height      "SET gate_height(gate=clifton_court,device=reservoir_gates) TO ts(name=clfct_height)"   TRUE
clfct_gate_cf_from     "SET gate_coef(gate=clifton_court,device=reservoir_gates,direction=from_node) TO MIN2( ts(name=clfct_height)/(chan_stage(channel=232,dist=0)+13.2), 1)*0.8 + 0.75"   TRUE
clfct_gate_cf_to       "SET gate_coef(gate=clifton_court,device=reservoir_gates,direction=to_node) TO MIN2( ts(name=clfct_height)/(chan_stage(channel=232,dist=0)+13.2), 1)*0.8 + 0.75"   TRUE
dcc_gate_op            "SET gate_op(gate=delta_cross_channel,device=cross_channel_gates,direction=from_node) TO ts(name=dcc_op)/2"  TRUE
END
"""
GUARD = {"reservoir": "clifton_court", "gate": "clifton_court", "device": "reservoir_gates", "outside": [232, 0.0],
         "open_wet": 0.5, "back_wet": 0.9, "design_cfs": 12000.0, "coef": 0.75}


def guarded_run(tmp_path):
    common = tmp_path / "common"
    common.mkdir()
    (common / "reservoir.inp").write_text("RESERVOIR_VOL\nRES_NAME ELEV AREA\n"
                                          + "".join(f"clifton_court {z} {a}\nliberty {z} 1.0\n" for z, a in CCF_VOL) + "END\n")
    (common / "gate.inp").write_text("GATE_WEIR_DEVICE\nGATE DEVICE NDUPLICATE WIDTH ELEV HEIGHT CF_FROM_NODE CF_TO_NODE DEFAULT_OP\n"
                                     "clifton_court reservoir_gates 5 20 -13.2 9999 1 1 unidir_from_node\nEND\n")
    (common / "oprule.inp").write_text(CCF_RULES)
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "hydro.inp").write_text("GRID\n${DSM2INPUTDIR}/reservoir.inp\n${DSM2INPUTDIR}/gate.inp\nEND\n\n"
                                       "OPERATION\n${DSM2INPUTDIR}/oprule.inp      # DWR's\nEND\n")
    settings = study.RunSettings(study=tmp_path, replace=[], version="v", version_settings=[], reference_year=2024,
                                 tool="", hydro="", forebay_guard=study.forebay_guard(GUARD))
    return study._forebay_guard(settings, run_dir, {"DSM2INPUTDIR": str(common)}), run_dir


def test_its_levels_come_from_the_forebays_own_table_and_its_rules_follow_dwrs(tmp_path):
    """Where the run's own table has half and nine tenths of its largest area
    under water; DWR's rules on the gates' height, count and coefficient are
    the ones issued again (not the coefficient: DSM2 sets it once), and the
    guard's file comes after DWR's."""
    got, run_dir = guarded_run(tmp_path)
    assert got["open_below_ft"] == round(study.level_at_share(CCF_VOL, 0.5), 3) == -7.804
    assert got["back_above_ft"] == -1.774
    assert (got["gates"], got["width_ft"], got["sill_ft"]) == (5.0, 20.0, -13.2)
    assert got["dwr_rules_again"] == ["clfct_gate_nduplicate", "clfct_gate_height"]
    ops = [r[0] for key, _, rows in inp.blocks((run_dir / "hydro.inp").read_text()) if key == "OPERATION" for r in rows]
    assert ops[0].endswith("oprule.inp") and ops[1] == str(run_dir / "forebay_guard.inp")
    rules = [r for key, _, rows in inp.blocks((run_dir / "forebay_guard.inp").read_text()) if key == "OPERATING_RULE" for r in rows]
    assert len(rules) == 4 and all(len(r) == 3 for r in rules)
    assert all(len(r[1]) < 256 and len(r[2]) < 256 for r in rules)


def test_with_the_surveyed_table_it_opens_below_minus_4_72_ft(tmp_path):
    """The region's own case: the surveyed forebay (#123) keeps 993 acre-ft
    below the level that opens the gates, where DWR's table kept 4,892."""
    from pathlib import Path

    from fdmr_plugins.flooded import load_surveys

    region = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta"
    rows = study.surveyed_table(CCF_VOL, load_surveys(region / "bathymetry", ["clifton_court"])["clifton_court"])
    z_open, z_back = study.level_at_share(rows, 0.5), study.level_at_share(rows, 0.9)
    assert (round(z_open, 3), round(z_back, 3)) == (-4.72, -1.446)
    assert round(study.table_volume(rows, z_open)) == 993
    assert round(study.table_volume(CCF_VOL, study.level_at_share(CCF_VOL, 0.5))) == 4892
    assert rows[0][0] == -7.546  # the surveyed bed: HYDRO stopped at -7.566 ft (25 Aug 2019)


class Forebay:
    """The water the rules read: the forebay's level and the stage outside its gates."""

    def __init__(self):
        self.time, self.dt = oprule.pst_seconds("01AUG2019"), 300
        self.level, self.outside = 2.0, 2.5
        self.series = {"clfct_height": 0.0, "clfct_nduplicate": 0.0, "clfct_op": 1.0, "dcc_op": 0.0}

    def ts(self, name):
        return self.series[name]

    def has(self, kind, x):
        return kind == "channel" or x in self.series

    def length(self, ch):
        return 1000.0

    def chan_stage(self, ch, d):
        return self.outside

    def res_stage(self, res):
        assert res == "clifton_court"
        return self.level


def gate_variables():
    V = oprule.Variable
    v = {}
    for g, d in (("clifton_court", "reservoir_gates"), ("delta_cross_channel", "cross_channel_gates")):
        v[("gate_install", g)] = V("install", 1.0, False)
        for key, val in (("gate_width", 20.0), ("gate_elev", -13.2), ("gate_height", 9999.0), ("gate_nduplicate", 5.0)):
            v[(key, g, d)] = V(key, val, True, oprule.const(val))
        for direction in ("to_node", "from_node"):
            v[("gate_op", g, d, direction)] = V("op", 1.0, True, oprule.const(1.0))
            v[("gate_coef", g, d, direction)] = V("coef", 1.0, False)
    return v


def test_a_forebay_that_stays_above_its_opening_level_is_operated_exactly_as_without_it(tmp_path):
    """DWR's rules alone, and with the guard's, step by step through a tide
    and a changing record, the forebay never below -7.804 ft: every setting
    of the gates the same at every step, the coefficient too."""
    guarded_run(tmp_path)
    runs = []
    for files in (["common/oprule.inp"], ["common/oprule.inp", "run/forebay_guard.inp"]):
        v, m = gate_variables(), Forebay()
        rules = oprule.Rules(v, m)
        for f in files:
            for key, _, rows in inp.blocks((tmp_path / f).read_text()):
                for name, action, trigger in rows:
                    rules.add(name, action, trigger)
        seen = []
        for k in range(300):
            m.outside = 1.5 + 2.0 * math.sin(k / 20)
            m.level = -1.0 + 4.0 * math.sin(k / 30)  # -5 to 3 ft
            if k % 37 == 0:
                m.series.update(clfct_height=float(k % 17), clfct_nduplicate=float(k % 6))
            m.time += m.dt
            rules.before_step()
            rules.after_step()
            seen.append([v[key].value for key in sorted(v) if "clifton_court" in key])
        runs.append(seen)
    assert runs[0] == runs[1]


def test_it_opens_the_gates_for_their_design_flow_and_gives_them_back_to_dwrs_rules(tmp_path):
    """Below the lower level the gates pass 12,000 cfs at the lowest
    coefficient DWR's rule gives (DSM2's gate law, the head across them),
    more at the coefficient the run has; between the levels they stay so;
    above the upper one they follow DWR's record again. The coefficient,
    set once by DWR's rule at the start, is never changed."""
    guarded_run(tmp_path)
    V = oprule.Variable
    v = {}
    for g, d in (("clifton_court", "reservoir_gates"), ("delta_cross_channel", "cross_channel_gates")):
        v[("gate_install", g)] = V("install", 1.0, False)
        for key, val in (("gate_width", 20.0), ("gate_elev", -13.2), ("gate_height", 9999.0), ("gate_nduplicate", 5.0)):
            v[(key, g, d)] = V(key, val, True, oprule.const(val))
        for direction in ("to_node", "from_node"):
            v[("gate_op", g, d, direction)] = V("op", 1.0, True, oprule.const(1.0))
            v[("gate_coef", g, d, direction)] = V("coef", 1.0, False)
    m = Forebay()
    rules = oprule.Rules(v, m)
    for f in ("common/oprule.inp", "run/forebay_guard.inp"):
        for key, _, rows in inp.blocks((tmp_path / f).read_text()):
            for name, action, trigger in rows:
                rules.add(name, action, trigger)
    k = ("clifton_court", "reservoir_gates")

    def step(level, n=12):  # rules on one gate take turns, one a step (as DSM2's oprule library)
        m.level = level
        for _ in range(n):
            m.time += m.dt
            rules.before_step()
            rules.after_step()
        return v[("gate_height", *k)].value, v[("gate_nduplicate", *k)].value, v[("gate_coef", *k, "from_node")].value

    assert step(2.0) == (0.0, 0.0, 0.75)  # DWR's record: closed
    assert step(-7.0) == (0.0, 0.0, 0.75)  # above -7.804 ft: still DWR's
    h, n, c = step(-8.0)
    assert (n, c) == (5.0, 0.75)
    assert c * n * 20 * h * math.sqrt(2 * 32.174 * (2.5 + 8.0)) == pytest.approx(12000, rel=1e-3)
    assert step(-3.0)[1:] == (5.0, 0.75)  # between the levels: still open
    assert step(-1.0) == (0.0, 0.0, 0.75)  # above -1.774 ft: DWR's record again
    m.series.update(clfct_height=16.0, clfct_nduplicate=3.0)
    assert step(-1.0)[:2] == (16.0, 3.0)  # and following it


def test_the_forebays_level_is_read_from_hydros_tidefile_and_from_our_solver(tmp_path):
    """res_stage on HYDRO's water (its tidefile's "reservoir height") and on
    ours (a pool's first unknown); the report of how low it went."""
    h5py = pytest.importorskip("h5py")
    tf = tmp_path / "t.h5"
    with h5py.File(tf, "w") as f:
        f.create_dataset("hydro/geometry/reservoir_names", data=np.array([b"liberty", b"clifton_court"]))
        ds = f.create_dataset("hydro/data/reservoir height", data=np.array([[1.0, 2.0], [1.0, -5.0], [1.0, -6.0], [1.0, 0.0]]))
        ds.attrs["interval"] = np.array([b"15min"])
    w = operate.HydroWater(SimpleNamespace(dt=900), tf, 4)
    w.s = 2
    assert w.res_stage("clifton_court") == -6.0
    assert study.forebay_report(tf, {"reservoir": "clifton_court", "open_below_ft": -4.72}) == {"lowest_ft": -6.0,
                                                                                                "hours_below_open": 0.5}
    sv = SimpleNamespace(elements=lambda: [0.3, 0.0, 9.0, -1.5 * FT, 0.0])
    ours = operate.OurWater(SimpleNamespace(dt=900, pool_at={"clifton_court": 3}), sv)
    assert ours.res_stage("clifton_court") == pytest.approx(-1.5)
