"""Replicate dispersion estimates in cm²/s for the earlier series.

Keep probe placement groups separate. One nominally negative measurement
reflects a smaller variance downstream. It remains in every resample.
"""

import numpy as np

from fc_data import catalog
from fc_fetch import save
from fc_groups import DATA, groups
from fc_pulse import cases, moments

K_RECORDS = {
    100: [("center", 351, 358)],
    200: [("center", 106)],
    300: [("center", 522, 393, 472, 473, 476, 398)],
    400: [("center", 623, 682, 820, 842)],
    1200: [
        ("center", 94, 45, 52, 52, 54, 47, 17, 76),
        ("east-center", 56, 72, 50, 98, -7, 164, 42, 73),
        ("west-center", 123, 128, 56, 78, 69, 112, 87, 88),
    ],
    1300: [
        ("center", 182, 186, 172, 157, 92, 83, 155, 108, 92),
        ("west", 162, 157, 175, 184, 181, 168, 158, 118, 174),
        ("east", 230, 171, 174, 189, 234, 182, 244, 228, 225),
    ],
    1400: [
        ("center", 217, 181, 171, 185, 210, 139),
        ("east", 222, 211, 105, 292, 243, 158),
        ("west", 201, 189, 178, 196, 165, 168),
    ],
    1500: [
        ("center-east", 35, 60, 78, 71, 81, 72, 77, 67, 81, 73, 58, 85, 95, 72, 68, 70),
        (
            "west-east",
            58,
            92,
            74,
            87,
            69,
            77,
            80,
            66,
            75,
            73,
            77,
            80,
            79,
            72,
            72,
            92,
            70,
            72,
            83,
            56,
        ),
        (
            "center",
            69,
            78,
            67,
            71,
            63,
            82,
            74,
            74,
            96,
            64,
            70,
            71,
            83,
            74,
            84,
            85,
            74,
            60,
            68,
            86,
        ),
    ],
    1600: [
        (
            "center",
            172,
            180,
            137,
            111,
            184,
            233,
            191,
            167,
            204,
            138,
            92,
            242,
            266,
            98,
            124,
            185,
            337,
        ),
        ("west-east", 316, 332, 365, 157, 278, 319, 214, 210, 381, 218, 302, 304),
    ],
}
N = 2000


def summary(samples):
    return np.quantile(samples, [0.025, 0.5, 0.975]).tolist()


def moment(q, first, last):
    # Mirror change_of_moment_k using SI quantities. Endpoints are
    # (centroid, temporal variance). Retain negative increments.
    return (
        0.5 * q.u**2 * (last[..., 1] - first[..., 1]) / (last[..., 0] - first[..., 0])
    )


def reconstruct(q, r):
    rng = np.random.default_rng(1966 + q.key)
    averages = np.array([p.mean(0) for _, p in r])
    a, b = r[0][1], r[-1][1]
    groups_ = [
        {"distance": x, "n": len(p), "mean": m}
        for (x, p), m in zip(r, averages.tolist(), strict=True)
    ]
    endpoints = moment(q, *averages[[0, -1]])

    def draws(y):
        return rng.choice(y, (N, len(y)), axis=0).mean(1)

    boot = moment(q, draws(a), draws(b))
    samples = [
        moment(q, np.delete(a, i, axis=0).mean(0), b.mean(0)) for i in range(len(a))
    ]
    samples += [
        moment(q, a.mean(0), np.delete(b, i, axis=0).mean(0)) for i in range(len(b))
    ]
    dt = averages[-1, 0] - averages[0, 0]
    u = (r[-1][0] - r[0][0]) / dt
    reg = 0.5 * q.u**2 * np.polyfit(averages[:, 0], averages[:, 1], 1)[0]
    return {
        "samples": groups_,
        "K_printed_moment": q.moment,
        "K_preferred": q.observed,
        "K_endpoints": endpoints,
        "K_fit": reg,
        "u_endpoints": u,
        "K_tracer_speed": endpoints * (u / q.u) ** 2,
        "K_bootstrap": summary(boot),
        "K_one_omitted": [min(samples), max(samples)],
    }


def placements(q, records):
    rng = np.random.default_rng(1966 + q.key)
    out = {}
    boot = []
    for key, *cells in records:
        vals = np.array(cells) / 1e4
        samples = rng.choice(vals, (N, len(vals))).mean(1)
        out[key] = {
            "n": len(vals),
            "K": vals.mean(),
            "min": vals.min(),
            "max": vals.max(),
            "K_bootstrap": summary(samples) if len(vals) > 1 else None,
        }
        boot.append(samples)
    pooled = np.array([v for _, *g in records for v in g]) / 1e4
    avg = np.mean(boot, 0)
    assert len(pooled) == q.runs
    leave = (
        [np.delete(pooled, i).mean() for i in range(len(pooled))]
        if len(pooled) > 1
        else []
    )
    return {
        "groups": out,
        "K_printed_moment": q.moment,
        "K_pooled": pooled.mean(),
        "K_one_omitted": [min(leave), max(leave)] if leave else None,
        "K_equal_placement": np.mean([r["K"] for r in out.values()]),
        "K_bootstrap_equal_placement": summary(avg) if len(pooled) > 1 else None,
        "K_last_minus_first_bootstrap": summary(boot[-1] - boot[0])
        if len(boot) > 1
        else None,
    }


def quality():
    sections = catalog()
    assert set(sections) == set(K_RECORDS) | set(DATA) and not set(K_RECORDS) & set(
        DATA
    )
    fixed = {k: placements(sections[k], records) for k, records in K_RECORDS.items()}
    release = {k: reconstruct(sections[k], groups(k)) for k in DATA}
    curves = []
    for k, meta, t, v in cases():
        distance = meta[0]
        expected = np.array(meta[1:])
        assert any(d == distance for d, _ in groups(k))
        primary = moments(t, v)
        fine = np.linspace(t[0], t[-1], int(t[-1] - t[0]) * 50 + 1)
        interp = moments(fine, np.interp(fine, t, v))
        curves.append(
            {
                "key": k,
                "distance": distance,
                "seconds": [t[0], t[-1]],
                "points": len(t),
                "published": expected.tolist(),
                "sampled": primary.tolist(),
                "linear": interp.tolist(),
                "ratio_minus_one": (primary / expected - 1).tolist(),
            }
        )
    save(
        "support",
        {
            "total": sum(q.runs for q in sections.values()),
            "replicates": sum(sections[k].runs for k in DATA),
            "counts": {k: q.runs for k, q in sections.items()},
            "placements": fixed,
            "by_distance": release,
            "curves": curves,
        },
    )


if __name__ == "__main__":
    quality()
