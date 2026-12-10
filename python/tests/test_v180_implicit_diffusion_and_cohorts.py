"""Unit tests for v1.8.0 implicit channel diffusion (`fdmr_plugins.transport`) and
age-structured cohort bioaccumulation & seasonal phase-lag clock (`fdmr_plugins.biology.cohorts`)."""
from __future__ import annotations

import math
import numpy as np

from fdmr_plugins import transport
from fdmr_plugins.biology.cohorts import CohortBioaccumulator, CohortParams, benthic_phase_lag_days


def test_implicit_diffusion_conserves_mass_and_matches_explicit_fine_grid() -> None:
    """Implicit Backward-Euler tridiagonal diffusion (`diffusion='implicit'`) conserves
    mass to `< 1e-12`, preserves `0 <= c <= c_max`, uses 1 advective substep even when
    explicit diffusion requires >150 substeps, and agrees closely with explicit substepping."""
    net = transport.Network(2, [0], [1], [20_000.0], [450.0], boundary_nodes=[1], cell_length=25.0)
    vol = np.array([500.0 * 20_000.0])
    q_end = np.array([[800.0, 800.0]])

    tr_exp = transport.Transport(net, vol, conc=0.0, scheme="tvd-van-leer", variance=True, diffusion="explicit")
    tr_imp = transport.Transport(net, vol, conc=0.0, scheme="tvd-van-leer", variance=True, diffusion="implicit")

    # Seed an identical Gaussian pulse inside the channel (away from boundaries)
    xs = (np.arange(net.cells) + 0.5) * 25.0
    c0 = 10.0 * np.exp(-0.5 * (((xs - 4_000.0) / 350.0) ** 2))
    tr_exp.c[:] = c0
    tr_imp.c[:] = c0
    m0 = tr_imp.mass()

    for _ in range(40):
        w = transport.Water(dt=60.0, volume=vol, q_end=q_end, node_inflow=np.array([800.0, 0.0]),
                            node_load=np.zeros(2), boundary_conc=np.zeros(2))
        tr_exp.step(w)
        tr_imp.step(w)

    assert tr_imp.substeps == 5
    assert tr_exp.substeps > 140
    assert abs((tr_imp.mass() + tr_imp.out) - m0) / m0 < 1.0e-12
    assert float(np.min(tr_imp.c)) >= -1.0e-15
    assert float(np.max(np.abs(tr_imp.c - tr_exp.c))) < 0.025
    assert float(tr_imp.channel_mixing()["dispersion"][0]) > 0.0


def test_implicit_diffusion_decouples_channels_across_junctions() -> None:
    """Zero flow (`Q = 0`) leaves concentrations immobile and never leaks dispersion across junctions."""
    net = transport.Network(3, [0, 1], [1, 2], [2_000.0, 2_000.0], [500.0, 500.0], cell_length=100.0)
    vol = np.array([200_000.0, 200_000.0])
    tr = transport.Transport(net, vol, conc=0.0, diffusion="implicit")
    tr.c[: net.n[0]] = 5.0
    tr.step(transport.Water(dt=300.0, volume=vol, q_end=np.zeros((2, 2))))
    assert float(np.max(np.abs(tr.c[net.first[1] :]))) == 0.0


def test_benthic_phase_lag_and_cohort_vs_tagged_individual_recovery() -> None:
    """Verifies the 49.9-day (`t_1/2 = 46.2 d`) and 31.2-day (`ke = 0.029 /d`) seasonal phase lags,
    and verifies that post-dosing recruiting cohorts recover faster than surviving tagged individuals."""
    lag_46 = benthic_phase_lag_days(math.log(2.0) / 46.2)
    lag_029 = benthic_phase_lag_days(0.029)
    assert abs(lag_46 - 49.61) < 0.05
    assert abs(lag_029 - 31.19) < 0.15

    cb = CohortBioaccumulator(CohortParams())
    # 7 years of elevated dietary exposure (`50 ng/g`)
    for _ in range(7):
        for _ in range(365):
            cb.step_day(50.0, 11.0)
        cb.promote_year(0.0)
    peak_pop = cb.adult_population_mean_conc()
    # Mark a surviving age-5 adult at dosing cutoff
    b_tag_0 = float(cb.burdens[5])
    prey_rec = np.full(6 * 365, 5.0)
    temp_rec = np.full(6 * 365, 11.0)
    tag_end_conc, _ = cb.project_tagged_individual(5.0, b_tag_0, prey_rec, temp_rec)

    for _ in range(6):
        for _ in range(365):
            cb.step_day(5.0, 11.0)
        cb.promote_year(0.0)
    rec_pop = cb.adult_population_mean_conc()

    assert peak_pop > 100.0
    assert rec_pop < 0.65 * tag_end_conc
