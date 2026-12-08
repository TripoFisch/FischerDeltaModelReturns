"""Verification tests for Campaign C1 solver speedups (#285) and bank-gated groyne storage (#284)."""
from __future__ import annotations

import math
import numpy as np
import fdmr_py


def test_saint_venant_workspace_single_and_multithread_bitwise_parity():
    """A 20-channel tidal network (>=16 channels to exercise std::thread::scope)
    gives exact 0.0 bitwise parity between 1-thread and 4-thread sweeps, and
    converges to machine precision with max_dz Newton step clamping."""
    n_chan = 20
    n_nodes = n_chan + 1
    sec = ([-6.0, 6.0], [80.0, 120.0], [80.0, 136.0])
    channels = [
        (i, i + 1, 1200.0, 0.026, [sec, sec, sec])
        for i in range(n_chan)
    ]
    steps = 48
    dt = 300.0
    t = np.arange(steps, dtype=float) * dt
    tide = (1.1 * np.sin(2.0 * math.pi * t / 44_714.0)).tolist()
    river = [450.0 + 50.0 * math.sin(2.0 * math.pi * k / steps) for k in range(steps)]
    initial = (
        [0.0] * n_nodes,
        [([0.0, 0.0, 0.0], [0.0, 0.0, 0.0]) for _ in range(n_chan)],
        [],
    )

    z1, q1, _, p1 = fdmr_py.saint_venant_run(
        n_nodes, channels, [], [], [], initial, dt, steps, 1, 0.6, 1e-6,
        [(0, tide)], [(n_nodes - 1, river)], [], points=True, max_dz=0.0, threads=1,
    )
    z4, q4, _, p4 = fdmr_py.saint_venant_run(
        n_nodes, channels, [], [], [], initial, dt, steps, 1, 0.6, 1e-6,
        [(0, tide)], [(n_nodes - 1, river)], [], points=True, max_dz=0.0, threads=4,
    )
    zd, qd, _, _ = fdmr_py.saint_venant_run(
        n_nodes, channels, [], [], [], initial, dt, steps, 1, 0.6, 1e-6,
        [(0, tide)], [(n_nodes - 1, river)], [], points=False, max_dz=0.15, threads=2,
    )

    assert z1 == z4
    assert q1 == q4
    assert p1 == p4
    assert np.max(np.abs(np.asarray(z1) - np.asarray(zd))) < 1e-9
    assert np.max(np.abs(np.asarray(q1) - np.asarray(qd))) < 1e-6

    # Also test stepped SaintVenant.set_solver_options
    sv = fdmr_py.SaintVenant(
        n_nodes, channels, [], [], [], initial, dt, 4, 0.6, 1e-6,
        [(0, tide[:4])], [(n_nodes - 1, river[:4])], [],
    )
    sv.set_solver_options(max_dz=0.25, threads=2)
    for _ in range(4):
        assert sv.step([], []) >= 1


def test_anderson_accelerator_speeds_up_coupled_baroclinic_strait():
    """AndersonAccelerator AA(m=3) cuts native Layered port-coupling iterations
    by >2x vs relaxed Picard while converging to the same boundary fixed point."""
    if not hasattr(fdmr_py, "Layered"):
        return

    nc, n_lay, dx_m, width, depth = 8, 4, 400.0, 1400.0, 48.0
    dt_s, n_steps = 60.0, 12
    bay_sal = [18.0, 21.0, 24.5, 27.5]
    coast_sal = [32.8, 33.1, 33.4, 33.6]
    area_bay, area_coast = 1.6e8, 4.8e8

    def _run(use_anderson: bool):
        cells = [([-depth, 10.0], [width, width], [width, width + 2 * (depth + 10.0)], dx_m) for _ in range(nc)]
        faces = [(-1, 0, dx_m * 0.5, 90.0, -1, 1)]
        faces.extend((i - 1, i, dx_m, 90.0, i - 1, i + 1) for i in range(1, nc))
        faces.append((nc - 1, -2, dx_m * 0.5, 90.0, nc - 1, -1))
        blk = fdmr_py.Layered(
            cells, faces, 2, layers=n_lay, manning=0.025, interfacial=0.001,
            dispersion=8.0, temperature=12.5, courant=0.7,
        )
        blk.set_transport_scheme("PortSplitMinmod")
        ifaces = (-depth * np.arange(1, n_lay) / n_lay).tolist()
        blk.set_still(0.0, ifaces, (0.5 * (np.array(bay_sal) + np.array(coast_sal))).tolist())
        inv = [
            np.column_stack([
                np.full(n_lay, area_bay * depth / n_lay),
                np.full(n_lay, area_bay * depth / n_lay) * np.array(bay_sal),
            ]),
            np.column_stack([
                np.full(n_lay, area_coast * depth / n_lay),
                np.full(n_lay, area_coast * depth / n_lay) * np.array(coast_sal),
            ]),
        ]
        areas = [area_bay, area_coast]

        def _bnd(col_inv, area_m2):
            v = col_inv[:, 0]
            surf = -depth + float(v.sum()) / area_m2
            zf = (surf - np.cumsum(v)[:-1] / area_m2).tolist()
            sal = (col_inv[:, 1] / v).tolist()
            return ("level", surf, zf, sal)

        total_evals = 0
        aa = fdmr_py.AndersonAccelerator(3, 0.90, 1e-13)
        lower = ([0.0, 0.0] * (2 * n_lay))
        strict = ([True, False] * (2 * n_lay))

        for st in range(n_steps):
            omega = 2.0 * math.pi / 44_714.0
            dv = area_coast * 0.85 * (math.sin(omega * (st + 1) * dt_s) - math.sin(omega * st * dt_s))
            ext = [np.zeros((n_lay, 2)), np.zeros((n_lay, 2))]
            for k in range(n_lay):
                s_e = coast_sal[k] if dv >= 0 else float(inv[1][k, 1] / inv[1][k, 0])
                ext[1][k] = [dv / n_lay, (dv / n_lay) * s_e]

            start_b = [_bnd(inv[0], areas[0]), _bnd(inv[1], areas[1])]
            guess = [inv[0] + ext[0], inv[1] + ext[1]]
            scale = np.stack([
                np.column_stack([np.maximum(inv[p][:, 0], 1.0), np.maximum(inv[p][:, 0], 1.0) * 30.0])
                for p in (0, 1)
            ]).ravel().tolist()
            blk.save()
            aa.reset()
            z_zero = [[0.0] * n_lay, [0.0] * n_lay]

            for it in range(1, 41):
                blk.restore()
                _, _, _, ltot = blk.advance_transport(
                    dt_s, start_b, [_bnd(guess[0], areas[0]), _bnd(guess[1], areas[1])],
                    (0.0, 0.0), (0.0, 0.0), z_zero, z_zero,
                )
                ports = np.asarray(ltot, dtype=float)
                into_w = ports[:, :, 1] - ports[:, :, 0]
                into_s = ports[:, :, 3] - ports[:, :, 2]
                cand = [
                    inv[p] + ext[p] + np.column_stack([into_w[p], into_s[p]])
                    for p in (0, 1)
                ]
                # Check level and salinity residuals
                z_res = max(
                    abs(_bnd(cand[p], areas[p])[1] - _bnd(guess[p], areas[p])[1])
                    for p in (0, 1)
                )
                s_res = max(
                    float(np.max(np.abs(cand[p][:, 1] / cand[p][:, 0] - guess[p][:, 1] / guess[p][:, 0])))
                    for p in (0, 1)
                )
                if z_res <= 1e-7 and s_res <= 1e-7:
                    inv = cand
                    total_evals += it
                    break

                x_vec = np.stack(guess).ravel().tolist()
                g_vec = np.stack(cand).ravel().tolist()
                if use_anderson:
                    nxt, _ = aa.propose_bounded(x_vec, g_vec, scale, 0.70, lower, strict)
                    arr = np.asarray(nxt, dtype=float).reshape(2, n_lay, 2)
                else:
                    arr = 0.30 * np.stack(guess) + 0.70 * np.stack(cand)
                guess = [arr[0], arr[1]]
            else:
                raise AssertionError("coupler failed to converge")

        return total_evals, _bnd(inv[0], areas[0])[1], np.asarray(blk.salinities())

    ev_pic, zb_pic, sal_pic = _run(use_anderson=False)
    ev_aa, zb_aa, sal_aa = _run(use_anderson=True)
    assert ev_aa * 2 <= ev_pic, f"expected >=2x fewer evals: AA={ev_aa} vs Picard={ev_pic}"
    assert abs(zb_aa - zb_pic) < 1e-6
    assert float(np.max(np.abs(sal_aa - sal_pic))) < 1e-6


def test_reach_arrivals_bank_storage_detailed_balance_and_peak_lead():
    """Bank-gated 2-zone dead-zone storage preserves the (1 + beta) L / U centroid lag
    while letting mid-channel core parcels carry an earlier peak than 1-lane uniform storage."""
    n_parcels = 12_000
    releases = [0.0] * n_parcels
    length = 60_000.0
    u = 1.0
    width = 200.0
    eps = 0.15
    beta = 0.25
    exchange = 6e-6
    dt = 60.0
    t_end = 1_600_000.0

    arr_uniform = np.asarray(
        fdmr_py.reach_arrivals_bank_storage(
            releases, length, u, width, eps, beta, exchange, 1.0, False, dt, t_end, 42
        )
    )
    arr_bank = np.asarray(
        fdmr_py.reach_arrivals_bank_storage(
            releases, length, u, width, eps, beta, exchange, 0.12, False, dt, t_end, 42
        )
    )
    arr_uniform = arr_uniform[np.isfinite(arr_uniform)]
    arr_bank = arr_bank[np.isfinite(arr_bank)]
    assert len(arr_uniform) == n_parcels
    assert len(arr_bank) == n_parcels

    expected_mean = (1.0 + beta) * length / u
    assert abs(float(arr_uniform.mean()) - expected_mean) / expected_mean < 0.03
    assert abs(float(arr_bank.mean()) - expected_mean) / expected_mean < 0.03

    # Leading 10th percentile arrives earlier when storage is restricted to near-bank groyne strips
    assert float(np.percentile(arr_bank, 10)) < float(np.percentile(arr_uniform, 10))
