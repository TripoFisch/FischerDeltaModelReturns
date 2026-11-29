"""DWR's operating rules (DSM2's OPERATING_RULE language) as our own (#120):
the rule language reads as DSM2 reads it, and rules fire, conflict, ramp
and leave their settings following their targets as DSM2's oprule library
does (fdmr_plugins.dsm2.oprule)."""

import pytest

from fdmr_plugins.dsm2 import oprule


class Model:
    """A stand-in for the water: a stage the test sets, a series, a clock."""

    def __init__(self):
        self.time, self.dt, self.stage = oprule.pst_seconds("01JAN2020"), 300, 0.0
        self.series = {"op": 0.5, "h": 4.0}

    def ts(self, name):
        return self.series[name]

    def has(self, kind, x):
        return kind == "channel" or x in self.series

    def length(self, ch):
        return 1000.0

    def chan_stage(self, ch, d):
        return self.stage

    def chan_flow(self, ch, d):
        return 10.0

    def chan_vel(self, ch, d):
        return -0.2

    def input_flow(self, name):
        return 7.0


def setup():
    V = oprule.Variable
    v = {("gate_install", "g"): V("install", 1.0, False), ("ext_flow", "q"): V("q", 0.0, True,
         oprule.Node(lambda m: m.input_flow("q"), True))}
    for d in ("weir", "pipe"):
        for key in ("gate_width", "gate_elev", "gate_height", "gate_nduplicate"):
            v[(key, "g", d)] = V(key, 1.0, True, oprule.const(1.0))
        for direction in ("to_node", "from_node"):
            v[("gate_op", "g", d, direction)] = V("op", 1.0, True, oprule.const(1.0))
            v[("gate_coef", "g", d, direction)] = V("coef", 0.6, False)
    m = Model()
    return oprule.Rules(v, m), m, v


def step(rules, m, n=1):
    for _ in range(n):
        m.time += m.dt
        rules.before_step()
        rules.after_step()


def test_a_rule_that_stays_true_starts_once_and_its_setting_then_follows_its_target():
    rules, m, v = setup()
    rules.add("op", "SET gate_op(gate=g, device=weir, direction=to_node) TO ts(name=op)", "TRUE")
    rules.add("coef", "SET gate_coef(gate=g, device=weir, direction=to_node) TO ts(name=h)/2 + 0.75", "TRUE")
    step(rules, m)  # fired, acting from the next step
    assert v[("gate_op", "g", "weir", "to_node")].value == 1.0
    step(rules, m, 3)  # the second waits for the first (the same device), then runs
    m.series.update(op=0.25, h=8.0)
    step(rules, m)
    # The operation is sourced: it follows the series. The coefficient is not:
    # it keeps the value set once, from the series as it was then (DSM2's
    # gate_coef is not time-dependent).
    assert v[("gate_op", "g", "weir", "to_node")].value == 0.25
    assert v[("gate_coef", "g", "weir", "to_node")].value == pytest.approx(4.0 / 2 + 0.75)


def test_a_ramp_moves_its_setting_linearly_over_its_time():
    rules, m, v = setup()
    rules.add("close", "SET gate_coef(gate=g, device=pipe, direction=from_node) TO 0.0 RAMP 60 MIN", "TRUE")
    step(rules, m)
    seen = []
    for _ in range(13):
        step(rules, m)
        seen.append(v[("gate_coef", "g", "pipe", "from_node")].value)
    assert seen[:12] == pytest.approx([0.6 * (1 - k / 12) for k in range(1, 13)])
    assert seen[12] == 0.0 and not rules.running()


def test_a_rule_on_a_device_another_rule_is_ramping_is_put_off_until_it_is_done():
    rules, m, v = setup()
    rules.add("a", "SET gate_coef(gate=g, device=weir, direction=from_node) TO 0.0 RAMP 10 MIN", "TRUE")
    rules.add("b", "SET gate_coef(gate=g, device=weir, direction=to_node) TO 0.0 RAMP 10 MIN", "TRUE")
    rules.add("c", "SET gate_coef(gate=g, device=pipe, direction=to_node) TO 0.0", "TRUE")
    step(rules, m)
    assert rules.running() == ["a", "c"]  # b conflicts with a (the same device); c does not
    step(rules, m, 2)  # a ramps over two steps and is done
    assert v[("gate_coef", "g", "weir", "from_node")].value == 0.0
    assert v[("gate_coef", "g", "weir", "to_node")].value == 0.6
    assert rules.running() == ["b"]
    step(rules, m, 2)
    assert v[("gate_coef", "g", "weir", "to_node")].value == 0.0


def test_a_flow_switched_by_stage_holds_between_its_two_thresholds():
    rules, m, v = setup()
    rules.add("off", "SET ext_flow(name=q) TO 0.0", "chan_stage(channel=185, dist=0) <= 2.0")
    rules.add("on", "SET ext_flow(name=q) TO -1*ts(name=h)", "chan_stage(channel=185, dist=0) >2.2")
    seen = []
    for stage in (2.1, 2.3, 2.1, 2.1, 1.9, 2.1, 2.1, 2.3, 2.1):
        m.stage = stage
        step(rules, m)
        seen.append(v[("ext_flow", "q")].value)
    # Until a rule first sets it, it follows its own input; a rule fired on
    # one step's water acts from the next step.
    assert seen == [7.0, 7.0, -4.0, -4.0, -4.0, 0.0, 0.0, 0.0, -4.0]


def test_dwrs_written_forms_read_as_dsm2_reads_them():
    rules, m, v = setup()
    rules.define("calc", "ts(name=op) < 0")
    rules.define("dh_open", "(chan_stage(channel=1,dist=600) - chan_stage(channel=2,dist=0)) > 0.3")
    rules.define("near_zero", "(ts(name=op)) < 0.0001 AND (ts(name=op)) > -0.0001")
    rules.add("both", "SET gate_op(gate=g,device=weir,direction=from_node) TO ts(name=op)/2 WHILE "
              "SET gate_op(gate=g,device=weir,direction=to_node) TO ts(name=op)/2", "TRUE")
    rules.add("later", "SET gate_install(gate=g) TO 0.0", "DATETIME >= 01JAN2020 00:15")
    rules.add("calc", "SET gate_op(gate=g,device=pipe,direction=to_node) TO MIN2(ts(name=h)/(chan_stage(channel=3,dist=0)+13.2), 1)*0.8",
              "(dh_open AND calc) OR (near_zero)")
    m.series["op"] = 0.0  # near zero: the last rule fires
    step(rules, m, 2)
    assert v[("gate_op", "g", "weir", "from_node")].value == 0.0 == v[("gate_op", "g", "weir", "to_node")].value
    assert v[("gate_op", "g", "pipe", "to_node")].value == pytest.approx(4.0 / 13.2 * 0.8)
    assert v[("gate_install", "g")].value == 1.0
    step(rules, m, 2)  # 00:15 reached on the third step; set on the fourth
    assert v[("gate_install", "g")].value == 0.0
    n = oprule.Parser("-2^2 + 3 * -1", rules).number()
    assert n(m) == -7.0


@pytest.mark.parametrize("text", ["PREDICT(ts(name=op), LINEAR, 30 MIN) > 1", "ACCUMULATE(ts(name=op), 0) > 1",
                                  "ts(name=nothing) > 1", "chan_stage(channel=1, dist=5000) > 1"])
def test_what_no_dwr_rule_uses_or_the_model_lacks_is_refused(text):
    rules, m, v = setup()
    with pytest.raises(oprule.RuleError):
        rules.add("x", "SET gate_install(gate=g) TO 0.0", text)
