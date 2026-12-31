"""Synthetic checks independent of the historical records."""

import numpy as np
import pytest

from excursion import DT, RULES, approved, events, fit, timestamp, travel


def test_approval_and_clock():
    assert approved("0.1", "A") == 0.1
    for code in ["", "P", "A:e", "Ice", "A, e"]:
        assert np.isnan(approved("1.", code))
    assert np.isnan(approved("Ice", "A"))
    assert (
        timestamp("2021-11-10 00:00", "PST") - timestamp("2021-11-10 00:00", "PDT")
        == 3600
    )
    with pytest.raises(ValueError):
        timestamp("2021-11-10 00:07", "PST")


def test_departure_and_reversal():
    source = np.arange(10, 15.0)
    pred, first = travel(np.ones(5), source, 2.0, 2 * DT)
    assert first == 0.5
    assert pred.tolist() == [0, 8.0, 9.0, 10.0]
    # Do not recover extra transmission by taking the absolute velocity.
    pred, first = travel(np.full(5, -1.0), source, 2.0, DT)
    assert first is None and not pred.any()
    # Require an actual measurement at or before the departure.
    pred, first = travel(np.ones(5), source, 2.0, 1.5 * DT)
    assert pred[1] == 8.0


def test_continuity_and_duration():
    a = {k: np.ones(11) for k in ("un", "us", "up", "down")}
    a["un"][[0, -1]] = -1.0
    assert len(events("early", a)[0]) == 1
    a["down"][4] = np.nan
    assert events("early", a)[1]["gap"] == 1
    a["un"][4] = np.nan
    assert not events("early", a)[0]
    assert events("early", a)[1]["unbounded"] == 2


def test_dilution_has_equal_event_weights():
    def trial(y, n):
        x = {rule: np.ones(n) for rule in RULES}
        x["hold"] *= 0
        return np.full(n, y), x, {}

    fit_data = fit([trial(0.0, 100), trial(1.0, 5)])
    assert fit_data["north"]["fraction"] == 0.5
    assert not fit_data["hold"]["identified"]
    assert fit([trial(-2.0, 9)])["north"]["fraction"] == 0
    assert fit([trial(3.0, 9)])["north"]["fraction"] == 1


def test_sign_requires_independent_support():
    from direction import favored

    rows = [
        {"source": "both", "radius_m": radius, "rho": -0.6, "fraction": 0.99}
        for radius in (2, 4, 6)
        for _ in range(8)
    ]
    assert favored(rows) == "negative east"
    assert favored(rows[:-1]) == "incomplete"
    rows[0]["rho"] = 0.6
    assert favored(rows) == "unresolved"
    rows[0]["rho"] = -0.6
    rows[9]["fraction"] = 0.5
    assert favored(rows) == "unresolved"


def test_spread_vs_independent_density_integral():
    from scipy.integrate import quad

    from front import response

    for d, lam in ((2064.0, 18.3), (2064.0, 52.0), (214.0, 344.1)):

        def density(x, d=d, lam=lam):
            return (
                d
                / np.sqrt(4 * np.pi * lam * x**3)
                * np.exp(-((x - d) ** 2) / (4 * lam * x))
            )

        at = d * np.array([0.5, 0.75, 1.0, 1.3, 2.0])
        reference = [quad(density, 0.0, a, epsabs=1e-12)[0] for a in at]
        assert response(at, d, lam) == pytest.approx(reference, abs=1e-9)
        assert response(0.0, d, lam) == 0.0
        with pytest.raises(ValueError):
            response(-1.0, d, lam)


def test_spread_conservation_causality_and_speed():
    from front import spread

    source = np.ones(30)
    u = np.full_like(source, 0.15)
    x = spread(u, source, 2000.0, 50.0)
    assert np.min(x) >= 0 and np.max(x) <= 1 and np.min(np.diff(x)) >= 0.0
    assert np.all(spread(u, 0.0 * source, 2000.0, 50.0) == 0.0)
    assert np.all(spread(0.0 * u, source, 2000.0, 50.0) == 0.0)
    # Two half-speed intervals have the same integrated distance as one full-speed interval.
    slow = spread(np.full(59, 0.075), np.ones(59), 2000.0, 50.0)
    assert x == pytest.approx(slow[1::2], abs=1e-10)
    source[15:] = 5.0
    y = spread(u, source, 2000.0, 50.0)
    assert np.allclose(x[:15], y[:15])
    assert np.max(y[15:] - x[15:]) > 0.1
    assert np.max(y) <= 5.0
    with pytest.raises(ValueError):
        spread(-u, source, 2000.0, 50.0)


def test_controls_fail_closed():
    from front import outcome

    assert not any(outcome([]).values())


def test_upper_and_lower_envelope_allow_both_instruments():
    from envelope import gaps

    x = np.array([400.0, 400.0, 400.0, 490.0])
    y = np.array([405.0, 420.0, 380.0, 490.0])

    def case(mode, a):
        return gaps(x, y, mode, [], [], a)

    assert case("current", "exact")[0].tolist() == [15.0, 0.0, 0.0]
    assert case("whole_tide", "exact")[0].tolist() == [0.0, 0.0, 0.0]
    assert case("current", "absolute5")[0].tolist() == [5.0, 0.0, 0.0]
    assert case("current", "absolute5")[1].tolist() == [0.0, 10.0, 0.0]
    assert case("current", "relative2")[0].tolist() == [0.0, 0.0, 0.0]
    assert case("current", "relative2")[1] == pytest.approx([0.0, 4.4, 0.0])
    with pytest.raises(ValueError):
        case("prior_25h", "exact")


def test_earlier_water_never_narrows_bounds():
    from envelope import gaps

    x = np.array([400.0, 400.0, 400.0, 490.0])
    y = np.array([405.0, 420.0, 380.0, 490.0])
    p = np.full(100, 410.0)
    p[4] = 430.0
    q = np.full(100, 370.0)
    assert gaps(x, y, "prior_12.5h", p, q, "exact")[0][0] == 10.0
    assert gaps(x, y, "prior_25h", p, q, "exact")[0][0] == 0.0
    assert gaps(x, y, "prior_25h", p, q, "exact")[1][1] == 20.0
    assert gaps(x, y, "both_25h", p, q, "exact")[1][1] == 0.0


def test_committed_route_and_direction():
    import csv
    import json

    from direction import favored
    from excursion import ROOT
    from front import mapped

    extracted = mapped(ROOT / "paths.json")
    assert extracted["to_gauge_m"] == pytest.approx(2064.4624, abs=0.01)
    assert extracted["effective_dispersion_m"] == pytest.approx(52.087, abs=0.01)
    with (ROOT / "stage.csv").open(encoding="utf8") as f:
        rows = [
            {
                **r,
                "radius_m": int(r["radius_m"]),
                "fraction": float(r["fraction"]),
                "rho": float(r["rho"]),
            }
            for r in csv.DictReader(f)
        ]
    assert (
        favored(rows)
        == json.loads((ROOT / "check.json").read_text())["hydraulic_sign"]
        == "negative east"
    )
    assert all(
        r["rho"] > 0 for r in rows if r["source"] == "obi" and r["radius_m"] == 4
    )


def test_covered_readings_and_fitted_coefficients():
    import csv
    import json

    from excursion import ROOT
    from front import CONTROLS

    def table(name):
        with (ROOT / name).open(encoding="utf8") as stream:
            return list(csv.DictReader(stream))

    fit = json.loads((ROOT / "front.json").read_text())
    for sign, pairs, last in [("positive", 1271, 1126), ("negative", 1224, 1009)]:
        first = json.loads((ROOT / (sign + "-summary.json")).read_text())
        assert not first["selection"]["timing_pass"]
        assert not fit[sign]["diagnosis"]["beats_registered_controls"]
        assert not fit[sign]["diagnosis"]["changing_source_indicated"]
        for label in CONTROLS:
            for key in ("identified", "fraction"):
                assert (
                    fit[sign]["coefficients"][label][key]
                    == first["coefficients"][label][key]
                )
        clocks = table(sign + "-comparison.csv")
        assert {int(r["pairs"]) for r in clocks if r["window"] == "later"} == {pairs}
        periods = table("front-" + sign + ".csv")
        assert {int(r["pairs"]) for r in periods if r["window"] == "combined"} == {last}
        losses = table("front-" + sign + "-events.csv")
        for r in periods:
            if r["window"] == "combined":
                squared = [float(q[r["rule"] + "_mse"]) for q in losses]
                assert np.sqrt(np.mean(squared)) == pytest.approx(
                    float(r["rms"]), abs=1e-5
                )
    bounds = [
        r
        for r in table("envelope.csv")
        if r["sample"] == "final"
        and r["support"] == "paired"
        and r["allowance"] == "absolute5"
    ]
    assert {int(r["readings"]) for r in bounds} == {920}
    counts = {r["assumption"]: int(r["high_events"]) for r in bounds}
    assert (counts["current"], counts["prior_25h"], counts["both_25h"]) == (16, 12, 3)
