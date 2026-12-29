"""Hydraulic limits, Froude scaling and actual river-model checks."""

import numpy as np
from fdmr_plugins.river_routing import model

from flume_geometry import BANK, shape
from flume_measurements import MYERS, PRIMARY, ROUGH
from flume_physics import Params, conserved, flux, speed
from flume_sources import save


def routed(q, geometry, length=50.0, spacing=1.0):
    # A uniform, one-gauge channel has no imposed gradients. Each row is
    # a separate steady test. A travel lag must not mix neighboring rows.
    # Build a separate steady solution for every measured discharge.
    areas = []
    velocities = []
    for flow in q:
        gauge = model.GaugeRecord(0.0, geometry, [float(flow)])
        field = model.build(length, [gauge], 0, 1, element_m=spacing)
        a = np.array(field.area[0])
        v = np.array(field.velocity[0])
        volume = sum(field.volume(0, k) for k in range(len(field.elements)))
        np.testing.assert_allclose(a, geometry.area(float(flow)), rtol=1.0e-12)
        np.testing.assert_allclose(v * a, flow, rtol=1.0e-12)
        assert np.isclose(volume, length * a[0], rtol=1.0e-12, atol=0)
        areas.append(a[0])
        velocities.append(v[0])
    return np.array(areas), np.array(velocities)


def limits():
    p = Params(0.01, 0.027, 0.045)
    length = 20.0
    output = {}
    for label in (*PRIMARY, *MYERS):
        sec = shape(label)
        alt = sec.scaled(length)
        hmax = 0.125 if label in MYERS else 0.305
        h = np.linspace(0.005, hmax, 301)
        if label not in MYERS:
            h = np.r_[h, BANK - 1.0e-8, BANK, BANK + 1.0e-8]
        wet = sec.wet(h)
        zero = sec.wet(np.array([0.0]))
        rough = label in ROUGH
        total, residual = conserved(sec, h, p)
        assert max(total, residual) < 1.0e-12
        row = {"force_balance": total, "subsection_balance": residual}
        for kind in ("single", "wall", "divided", "exchange"):
            q = flux(wet, p, rough, sec.slope, kind)
            assert np.all(q >= 0) and flux(zero, p, rough, sec.slope, kind)[0] == 0
            big = flux(
                alt.wet(h * length),
                Params(p.main * length ** (1 / 6), p.bench * length ** (1 / 6), p.drag),
                rough,
                sec.slope,
                kind,
            )
            diff = np.max(np.abs(big / (q * length**2.5) - 1))
            row[kind + "_scale"] = diff
            assert diff < 1.0e-9
        no = Params(p.main, p.bench, 0.0)
        zero_drag = flux(wet, no, rough, sec.slope)
        np.testing.assert_allclose(
            zero_drag, flux(wet, p, rough, sec.slope, "divided"), rtol=1.0e-12
        )
        if label not in MYERS:
            area = wet.area.sum(1)
            width = wet.width.sum(1)
            assert np.all(area > 0)
            assert area[-1] > area[-2] > area[-3]
            row["bench_width_jump"] = width[-1] - width[-3]
            row["stage_area_inverse"] = np.max(abs(sec.level(area) - h))
            assert row["stage_area_inverse"] < 1.0e-10
            if label == "A4":
                a = (1.5 + h) * h
                per = 1.5 + 2 * h * np.sqrt(2.0)
                np.testing.assert_allclose(
                    zero_drag, a * speed(a, per, p.main, sec.slope), rtol=1.0e-12
                )
            if label == "A8":
                a = 1.5 * h
                per = 1.5 + 2 * h
                m = h <= BANK
                np.testing.assert_allclose(
                    zero_drag[m],
                    (a * speed(a, per, p.main, sec.slope))[m],
                    rtol=1.0e-12,
                )
        output[label] = row
    fixed = model.ChannelShape(1.3, 0.7, 1.5, 0.4, 1.0, 1.0, 20)
    q = np.array([0.019, 0.022, 0.2, 1.16])
    ref = np.stack(routed(q, fixed))
    errors = []
    for spacing in (0.125, 0.5, 5.0, 1000.0):
        v = np.stack(routed(q, fixed, spacing=spacing))
        errors.append(np.max(abs(v - ref)))
    assert max(errors) < 1.0e-12
    save("limits", {"cross_sections": output, "spacing_errors": errors})
    print(max(v["force_balance"] for v in output.values()), max(errors))


if __name__ == "__main__":
    limits()
