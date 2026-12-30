"""Route part of absorbed sunlight through a local finite energy reservoir."""

import hashlib
import tomllib
from pathlib import Path

import numpy as np
from fdmr_plugins.river_routing import heat

MODES = ("sedlight", "dark", "empty")
PAR = 0.5
TAU = 86400.0 / np.pi
SETTINGS = Path("regions/sf-bay-delta/places.toml")


def extinction(ssc):
    cfg = tomllib.loads(SETTINGS.read_text())["substances"]["light"]
    assert cfg["ke0"]["source"] == cfg["ke_per_ssc"]["source"] == "ref:cloern1987"
    return cfg["ke0"]["value"] + cfg["ke_per_ssc"]["value"] * ssc


def interception(area, volume, flux, k, dt):
    """Penetrating energy in joules per channel for the indicated step."""
    z = np.divide(volume, area, out=np.zeros_like(area, dtype=float), where=area > 0)
    active = (area > 0.0) & (volume > 0.0)
    return np.where(active, dt * PAR * flux * area * np.exp(-k * z), 0.0)


def balance(state, incoming, active, dt):
    """Integrate dE/dt = incoming/dt - E/tau exactly on wet cells."""
    f = -np.expm1(-dt / TAU)
    net = np.where(active, f * ((TAU / dt) * incoming - state), 0.0)
    return state + net, net


def cache(air, g, w, sections, clock, at, k, empty):
    dt = g.dt
    first = at - 7 * 86400 // dt + 1
    assert first >= 0
    state = np.zeros(len(g.channel_ids))
    if empty:
        return state
    for i in range(first, at + 1):
        area = sections.surface[i].astype(float)
        volume = w.volume[i].astype(float)
        factor = k if np.ndim(k) == 0 else k[i]
        energy = interception(
            area, volume, (1.0 - heat.ALBEDO) * air.sun[i], factor, dt
        )
        state, _ = balance(state, energy, (area > 0.0) & (volume > 0.0), dt)
    assert np.min(state) >= 0
    return state


def apply(air, g, w, sections, clock, at, k, empty):
    state = cache(air, g, w, sections, clock, at, k, empty)
    start = float(state.sum())
    old = air.step
    ledger = {
        "input": 0.0,
        "released": 0.0,
        "water": 0.0,
        "absorbed": 0.0,
        "day": 0.0,
        "night": 0.0,
    }
    cell = g.net.channel_of
    steps = 0
    max_jump = 0.0

    def update(i, tr, geometry, flow, dt):
        nonlocal state, steps, max_jump
        old(i, tr, geometry, flow, dt)
        if i <= at:
            return
        assert i == at + steps + 1 and dt == g.dt
        steps += 1
        area = geometry.surface[i].astype(float)
        volume = np.bincount(cell, tr.v, minlength=len(state))
        flux = (1.0 - heat.ALBEDO) * air.sun[i]
        factor = k if np.ndim(k) == 0 else k[i]
        received = interception(area, volume, flux, factor, dt)
        active = (area > 0.0) & (volume > 0.0)
        state, change = balance(state, received, active, dt)
        if np.min(state) < 0 or np.min(received - change) < -1.0e-6:
            raise ValueError("Nonphysical storage")
        impulse = np.divide(
            -change, volume * heat.RHO_CP, out=np.zeros_like(state), where=active
        )
        max_jump = max(max_jump, float(np.max(np.abs(impulse))))
        tr.c += impulse[cell]
        delta = float(impulse[cell] @ tr.v)
        air.transferred += delta
        ledger["input"] += float(received.sum())
        ledger["released"] += float((received - change).sum())
        ledger["water"] += delta * heat.RHO_CP
        ledger["absorbed"] += float(area[active].sum() * flux * dt)
        ledger["day" if flux > 0 else "night"] += delta * heat.RHO_CP

    def summary():
        assert steps == len(clock) - at - 1
        assert 0 <= ledger["input"] <= PAR * ledger["absorbed"]
        final = float(state.sum())
        scale = max(1.0, ledger["input"] + ledger["released"])
        residual = (
            max(
                abs(start - final - ledger["water"]),
                abs(ledger["released"] - ledger["input"] - ledger["water"]),
            )
            / scale
        )
        assert residual < 1.0e-8
        return {
            "steps": steps,
            "closure": residual,
            "maximum_step_C": max_jump,
            "initial_J": start,
            "end_J": final,
            "ledger_J": ledger,
            "tau_s": TAU,
            "settings_sha256": hashlib.sha256(SETTINGS.read_bytes()).hexdigest(),
            "bed_fraction": ledger["input"] / ledger["absorbed"],
            "change_W_m2": ledger["water"]
            / (g.dt * sections.surface[at + 1 :].sum(dtype=float)),
        }

    air.step = update
    return air, summary


def prepare(air, cfg, g, w, sections, clock, at, mode):
    assert mode in MODES
    k = extinction(25.0 if mode == "dark" else 0.0)
    return apply(air, g, w, sections, clock, at, k, mode == "empty")
