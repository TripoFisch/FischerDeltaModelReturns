"""Two fixed edge-shape alternatives using an exactly zero-moment bubble."""

from unittest.mock import patch

import numpy as np

import profile_audit as audit
from velocities import E, Field, Triangle
from wave_fields import load, lock, read, save


def minimum():
    x, w = np.polynomial.legendre.leggauss(6)
    # s=(1+x)/2. The shape derivatives below are with respect to s.
    d2 = -x
    d4 = x - 2 * x**3
    d6 = 2 * x**3 - 3 * x**5
    residual = d6 - (3.0 / 7.0) * d4
    denominator = (w * residual) @ residual
    return -np.array([(w * d2) @ residual, (w * d4) @ residual]) / denominator


class Smooth(Triangle):
    def __init__(self, f, i, method):
        super().__init__(f, i, "quartic")
        if method == "round":
            self.six = -1.75 * (self.two + self.four)
            assert abs(self.two + self.four + (4.0 / 7.0) * self.six).max() < 1.0e-10
        elif method == "energy":
            a, b = minimum()
            self.six = a * self.two + b * self.four
        elif method == "quartic":
            self.six = np.zeros_like(self.two)
        else:
            raise ValueError(method)

    def sample(self, w, derivative=False):
        base = super().sample(w, derivative)
        a, b = E.T
        prod = w[..., a] * w[..., b]
        d = w[..., a] - w[..., b]
        polynomial = d**4 - (3.0 / 7.0) * d**2
        shape = prod * polynomial
        add = np.einsum(
            "tpk,tkd->tpd" if w.ndim == 3 else "pk,tkd->tpd", shape, self.six
        )
        if not derivative:
            return base + add
        before, after, g, gradient = base
        p = w[:, a, None] * self.grad[b] + w[:, b, None] * self.grad[a]
        r = (4 * d**3 - (6.0 / 7.0) * d)[:, :, None] * (self.grad[a] - self.grad[b])
        ds = p * polynomial[:, :, None] + prod[:, :, None] * r
        gradient += np.einsum("pkr,tkd->tpdr", ds, self.six)
        return before, after + add, g, gradient


def evaluate(meta, name, methods):
    grid, src, series = load(meta, name)
    field = Field(grid, src, series)
    result = {}
    with patch.object(audit, "Triangle", Smooth):
        for method in methods:
            row = result[method] = audit.audit(field, method)
            print(name, method, row["max_gradient_ratio"], row["checks"], flush=True)
    return result


def main():
    r = {"identity": lock("shear"), "weights": minimum().tolist()}
    r["development"] = evaluate(
        read("wave")["trial"], "original", ("quartic", "round", "energy")
    )
    assert r["development"]["quartic"] == read("trial")["cases"]["original"]["quartic"]
    carry = [k for k, v in r["development"].items() if v["passes"]]
    if carry:
        for name in ("original", "sleeve", "full"):
            r[name] = evaluate(read("reserve-" + name)["reference"], name, carry)
    save("shear", r)


if __name__ == "__main__":
    main()
