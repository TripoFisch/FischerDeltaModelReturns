"""Read-only transport instrumentation and independently specified analytic water."""

from __future__ import annotations

import math

import numpy as np
from fdmr_plugins.transport import MAX_SUBSTEPS, MIN_VOLUME, Network, Transport, Water


def inventory_scale(start, incoming, outgoing):
    return max(1.0, abs(start) + abs(incoming) + abs(outgoing))


def floor_inventory(block):
    """Virtual channel/pool inventory used by the solver's existing volume floor."""
    if block.net.basins:
        raise ValueError("This archived-HYDRO diagnostic does not cover flooded basins")
    return float(
        np.dot(block.c, np.maximum(block.v, MIN_VOLUME) - block.v)
        + np.dot(block.cp, np.maximum(block.vp, MIN_VOLUME) - block.vp)
    )


def junction_water_imbalance(block, water):
    """Measured-input Qout-Qin, excluding externally balanced level boundaries."""
    net = block.net
    ends = np.concatenate([-water.q_end[:, 0], water.q_end[:, 1]])
    into = np.bincount(net.end_node, np.maximum(ends, 0.0), net.nodes)
    out = np.bincount(net.end_node, np.maximum(-ends, 0.0), net.nodes)
    if water.node_inflow is not None:
        into += np.maximum(water.node_inflow, 0.0)
        out += np.maximum(-water.node_inflow, 0.0)
    if water.node_outflow is not None:
        out += water.node_outflow
    if net.pools and water.opening_flow is not None:
        into += np.bincount(
            net.open_node, np.maximum(-water.opening_flow, 0.0), net.nodes
        )
        out += np.bincount(
            net.open_node, np.maximum(water.opening_flow, 0.0), net.nodes
        )
    return np.where(net.is_boundary, 0.0, out - into)


class InstrumentedTransport(Transport):
    """Record actual step results without modifying inputs, state or algorithm."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.interval_diagnostics = []

    def step(self, water):
        start, incoming, outgoing = self.mass(), self.inn, self.out
        start_floor = floor_inventory(self)
        water_imbalance = junction_water_imbalance(self, water)
        count = super().step(water)
        end = self.mass()
        di, do = self.inn - incoming, self.out - outgoing
        residual = end - start - di + do
        junction_term = float(np.dot(water_imbalance, self.node_concentration_time))
        floor_term = start_floor - floor_inventory(self)
        unexplained = residual - junction_term - floor_term
        arrays = [self.c, self.cn, self.cp, *self.cb, self.v, self.vp, *self.vb]
        if any(not np.isfinite(a).all() or (a < -1e-8).any() for a in arrays):
            raise ValueError(
                "Nonfinite or negative physical state; no selective censoring"
            )
        scale = inventory_scale(start, di, do)
        self.interval_diagnostics.append(
            [
                count,
                water.dt / count,
                residual,
                abs(residual) / scale,
                min(a.min(initial=np.inf) for a in (self.c, self.cn, self.cp)),
                start,
                end,
                di,
                do,
                junction_term,
                floor_term,
                unexplained,
                abs(unexplained) / scale,
                float(abs(water_imbalance).max(initial=0.0)),
            ]
        )
        if count >= MAX_SUBSTEPS:
            raise ValueError(
                "Substep ceiling reached; cannot claim converged stable integration"
            )
        if abs(unexplained) / scale > 1e-8:
            raise ValueError("Per-interval unexplained EC-volume inventory failed")
        return count


def adjacent_values(block, points):
    """Endpoint cell averages, clearly distinct from node mixtures or exact points."""
    values = []
    for _, channel, x in points:
        if channel == "pool":
            values.append(block.cp[x])
        elif abs(x) <= 1e-8:
            values.append(block.c[block.net.first[channel]])
        elif abs(x - block.net.length[channel]) <= 1e-8:
            values.append(block.c[block.net.last[channel]])
        else:
            values.append(block.at(channel, x))
    return np.asarray(values)


def gaussian_average(left, right, center, sigma, initial_sigma):
    if (
        sigma <= 0
        or initial_sigma <= 0
        or np.any(np.asarray(right) <= np.asarray(left))
    ):
        raise ValueError("Positive Gaussian widths and cells required")
    erf = np.vectorize(math.erf, otypes=[float])
    return (
        initial_sigma
        * math.sqrt(math.pi / 2)
        * (
            erf((right - center) / (math.sqrt(2) * sigma))
            - erf((left - center) / (math.sqrt(2) * sigma))
        )
        / (right - left)
    )


def displacement(t, velocity, period):
    return (
        velocity
        * period
        / (2 * math.pi)
        * (1 - np.cos(2 * math.pi * np.asarray(t) / period))
    )


def reversal_knots(period, maximum_step):
    if period <= 0 or maximum_step <= 0:
        raise ValueError("Positive period and step required")
    return np.unique(np.r_[np.arange(0.0, period, maximum_step), period / 2, period])


def moments(concentration, x, volume):
    weights = np.asarray(concentration) * volume
    mass = float(weights.sum())
    if mass <= 0:
        raise ValueError("Positive tracer inventory required")
    center = float(np.sum(weights * x) / mass)
    return {
        "mass": mass,
        "centroid_m": center,
        "variance_m2": float(np.sum(weights * (x - center) ** 2) / mass),
    }


def gaussian_reversal(case, setup, cell_m, uniform=None):
    channels = case["channels"]
    net = Network(
        channels + 1,
        np.arange(channels),
        np.arange(1, channels + 1),
        np.full(channels, setup["length_m"] / channels),
        np.full(channels, case["lambda_m"]),
        boundary_nodes=[0, channels],
        cell_length=cell_m,
    )
    volume = setup["area_m2"] * net.length
    block = InstrumentedTransport(net, volume, conc=0.0 if uniform is None else uniform)
    dx = net.dx
    x = np.cumsum(dx) - dx / 2
    if uniform is None:
        block.c = gaussian_average(
            x - dx / 2,
            x + dx / 2,
            setup["gaussian_center_m"],
            setup["gaussian_sigma_m"],
            setup["gaussian_sigma_m"],
        )
    initial = block.mass()
    knots = reversal_knots(setup["period_s"], setup["outer_step_max_s"])
    movement = displacement(
        knots, setup["velocity_amplitude_m3s_per_m2"], setup["period_s"]
    )
    for i, h in enumerate(np.diff(knots)):
        q = setup["area_m2"] * (movement[i + 1] - movement[i]) / h
        block.step(
            Water(
                h,
                volume,
                np.full((channels, 2), q),
                boundary_conc=np.full(net.nodes, 0.0 if uniform is None else uniform),
            )
        )
    spread = (
        setup["gaussian_sigma_m"] ** 2
        + 2 * case["lambda_m"] * np.abs(np.diff(movement)).sum()
    )
    expected = (
        gaussian_average(
            x - dx / 2,
            x + dx / 2,
            setup["gaussian_center_m"] + movement[-1],
            math.sqrt(spread),
            setup["gaussian_sigma_m"],
        )
        if uniform is None
        else np.full(net.cells, uniform)
    )
    result = {
        "channels": channels,
        "lambda_m": case["lambda_m"],
        "cells": net.cells,
        "l1_volume_mean_error": float(
            np.sum(abs(block.c - expected) * block.v) / block.v.sum()
        ),
        "linf_error": float(abs(block.c - expected).max()),
        "inventory_residual": block.mass() - initial - block.inn + block.out,
        "normalized_inventory_residual": abs(
            block.mass() - initial - block.inn + block.out
        )
        / inventory_scale(initial, block.inn, block.out),
        "substeps_most": block.substeps,
        "actual_total_absolute_displacement_m": float(abs(np.diff(movement)).sum()),
        "analytic_variance_m2": float(spread),
        "minimum_concentration": float(block.c.min()),
    }
    if uniform is None:
        result.update(
            numerical_moments=moments(block.c, x, block.v),
            exact_cell_average_moments=moments(expected, x, block.v),
        )
    return result


def linear_junction(setup, cell_m, velocity):
    net = Network(
        3,
        [0, 1],
        [1, 2],
        [setup["length_each_m"]] * 2,
        [0.0, 0.0],
        boundary_nodes=[0, 2],
        cell_length=cell_m,
    )
    volume = setup["area_m2"] * net.length
    block = InstrumentedTransport(net, volume)
    x = np.cumsum(net.dx) - net.dx / 2
    block.c = setup["initial_intercept"] + setup["slope_per_m"] * x
    block.cn = setup["initial_intercept"] + setup["slope_per_m"] * np.array(
        [0.0, setup["length_each_m"], 2 * setup["length_each_m"]]
    )
    h = setup["duration_s"]
    bound = setup["initial_intercept"] + setup["slope_per_m"] * (
        np.array([0.0, setup["length_each_m"], 2 * setup["length_each_m"]])
        - velocity * h / 2
    )
    count = block.step(
        Water(
            h, volume, np.full((2, 2), setup["area_m2"] * velocity), boundary_conc=bound
        )
    )
    exact_end = setup["initial_intercept"] + setup["slope_per_m"] * (
        setup["length_each_m"] - velocity * h
    )
    return {
        "velocity_mps": velocity,
        "substeps": count,
        "last_substep_seconds": h / count,
        "node_value": float(block.cn[1]),
        "analytic_junction_at_record_end": exact_end,
        "node_minus_exact_end": float(block.cn[1] - exact_end),
        "upstream_end_cell": float(block.c[net.last[0]]),
        "downstream_first_cell": float(block.c[net.first[1]]),
        "note": "Smooth local linear advection; node flux reconstruction has a temporal operator, while cell averages represent different spatial support. No field timestamp is changed.",
    }
