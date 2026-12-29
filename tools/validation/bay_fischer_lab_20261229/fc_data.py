"""Measured geometry and tracer parameters from CaltechTHESIS 9180, 1966.

Only the quantities used here are transcribed. See methods.md for page
numbers and for the different support of bed and cross-section shear.
"""

from dataclasses import dataclass
from math import sqrt

from fc_fetch import save

# Printed cm, s and consistent derived units until conversion in catalog().
# Surface width, depth, mean speed, reported shear, kappa (if known),
# moment K, primary K, published scaled K, runs, probes per section, PDF page.
SHORT = 10.5 * 2.54
STANDARD = 33.5 * 2.54
LONG = 110.0  # PDF p99 states this nominal width
RECT = {
    100: (SHORT, 11.6, 37.6, 4.28, None, 355, 355, 19.0, 2, 1, 114),
    200: (SHORT, 5.18, 19.4, 3.94, None, 106, 106, 8.7, 1, 1, 114),
    300: (LONG, 16.6, 36.2, 3.86, None, 456, 456, 10.5, 6, 1, 116),
    400: (LONG, 22.9, 48.9, 4.52, None, 742, 742, 12.0, 4, 1, 116),
    1200: (STANDARD, 4.6, 32.3, 1.51, 0.37, 72, 72, 11.5, 24, 1, 94),
    1300: (STANDARD, 9.05, 29.9, 1.29, 0.35, 169, 169, 17.6, 27, 1, 95),
    1400: (STANDARD, 13.7, 26.2, 1.12, 0.35, 191, 191, 16.4, 18, 1, 96),
    1500: (STANDARD, 6.5, 19.4, 1.03, 0.36, 74, 74, 12.7, 56, 2, 97),
    1600: (STANDARD, 6.4, 22.0, 1.40, None, 231, 231, 30.0, 29, 2, 130),
    2300: (LONG, 13.9, 24.2, 2.65, 0.33, 578, 580, 21.4, 12, 5, 122),
    2400: (LONG, 9.4, 21.2, 3.08, 0.34, 427, 430, 18.5, 11, 6, 123),
    2500: (LONG, 18.4, 22.2, 2.59, 0.37, 626, 630, 21.4, 10, 6, 124),
    2600: (LONG, 6.9, 26.9, 1.36, 0.35, 117, 120, 14.1, 18, 5, 103),
    2700: (LONG, 12.8, 36.2, 1.62, 0.39, 236, 240, 14.0, 8, 6, 104),
}
# Effective width from 2 l, depth, hydraulic radius, mean speed, total
# shear, velocity variance, moment K, primary K, scaled K, published
# resolved prediction, runs, page, physical insert width at bottom.
TRAP = {
    2800: (40.0, 3.5, 2.9, 25.1, 2.02, 105, 2220, 1230, 210.0, 1307, 10, 140, 38.1),
    2900: (43.0, 4.7, 3.7, 45.4, 3.59, 343, 3170, 2530, 190.0, 2513, 10, 142, 38.1),
    3000: (40.0, 3.5, 2.9, 45.1, 3.51, 503, 5590, 4150, 410.0, 3711, 8, 144, 38.1),
    3100: (34.0, 3.5, 2.9, 44.4, 3.48, 329, 4080, 2500, 250.0, 2503, 8, 146, 31.75),
    3200: (33.0, 2.1, 1.9, 45.3, 3.28, 453, 5650, 4000, 640.0, 4496, 7, 148, 31.75),
    # Table 34 open width, radius computed independently from Table 11 slope.
    3300: (
        39.0,
        3.4,
        2.49**2 / (981.0 * 0.00218),
        48.3,
        2.49,
        67.5,
        282,
        282,
        39.0,
        203,
        10,
        110,
        31.75,
    ),
    3400: (19.0, 2.1, 1.7, 46.1, 3.88, 469, 2540, 2200, 330.0, 1661, 9, 150, 19.05),
}


@dataclass(frozen=True)
class Section:
    key: int
    family: str
    w: float
    d: float
    r: float
    u: float
    star: float
    overall: float
    kappa: float | None
    variance: float | None
    moment: float
    observed: float
    original_ratio: float
    thesis: float | None
    runs: int
    probes: int
    page: int

    def tau(self):
        if self.variance is not None:
            return 0.30 * (self.w * 0.5) ** 2 / (self.r * self.overall)
        if self.kappa is None:
            return None
        return 0.404 * self.d / (self.kappa * self.star)


def catalog():
    result = {}
    for k, (w, d, u, star, kappa, m, obs, ratio, n, p, page) in RECT.items():
        r = w * d / (w + 2 * d)
        family = (
            "sand"
            if k < 1000
            else "narrowing"
            if k == 1600
            else "stones"
            if 2300 <= k <= 2500
            else "smooth"
        )
        total = star * sqrt(r / d) if family in ("sand", "stones") else star
        result[k] = Section(
            k,
            family,
            w / 100,
            d / 100,
            r / 100,
            u / 100,
            star / 100,
            total / 100,
            kappa,
            None,
            m / 1e4,
            obs / 1e4,
            ratio,
            None,
            n,
            p,
            page,
        )
    for k, (w, d, r, u, star, var, m, obs, ratio, theory, n, page, _) in TRAP.items():
        result[k] = Section(
            k,
            "slopes" if k == 3300 else "banks",
            w / 100,
            d / 100,
            r / 100,
            u / 100,
            star / 100,
            star / 100,
            None,
            var / 1e4,
            m / 1e4,
            obs / 1e4,
            ratio,
            theory / 1e4,
            n,
            4 if k == 3300 else 6,
            page,
        )
    assert (
        len(result) == 21
        and len(
            [v for v in result.values() if v.family in ("sand", "smooth", "stones")]
        )
        == 13
    )
    return result


if __name__ == "__main__":
    from dataclasses import asdict

    save("geometry", {k: asdict(q) for k, q in catalog().items()})
