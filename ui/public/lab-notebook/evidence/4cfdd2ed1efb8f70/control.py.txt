"""Manufactured controls for conservative face updates, recorded independently."""

import numpy as np
from crest import DAM, DEPTH, Config, Faces, G, bed, integrated_bed, raise_state, shear


def motion():
    trials = {}
    for regime, u in (("subcritical", 0.1), ("supercritical", 1.5)):
        dz = 0.01
        ref = 0.05
        q = ref * u
        energy = ref + 0.5 * u * u / G
        # Independently solve the head polynomial, using both physical roots.
        roots = np.roots([1.0, -(energy - dz), 0.0, q * q / (2 * G)])
        valid = sorted(v.real for v in roots if abs(v.imag) < 1e-11 and v.real > 0)
        assert len(valid) == 2
        elevated = max(valid) if regime == "subcritical" else min(valid)
        z = np.zeros(80)
        z[30:50] = dz
        h0 = np.where(z > 0, elevated, ref)
        q0 = np.full_like(z, q)
        for head in (False, True):
            faces = Faces(z, Config(head=head))
            h, m = h0.copy(), q0.copy()
            net = 0.0
            for _ in range(100):
                h, m, delta = faces.step(h, m, 0.001, 0.0, boundary="through")
                net += 0.001 * delta
                assert min(h) > 0.0 and np.isfinite(m).all()
            err = float(abs(h - h0).max())
            flow = float(abs(m - q0).max())
            assert abs(0.01 * (h - h0).sum() + net) < 1e-12
            if head:
                assert err < 1e-11 and flow < 1e-11 and faces.fallback == 0
            trials[regime + ("_head" if head else "_base")] = {
                "max_depth_difference_m": err,
                "max_discharge_per_width_difference_m2s": flow,
            }
    return trials


def controls():
    report = motion()
    max_depth = max_q = 0.0
    for dx in (0.02, 0.01, 0.005):
        x = (np.arange(round(6.0 / dx)) + 0.5) * dx
        for z in [bed(x, 0.075), integrated_bed(x, dx, 0.075)]:
            for level in (0.15, 0.03):
                c = Config(lift=0.12, drag=True, head=True, dx=dx)
                faces = Faces(z, c)
                h0 = np.maximum(0.0, level - z)
                h = h0.copy()
                q = np.zeros_like(z)
                for i in range(100):
                    h, q, f = faces.step(
                        h, q, 0.1 * dx, i * 0.1 * dx, boundary="closed"
                    )
                    assert f == 0 and min(h) >= -1e-14
                max_depth = max(max_depth, float(abs(h - h0).max()))
                max_q = max(max_q, float(abs(q).max()))
            # Completely blocked initial gate keeps a sharp discontinuity stationary.
            h0 = np.where(x < DAM, DEPTH, 0.0)
            faces = Faces(z, Config(lift=0.12, dx=dx, head=True))
            h, q, flux = faces.step(h0, np.zeros_like(h0), 0.1 * dx, 0.0)
            assert np.array_equal(h, h0) and abs(q).max() < 1e-12 and flux == 0.0
    assert max_depth < 1e-10 and max_q < 1e-10
    # A step that exhausts the available head cannot use the moving branch.
    _, _, ok, fallback, _ = raise_state(
        np.array([0.01]), np.array([0.4]), np.array([0.03])
    )
    assert (ok, fallback) == (0, 1)
    h = np.array([1e-5, 0.01, 0.1])
    q = np.array([1e-8, 0.005, 0.3])
    dq = shear(h, q, 0.001)
    assert np.array_equal(dq, -shear(h, -q, 0.001)) and np.all((dq > 0) & (dq < q))
    report["rest"] = {
        "max_depth_change_m": max_depth,
        "max_discharge_change_m2s": max_q,
    }
    return report


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    print(controls())
