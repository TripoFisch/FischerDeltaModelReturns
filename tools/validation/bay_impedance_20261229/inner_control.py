"""Interior-only shape reduction with fixed traces and an independent gradient lattice."""

from collections import Counter
from unittest.mock import patch

import numpy as np

import profile_audit as audit
from shape_controls import Smooth
from velocities import POINTS, Field, U
from wave_fields import load, lock, read, save


def grid(count):
    return (
        np.array(
            [
                [i, j, count - i - j]
                for i in range(count + 1)
                for j in range(count - i + 1)
            ],
            float,
        )
        / count
    )


def bubbles(w):
    x, y, z = np.moveaxis(w, -1, 0)
    a, b = x - z, y - z
    one = np.ones_like(x)
    polynomial = np.stack((one, a, b, a * a, a * b, b * b), axis=-1)
    return polynomial * (27 * x * y * z)[..., None]


def basis(w, g):
    # Differentiate in unconstrained barycentric coordinates. Multiply by the
    # physical coordinate derivatives only after checking all three components.
    x, y, z = w.T
    a, b = x - z, y - z
    one = np.ones_like(x)
    zero = np.zeros_like(x)
    terms = np.column_stack((one, a, b, a * a, a * b, b * b))
    first = np.column_stack((zero, one, zero, 2 * a, b, zero))
    second = np.column_stack((zero, zero, one, zero, a, 2 * b))
    deriv = np.stack((first, second, -first - second), axis=2)
    grad = 27.0 * (x * y * z)[:, None, None] * deriv
    grad += (
        27.0 * terms[:, :, None] * np.column_stack((y * z, x * z, x * y))[:, None, :]
    )
    if len(w) > 20:
        q = w[:: max(1, len(w) // 31)]
        for j in range(3):
            delta = 1.0e-6 * U[j]
            finite = (bubbles(q + delta) - bubbles(q - delta)) / (2.0e-6)
            assert np.max(abs(finite - grad[:: max(1, len(w) // 31), :, j])) < 1.0e-6
    return np.einsum("nkj,jd->nkd", grad, g)


def project(start, slope, limit):
    # At the largest violation, the current unit gradient is an outward normal
    # of the admissible ball in the four velocity derivative components.
    coefficients = np.zeros((6, 2))
    value = start.copy()
    for it in range(200):
        norms = audit.scalar_norm(value)
        i = int(np.argmax(norms))
        if norms[i] <= limit * (1.0 + 1.0e-10):
            return coefficients, it, "satisfied"
        direction = value[i] / norms[i]
        normal = slope[i] @ direction.T
        size = np.sum(normal * normal)
        if size < 1.0e-28:
            return coefficients, it, "fixed gradient"
        step = -1.10 * (norms[i] - limit) * normal / size
        coefficients += step
        value += np.einsum("kd,nkr->ndr", step, slope)
    return coefficients, 200, "limit"


class Interior(Smooth):
    def __init__(self, f, i, method):
        super().__init__(f, i, "round")
        self.extra = f.trial[method][int(i)]

    def sample(self, w, derivative=False):
        base = super().sample(w, derivative)
        shape = bubbles(w)
        increment = np.einsum(
            "nk,tkd->tnd" if w.ndim == 2 else "tnk,tkd->tnd", shape, self.extra
        )
        if not derivative:
            return base + increment
        before, after, g, s = base
        slope = basis(w, self.grad)
        s += np.einsum("nkr,tkd->tndr", slope, self.extra)
        return before, after + increment, g, s


def reductions(f, modes):
    reference = np.zeros(f.size)
    f.trial = {k: {} for k in modes}
    methods = {k: Counter() for k in modes}
    for cell in f.incident:
        t = Smooth(f, cell, "round")
        old = np.einsum("tkd,kr->tdr", t.u, t.grad)
        reference[t.usable] = np.maximum(
            reference[t.usable], audit.scalar_norm(old)[t.usable]
        )
    assert reference.min() > 0.0
    ratios = np.zeros((3, f.size))
    points = np.vstack((POINTS, grid(40)))
    for cell in f.incident:
        t = Smooth(f, cell, "round")
        slopes = basis(points, t.grad)
        # The field is identically zero on all edges.
        assert np.max(abs(bubbles(points[np.min(points, axis=1) == 0.0]))) == 0.0
        q = np.einsum("nki,nji->kj", slopes, slopes)
        for code in modes:
            f.trial[code][int(cell)] = np.zeros((f.size, 6, 2))
        # Avoid keeping velocity terms for every lattice point simultaneously.
        stack = []
        for chunk in np.array_split(points, 10):
            stack.append(t.sample(chunk, True)[3])
        values = np.concatenate(stack, axis=1)
        del stack
        mask = t.usable
        norm = audit.scalar_norm(values[mask]) / reference[mask, None]
        for j, test in enumerate((norm[:, :3], norm[:, : len(POINTS)], norm)):
            ratios[j, mask] = np.maximum(ratios[j, mask], test.max(axis=1))
        if "energy" in modes:
            b = np.einsum("nkr,tndr->tkd", slopes, values, optimize=True)
            f.trial["energy"][int(cell)][mask] = -np.einsum(
                "ij,tjd->tid", np.linalg.inv(q), b[mask]
            )
            methods["energy"]["solved"] += int(mask.sum())
        if "cap" in modes:
            bad = np.flatnonzero(mask)[norm.max(1) > 1.9]
            for ix in bad:
                x, iterations, status = project(values[ix], slopes, 1.9 * reference[ix])
                f.trial["cap"][int(cell)][ix] = x
                methods["cap"][status] += 1
                methods["cap"]["iterations"] += iterations
        del values
    return reference, {
        "original_ratio": np.max(ratios, axis=1).tolist(),
        "solver": dict(methods),
    }


def independent(f, method, count, reference):
    peak = np.zeros(f.size)
    speed = f.norm.copy()
    for cell in f.incident:
        t = Interior(f, cell, method)
        for points in np.array_split(
            grid(count), max(1, (count + 1) * (count + 2) // 160)
        ):
            _, value, _, gradient = t.sample(points, True)
            active = t.usable
            peak[active] = np.maximum(
                peak[active], audit.scalar_norm(gradient[active]).max(1)
            )
            speed[active] = np.maximum(
                speed[active], np.linalg.norm(value[active], axis=2).max(1)
            )
    return {"ratio": float(max(peak / reference)), "speed": float(max(speed / f.norm))}


def evaluate(meta, name, modes):
    f = Field(*load(meta, name))
    reference, result = reductions(f, modes)
    print(name, result, flush=True)
    for method in modes:
        with patch.object(audit, "Triangle", Interior):
            stats = audit.audit(f, method)
        first = independent(f, method, 40, reference)
        ok = stats["passes"] and first["ratio"] <= 2.0 and first["speed"] <= 1.10
        item = {"common": stats, "forty": first, "passes": ok}
        if ok:
            last = independent(f, method, 80, reference)
            item.update(
                eighty=last, passes=last["ratio"] <= 2.0 and last["speed"] <= 1.10
            )
        result[method] = item
        print(
            name,
            method,
            item["passes"],
            first,
            item.get("eighty"),
            stats["checks"],
            flush=True,
        )
    return result


def main():
    result = {"identity": lock("interior")}
    modes = ["energy", "cap"]
    first = result["trial"] = evaluate(read("wave")["trial"], "original", modes)
    carry = [k for k in modes if first[k]["passes"]]
    if carry:
        for name in ("original", "sleeve", "full"):
            result[name] = evaluate(read("reserve-" + name)["reference"], name, carry)
    save("interior", result)


if __name__ == "__main__":
    main()
