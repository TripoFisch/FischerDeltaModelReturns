"""Workbook rows, SI units, and explicit separation of measured and unavailable fields."""

from dataclasses import dataclass, replace

import numpy as np

from rp_sources import save, workbook

WIDTH = 0.8
GRADE = 0.005
G = 9.81
RANGES = {
    "lab": (2, 176),
    "skip_parallel": (177, 443),
    "steep": (444, 467),
    "no_slope": (468, 634),
    "mixed": (635, 693),
    "no_roughness": (694, 723),
}


@dataclass(frozen=True)
class Data:
    row: np.ndarray
    group: np.ndarray
    q: np.ndarray
    s: np.ndarray
    h: np.ndarray
    r: np.ndarray
    u: np.ndarray
    us: np.ndarray
    u_us: np.ndarray
    d: np.ndarray
    line: np.ndarray
    bed: np.ndarray
    sub: np.ndarray
    line_sub: np.ndarray
    bed_sub: np.ndarray

    def __len__(self):
        return len(self.row)

    def take(self, key):
        return Data(**{k: v[key] for k, v in vars(self).items()})

    def grade(self):
        return replace(self, s=np.full(len(self), GRADE))

    def radius(self):
        return replace(self, h=self.r.copy())


def rows():
    book = workbook()
    assert book.sheetnames == ["Data"]
    data = list(book.active.values)
    book.close()
    assert list(data[0][:14]) == [
        "Q (m3/s)",
        "Slope ( / )",
        "Depth (m)",
        "R (m)",
        "U (m/s)",
        "U*",
        "U/U*",
        None,
        "D84 (m)",
        "std_out_2d",
        "std_out_3d",
        "d/D84",
        "d/std_2d",
        "d/std_3d",
    ]
    assert len(data) == 723
    x = np.array([r[:14] for r in data[1:]], dtype=float)
    # Fixed boundaries follow the preregistered missing-field intervals.
    out = {}
    for key, (lo, hi) in RANGES.items():
        row = np.arange(lo, hi + 1)
        q, j, h, r, u, us, ratio, _, d, line, bed, b, c, e = x[row - 2].T
        g = np.zeros(len(q), int)
        if key == "lab":
            assert (
                np.isfinite([q, j, h, r, u, us, d, line, bed]).all()
                and np.min([q, j, h, r, u, us, d, line, bed]) > 0
            )
            np.testing.assert_allclose(q / (h * u), WIDTH, rtol=1.0e-9)
            np.testing.assert_allclose(r, WIDTH * h / (WIDTH + 2 * h), rtol=1.0e-9)
            np.testing.assert_allclose(us, np.sqrt(G * r * j), rtol=1.0e-9)
            np.testing.assert_allclose(
                (b, c, e), [r / d, r / line, r / bed], rtol=1.0e-9
            )
            g = np.cumsum(np.r_[True, np.diff(bed) != 0])
            assert g[-1] == len(np.unique(bed)) == 44
            np.testing.assert_equal(g, np.cumsum(np.r_[True, np.diff(q) > 0]))
            assert list(np.bincount(g)) == [0] + [4] * 10 + [3] + [4] * 33
        out[key] = Data(row, g, q, j, h, r, u, us, ratio, d, line, bed, b, c, e)
    return out


def subsets(data):
    lab = data["lab"]
    g = lab.group
    return {
        "reference": lab.take(g <= 2),
        "fit": lab.take(g <= 11),
        "test": lab.take(g > 11),
        "block_A": lab.take((g > 11) & (g <= 20)),
        "block_B": lab.take((g > 20) & (g <= 26)),
        "block_C": lab.take(g > 26),
    }


def describe(v):
    x = v[np.isfinite(v)]
    return {
        "n": len(x),
        "positive": int(np.sum(x > 0)),
        "range": [min(x), max(x)] if len(x) else None,
    }


def gap(x, y):
    ok = np.isfinite(x + y) & (y > 0)
    z = abs(x[ok] / y[ok] - 1)
    return {
        "n": int(ok.sum()),
        "above_one_percent": int((z > 0.01).sum()),
        "maximum": float(np.max(z)) if len(z) else None,
    }


def audit(data):
    report = {}
    for key, value in data.items():
        info = {name: describe(v) for name, v in vars(value).items()}
        discrepancies = {
            "recorded_ratio_vs_U_over_Ustar": gap(value.u_us, value.u / value.us),
            "shear_velocity_vs_slope_radius": gap(
                value.us, np.sqrt(G * value.r * value.s)
            ),
            "radius_over_D84": gap(value.sub, value.r / value.d),
            "radius_over_line": gap(value.line_sub, value.r / value.line),
            "radius_over_bed": gap(value.bed_sub, value.r / value.bed),
        }
        report[key] = {
            "rows": RANGES[key],
            "information": info,
            "discrepancies": discrepancies,
        }
        print(key, len(value), [v["above_one_percent"] for v in discrepancies.values()])
    lab = data["lab"]
    groups = []
    for group in np.unique(lab.group):
        v = lab.take(lab.group == group)
        groups.append(
            {
                "setup": group,
                "start": int(v.row[0]),
                "end": int(v.row[-1]),
                "n": len(v),
                "D84_values": len(np.unique(v.d)),
                "bed_spreads": len(np.unique(v.bed)),
                "line_spreads": len(np.unique(v.line)),
                "role": "development" if group <= 11 else "test",
            }
        )
    save(
        "schema",
        {
            "observed": report,
            "setups": groups,
            "paper_counts": {
                "new_flume": 176,
                "other_flume_and_field": 291,
                "vegetation_table": 265,
                "text_total": 793,
            },
            "workbook_counts": {name: len(v) for name, v in data.items()},
        },
    )


if __name__ == "__main__":
    audit(rows())
