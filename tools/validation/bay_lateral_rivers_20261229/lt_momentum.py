"""Steady lateral momentum at common stage and imposed energy slope.

Per-unit-density forces act on one metre of streamwise length. Each
cell balances gravitational force against bed drag and the difference
of stresses on its left and right faces. An internal face contributes
opposite signs to its two cells. No boundary force is hidden by a
numerical wall at the cut between a floodplain and the main channel.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from flume_geometry import Wet as TwoZones
from flume_physics import coupled, speed
from scipy.linalg import solve_banded

from lt_profiles import Wet
from lt_sources import G

WAYS = {
    "zero": 0.0,
    "weak": 0.04,
    "velocity": 0.16,
    "strong": 0.64,
    "discharge": 0.16,
    "harmonic": 0.16,
}
VARIABLE = (*WAYS,)
METHODS = ("divided", "exchange", *VARIABLE)


@dataclass
class Response:
    discharge: np.ndarray
    fraction: np.ndarray
    u: np.ndarray
    momentum: np.ndarray
    net_power: np.ndarray
    forming: np.ndarray
    iterations: int


def roughness(wet, n):
    n = np.asarray(n)
    if n.ndim == 1:
        n = np.broadcast_to(n, (len(wet.stage), 3))
    assert n.shape == (len(wet.stage), 3)
    local = n[wet.row, wet.zone]
    assert np.min(local) > 0 and np.max(local) < 1
    return local


def pair(wet, n, slope, drag):
    # Use the earlier two-zone implementation. The earlier model has a
    # single floodplain speed on both sides and a single core. Effective
    # resistance in each zone is wetted-perimeter weighted in n squared.
    bank = wet.side

    def collect(values):
        return np.column_stack(
            [wet.totals(values * (~bank)), wet.totals(values * bank)]
        )

    area = collect(wet.area)
    p = collect(wet.perimeter)
    n_local = roughness(wet, n)
    eff = np.sqrt(collect(n_local**2 * wet.perimeter) / np.where(p > 0, p, 1.0))
    face = np.zeros(len(bank))
    face[:-1] = wet.face[:-1] * (bank[:-1] != bank[1:])
    contact = wet.totals(face)
    pair = TwoZones(area, collect(wet.dx), p, contact)
    assert np.all(contact[area.min(axis=1) == 0] == 0)
    free = speed(area, p, np.where(eff > 0, eff, 1.0), slope)
    u = coupled(free, pair, drag, slope)
    v = u[wet.row, bank.astype(int)]
    ratio = np.divide(u, free, out=np.ones_like(u), where=free > 0)
    drive = G * slope * area
    defect = drive * (1.0 - ratio**2)
    residual = abs(defect.sum(axis=1)) / drive.sum(axis=1)
    power = drag * contact * abs(u[:, 0] - u[:, 1]) ** 3
    total = (area * u).sum(axis=1)
    return Response(
        total, area[:, 0] * u[:, 0] / total, v, residual, power, np.zeros(len(total)), 0
    )


def stresses(wet, slope, method):
    # Each lateral eddy requires water on both sides. The vertical
    # shadow below a ledge is an actual wall, never a momentum interface.
    d = wet.depth
    h = wet.face[:-1]
    if method == "harmonic":
        h = np.minimum(h, 2.0 * d[:-1] * d[1:] / (d[:-1] + d[1:]))
    dx = wet.dx
    viscosity = WAYS[method] * np.sqrt(G * slope * h) * h
    strength = 2.0 * viscosity / (dx[:-1] + dx[1:])
    if method == "discharge":
        return strength, d
    return strength * h, np.ones_like(d)


def strips(wet: Wet, n, slope, method):
    assert slope > 0 and wet.face[-1] == 0.0
    # W = U for a velocity-gradient stress, or W = D*U in the
    # unit-discharge comparison. Newton's tridiagonal system for W
    # has a positive diagonal, symmetric nonpositive off-diagonals
    # and a positive right hand side at every step.
    k, weight = stresses(wet, slope, method)
    n = roughness(wet, n)
    a = wet.area
    p = wet.perimeter
    q = G * slope * a
    drag = G * n * n * p * (p / a) ** (1.0 / 3.0) / (weight**2)
    x = np.sqrt(q / drag)
    diagonal = np.zeros_like(x)
    diagonal[1:] += k
    diagonal[:-1] += k
    bands = np.zeros((3, len(x)))
    bands[0, 1:] = -k
    bands[2, :-1] = -k
    total_drive = wet.totals(q)
    for i in range(50):
        friction = drag * x * x
        flux = k * (x[:-1] - x[1:])
        residual = friction - q
        residual[:-1] += flux
        residual[1:] -= flux
        norm = wet.totals(abs(residual)) / total_drive
        if norm.max() < 1.0e-9:
            break
        bands[1, :] = 2.0 * drag * x + diagonal
        x = solve_banded((1, 1), bands, q + friction, check_finite=True)
        assert np.min(x) > 0
    else:
        raise ArithmeticError("Lateral momentum convergence")
    u = x / weight
    power = np.zeros_like(x)
    power[:-1] = flux * (u[:-1] - u[1:])
    total_power = wet.totals(power)
    forming = wet.totals(np.maximum(-power, 0.0))
    supplied = wet.totals(u * q)
    work = wet.totals(u * friction) + total_power
    assert np.max(abs(work - supplied) / (total_drive * u.max())) < 2.0e-9
    if method != "discharge":
        assert np.all(power >= 0.0)
    total = wet.totals(u * a)
    fraction = wet.totals(u * a * (~wet.side)) / total
    return Response(total, fraction, u, norm, total_power, forming, i)


def response(wet, n, slope, method, drag=None):
    if method in ("divided", "exchange"):
        if method == "exchange":
            assert drag is not None
        return pair(wet, n, slope, 0.0 if method == "divided" else drag)
    return strips(wet, n, slope, method)
