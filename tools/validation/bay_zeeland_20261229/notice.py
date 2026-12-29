"""One retrospective Pia mechanism test. This never controls a real barrier."""

from unittest.mock import patch

import numpy as np
import zeenetwork
from barrier import CASES
from extract import stamp
from fdmr_plugins import open_network as native
from fdmr_plugins.open_network.rules import SurgeBarrier
from zeedata import BOUT, CALENDAR, TARGETS, calendar, utc
from zeescore import assess, metrics

import branches
from effective import EFFECTIVE
from harness import development, previous, save
from trials import retain

ISSUE = stamp("2023-12-21T09:11")
PEAK = stamp("2023-12-21T20:50")
NOTICE = {"issued_s": ISSUE, "peak_s": PEAK, "level_m": 3.20}
DURATION = 75 * 60
LEVEL = 1.0
GATES = ("current", "geometry", "effective")
NETWORKS = ("original", "braid")
ORIGINAL = zeenetwork.drive
BRAID = ("braid", 0, 1, 1500)
ALERT = ("2023-12-20", "2023-12-21", "2023-12-21T20:50")


class FallingWidth:
    def __init__(self, barrier):
        self.base = barrier
        self.first = None
        self.first_sealed = None
        self.reopened = None

    @property
    def closings(self):
        return self.base.closings

    def settings(self, t, node_z, levels, gate):
        values = self.base.settings(t, node_z, levels, gate)
        if self.base.shut:
            if self.first is None:
                self.first = t
            progress = (t - self.base.shut_since_t) / DURATION
            if progress < 1.0:
                c = self.base.cfg
                values = [
                    1.0,
                    float(c["width_m"]) * (1.0 - progress),
                    float(c["sill"]),
                    self.base.open_height_m,
                    1.0,
                    self.base.open_coef,
                    self.base.open_coef,
                    1.0,
                    1.0,
                ]
            elif self.first_sealed is None:
                self.first_sealed = t
        elif self.first_sealed is not None and self.reopened is None:
            self.reopened = t
        return values


def attach(d, ix, lead, slow):
    gate = d.gates[ix]
    if lead is not None:
        assert DURATION <= lead <= 6 * 3600 and ISSUE <= PEAK - lead
        cfg = {
            **gate.cfg,
            "peak_warnings": [NOTICE],
            "warning_level_m": 3.0,
            "warning_lead_s": lead,
        }
        rule = SurgeBarrier(cfg)
        assert rule.warnings == [(PEAK - lead, PEAK)]
        gate.rule = FallingWidth(rule) if slow else rule
    return gate.rule


def exterior_history(exterior):
    t, z, _ok = exterior
    eligible = t < ISSUE
    t = t[eligible]
    z = z[eligible]
    assert t[-1] == ISSUE - 60 and np.all(np.diff(t) == 600)
    seconds = np.arange(t[-1], PEAK + 1, 600)
    assert seconds[-1] == PEAK
    base = seconds - 2 * 12.4206 * 3600.0
    assert base.min() >= t.min() and base.max() < t.max()
    current = np.interp(base, t, z)
    correction = np.linspace(
        z[-1] - current[0], NOTICE["level_m"] - current[-1], len(seconds)
    )
    predicted = current + correction
    assert (
        abs(predicted[0] - z[-1]) < 1.0e-12
        and abs(predicted[-1] - NOTICE["level_m"]) < 1.0e-12
    )
    # Limit the schedule constructor to the estimated interval. No interior data.
    clock = np.r_[t, seconds[1:]]
    signal = np.r_[z, predicted[1:]]
    return {BOUT: (clock, signal, np.zeros_like(clock, dtype=bool))}, {
        "last_measurement": utc(t[-1]),
        "notice": NOTICE,
        "notice_time": utc(ISSUE),
        "notice_peak": utc(PEAK),
        "previous_cycle_lookup_min": utc(base.min()),
        "previous_cycle_lookup_max": utc(base.max() + 600),
        "future_ten_minute_clock": [utc(t) for t in seconds],
        "estimated_exterior_m": predicted.tolist(),
        "target_at_stavenisse_m": LEVEL,
    }


def schedule(name, gate, inputs):
    assert set(inputs) == {BOUT}
    data = []
    with patch.dict(CALENDAR, {"alert": ALERT}):
        for lead in range(6 * 3600, DURATION - 1, -15 * 60):
            if name == "braid":
                channels, pools = branches.scenario("braid", 0, 1500)

                def mutation(cfg, b, channels=channels, pools=pools):
                    branches.install(cfg, b, channels, pools)
            else:
                mutation = None
            opening = EFFECTIVE if gate == "effective" else CASES[gate]
            d, ix = ORIGINAL("alert", inputs, 300, opening, mutation)
            rule = attach(d, ix, lead, True)
            assert d.run.t0 + 86400 < ISSUE and d.run.t0 + d.run.steps * 300 == PEAK
            sim = native.simulate(d, channels=False)
            assert int(sim["times"][-1]) == PEAK and len(sim["stations"]) == 3
            z = sim["stations"]["stavenisse"][-1]
            data.append(
                {
                    "lead_s": lead,
                    "inferred_start": utc(PEAK - lead),
                    "estimated_stavenisse_at_peak_m": z,
                    "distance_to_published_target_m": abs(z - LEVEL),
                    "closures": rule.closings,
                    "starts_as_expected": bool(rule.first == PEAK - lead),
                    "fully_closed": bool(rule.first_sealed is not None),
                }
            )
    assert len(data) == 20
    eligible = [
        item
        for item in data
        if item["starts_as_expected"] and item["fully_closed"] and item["closures"] == 1
    ]
    if not eligible:
        raise RuntimeError(f"no closure in reconstructed exterior trace: {name} {gate}")
    choice = min(eligible, key=lambda x: x["distance_to_published_target_m"])
    return {"choices": data, "choice": choice}


def play(series, name, gate, mode, step, lead):
    objects = []

    def altered(*args, **kwargs):
        d, ix = ORIGINAL(*args, **kwargs)
        active = None if mode == "stage" else lead if mode == "target" else 3 * 3600
        objects.append(attach(d, ix, active, mode in ("rate", "target")))
        return d, ix

    with (
        patch.object(zeenetwork, "drive", altered),
        patch.object(branches, "drive", altered),
    ):
        if name == "braid":
            sim = branches.run("pia", series, step, gate, BRAID)
        else:
            opening = EFFECTIVE if gate == "effective" else CASES[gate]
            sim = zeenetwork.run("pia", series, step, opening)
    [settings] = objects
    result = assess("pia", series, sim)
    h = result["hydraulics"] = sim["info"]
    if isinstance(settings, FallingWidth):
        h.update(
            motion_begins=utc(settings.first) if settings.first else None,
            fully_closed=utc(settings.first_sealed) if settings.first_sealed else None,
            reopened=utc(settings.reopened) if settings.reopened else None,
        )
    else:
        h["motion_begins"] = h["first_closed"]
        h["fully_closed"] = h["first_closed"]
        shut = np.flatnonzero(sim["closed"])
        h["reopened"] = utc(sim["times"][shut[-1]] + step) if len(shut) else None
    if h["motion_begins"]:
        h["delay_from_reference_min"] = (
            stamp(h["motion_begins"]) - stamp("2023-12-21T19:20")
        ) / 60.0
    failures = []
    reference = previous("pia", step, "current")
    for k in TARGETS:
        t, z, _ = series[k]
        mask = (t >= calendar("pia")[1]) & (t <= calendar("pia")[2])
        times = t[mask]
        idx = np.searchsorted(sim["times"], times)
        assert np.array_equal(times, sim["times"][idx])
        result["stations"][k]["fully_closed"] = metrics(
            times, z[mask], sim["stages"][k][idx], sim["closed"][idx]
        )
        for clock in ("paired", "both_00"):
            old = reference["stations"][k][clock]
            now = result["stations"][k][clock]
            assert old["n"] == now["n"]
            if now["rmse"] >= old["rmse"]:
                failures.append([k, clock])
    ok = (
        h["starts"] == 1 and h["fully_closed"] is not None and h["reopened"] is not None
    )
    ok = ok and h["max_abs_flow_shut_m3s"] < 0.01 and h["worst_signed_power_w"] >= -1.0
    ok = (
        ok
        and h["net_storage_fraction_prism"] < 0.001
        and h["exterior_left_held_hours"] == 0.0
    )
    result["health"] = bool(ok)
    result["fails_to_improve"] = failures
    return sim, result


def main():
    data = development("pia")
    past, summary = exterior_history(data[BOUT])
    selections = {f"{n}_{g}": schedule(n, g, past) for n in NETWORKS for g in GATES}
    save("prior-notice", {"forcing": summary, "schedules": selections})
    for step in (300, 150):
        table = {}
        for name in NETWORKS:
            for gate in GATES:
                lead = selections[f"{name}_{gate}"]["choice"]["lead_s"]
                for mode in ("stage", "alert", "rate", "target"):
                    label = f"{name}_{gate}_{mode}"
                    try:
                        sim, stats = play(data, name, gate, mode, step, lead)
                    except (RuntimeError, AssertionError, ValueError) as err:
                        table[label] = {"failure": str(err), "type": type(err).__name__}
                        print("unsupported", label, str(err)[:90], flush=True)
                        continue
                    retain(f"notice-{step}-{label}", sim)
                    table[label] = stats
                    info = stats["hydraulics"]
                    print(
                        step,
                        label,
                        round(stats["mean_rmse"]["paired"], 4),
                        info["motion_begins"],
                        info["reopened"],
                        not stats["fails_to_improve"],
                        flush=True,
                    )
        save(f"notice-{step}", table)


if __name__ == "__main__":
    main()
