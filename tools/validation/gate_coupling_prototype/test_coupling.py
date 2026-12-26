"""Native-backed port reciprocity, atomic rollback and continuation checks."""
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
import pytest

NATIVE = pytest.importorskip("fdmr_py")
if not hasattr(NATIVE.Layered, "advance_transport"):
    pytest.skip("requires the newly built layered transport feature", allow_module_level=True)

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("coupling", HERE / "coupling.py")
COUPLING = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = COUPLING
SPEC.loader.exec_module(COUPLING)
SPEC = importlib.util.spec_from_file_location("gate_coupling_run", HERE / "run.py")
RUN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUN)
PLAN = json.loads((HERE / "plan.json").read_text())


def setup(family="tide_top"):
    case = next(c for c in RUN.declarations(PLAN) if c["family"] == family and c["layers"] == 4 and c["dt_s"] == 60)
    return case, RUN.make(case)


def test_accepted_transfer_has_one_amount_and_opposite_owners():
    case, system = setup()
    before_basin = np.array([c.inventory for c in system.columns])
    before_gate = system.native_totals()
    external = RUN.external_amounts(system, case, 60)
    result = system.step(60, external, start_s=0)
    port = result["port_amounts"]
    into_basin = port[:, :, 1::2] - port[:, :, 0::2]
    after_basin = np.array([c.inventory for c in system.columns])
    # Independent ownership arithmetic, allowing only floating-point addition
    # order. The large salt inventory should not require bitwise associativity.
    np.testing.assert_allclose(after_basin, before_basin + external + into_basin,
                               rtol=4 * np.finfo(float).eps, atol=1e-14)
    np.testing.assert_allclose(system.native_totals() - before_gate,
                               -into_basin.sum(axis=(0, 1)), rtol=1e-9, atol=1e-5)
    assert np.all(result["coupling_residual"] <= system.limits)
    assert result["guess_retractions"] == 0
    assert system.time_s == 60


def test_still_columns_preserve_constant_dye():
    case, system = setup("still_homogeneous")
    system.step(60, np.zeros((2, 4, 3)))
    np.testing.assert_allclose(system.block.tracer(), case["constant_tracer_kgm3"], rtol=1e-12, atol=1e-16)
    for column in system.columns:
        np.testing.assert_allclose(column.dye(), case["constant_tracer_kgm3"], rtol=1e-12, atol=1e-16)


def test_exhausted_iteration_is_failure_and_restores_every_owner():
    case, system = setup()
    system.max_iter = 1
    system.limits[:] = 1e-24
    before = system.state_hash()
    with pytest.raises(COUPLING.CouplingFailure, match="did not converge"):
        system.step(60, RUN.external_amounts(system, case, 60))
    assert system.state_hash() == before


@pytest.mark.parametrize("dt", [0.0, -1.0, np.nan, np.inf])
def test_invalid_steps_leave_state_unchanged(dt):
    _, system = setup()
    before = system.state_hash()
    with pytest.raises(ValueError):
        system.step(dt, np.zeros((2, 4, 3)))
    assert system.state_hash() == before


def test_clock_and_external_donor_exhaustion_refuse_without_change():
    _, system = setup()
    before = system.state_hash()
    with pytest.raises(ValueError, match="clock"):
        system.step(60, np.zeros((2, 4, 3)), start_s=1)
    ext = np.zeros((2, 4, 3))
    ext[0, 0, 0] = -2 * system.columns[0].inventory[0, 0]
    with pytest.raises(ValueError, match="wet layers"):
        system.step(60, ext)
    ext[:] = np.nan
    with pytest.raises(ValueError, match="external"):
        system.step(60, ext)
    assert system.state_hash() == before


class SimulatedPanic(BaseException):
    pass


class FaultAfterAdvance:
    def __init__(self, block, fault):
        self.block, self.fault, self.changed = block, fault, False

    def __getattr__(self, name):
        return getattr(self.block, name)

    def restore(self):
        self.changed = False
        self.block.restore()

    def advance_transport(self, *args):
        result = self.block.advance_transport(*args)
        self.changed = True
        if self.fault == "panic":
            raise SimulatedPanic("native-like BaseException after mutation")
        if self.fault == "zero_steps":
            return (0, *result[1:])
        return result

    def totals(self):
        if self.changed and self.fault == "nan":
            return np.nan, np.nan
        return self.block.totals()


@pytest.mark.parametrize("fault", ["panic", "nan", "zero_steps"])
def test_every_unsuccessful_exit_restores_even_after_native_mutation(fault):
    case, system = setup()
    before = system.state_hash()
    system.block = FaultAfterAdvance(system.block, fault)
    with pytest.raises((SimulatedPanic, COUPLING.CouplingFailure)):
        system.step(60, RUN.external_amounts(system, case, 60))
    assert system.state_hash() == before


def test_in_memory_checkpoint_continuation_is_exact():
    case, system = setup()
    system.step(60, RUN.external_amounts(system, case, 60))
    copied = system.fork()
    for _ in range(3):
        a = system.step(60, RUN.external_amounts(system, case, 60))
        b = copied.step(60, RUN.external_amounts(copied, case, 60))
        np.testing.assert_array_equal(a["port_amounts"], b["port_amounts"])
        assert system.state_hash() == copied.state_hash()


def test_duplicate_or_missing_port_ownership_refused():
    _, system = setup()
    for ports in ([0, 0], [0], [1, 0]):
        with pytest.raises(ValueError, match="exactly one owner"):
            COUPLING.CoupledColumns(system.block, system.columns, port_ids=ports, tol=system.tol)


class TransferFixture:
    """A deterministic port response; each trial closes exact raw inventories.

    Initial hydraulic guess gives a brief scalar outflow. Its updated hydraulic
    guess removes that outflow; feeding its positive scalar guess back would
    overdraw the empty column. The fixture has no native transport internals.
    """
    def __init__(self, component=2, fault=None):
        self.inventory = np.array([[100.0, 100.0, 2.0]])
        self.component, self.fault = component, fault

    def areas(self):
        return self.inventory[:, :1].tolist()

    def salt_mass(self):
        return self.inventory[:, 1:2].tolist()

    def tracer_mass(self):
        return self.inventory[:, 2:3].tolist()

    def velocities(self):
        return [[0.0]]

    def flows(self):
        return [[0.0]]

    def levels(self):
        return [[float(self.inventory[0, 0]), 0.0]]

    def totals(self):
        return tuple(self.inventory[0, :2])

    def save(self):
        self.saved = self.inventory.copy()

    def restore(self):
        self.inventory = self.saved.copy()

    def advance_transport(self, dt, start, end, wind0, wind1, dye_start, dye_end):
        ports = np.zeros((1, 1, 6))
        ports[0, 0, 1] = 1.0
        k = 2 * self.component
        if self.fault == "water":
            ports[0, 0, :2] = (101.0, 0.0)
        elif self.fault == "zero_scalar":
            ports[0, 0, k] = 1.0
        elif end[0][1] == 0.0:
            ports[0, 0, k + 1] = 1.0
        else:
            concentration = end[0][3][0] if self.component == 1 else dye_end[0][0]
            ports[0, 0, k] = concentration * 100.0
        into_column = ports[:, :, 1::2] - ports[:, :, 0::2]
        self.inventory -= into_column[0]
        return 1, False, ports.sum(axis=1).tolist(), ports.tolist()


def fixture_system(component=2, fault=None, max_iter=40):
    return COUPLING.CoupledColumns(TransferFixture(component, fault),
                          [COUPLING.Column(1.0, -100.0, [[100.0, 0.0, 0.0]])],
                          port_ids=[0], max_iter=max_iter,
                          tol={"level_m": 1e-6, "interface_m": 1e-6,
                               "salinity_psu": 1e-9, "dye_kgm3": 1e-12})


@pytest.mark.parametrize("component", [1, 2])
def test_only_guess_is_retracted_and_actual_transfer_stays_unmodified(component):
    coupled = fixture_system(component)
    before_native = coupled.native_totals()
    report = coupled.step(1.0, np.zeros((1, 1, 3)))
    assert len(report["safeguards"]) == 1
    assert report["guess_retractions"] == 1
    guard = report["safeguards"][0]
    assert guard["component"] == component and guard["candidate"] < 0
    assert guard["previous_guess"] == 0.7 and guard["new_guess"] == 0
    assert np.all(report["coupling_residual"] <= coupled.limits)
    np.testing.assert_array_equal(coupled.columns[0].inventory, [[101.0, 0.0, 0.0]])
    np.testing.assert_array_equal(coupled.native_totals(), before_native - [1, 0, 0])
    np.testing.assert_array_equal(report["port_amounts"], [[[0, 1, 0, 0, 0, 0]]])


@pytest.mark.parametrize("fault,pattern", [("water", "water inventory"),
                                           ("zero_scalar", "no feasible guess retraction")])
def test_infeasible_water_or_zero_endpoint_still_refuses_and_restores(fault, pattern):
    coupled = fixture_system(fault=fault)
    before = coupled.state_hash()
    with pytest.raises(COUPLING.CouplingFailure, match=pattern):
        coupled.step(1.0, np.zeros((1, 1, 3)))
    assert coupled.state_hash() == before


def test_safeguard_does_not_extend_iteration_budget_or_commit_a_trial():
    coupled = fixture_system(max_iter=2)
    before = coupled.state_hash()
    with pytest.raises(COUPLING.CouplingFailure, match="did not converge in 2 iterations"):
        coupled.step(1.0, np.zeros((1, 1, 3)))
    assert coupled.state_hash() == before

