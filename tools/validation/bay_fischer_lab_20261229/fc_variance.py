"""Independent contact points on Figure 21b. Do not use the dashed curve."""

import numpy as np

from fc_data import catalog
from fc_fetch import save
from fc_groups import groups
from fc_pulse import moments
from fc_repeat import moment, summary

# Approximate centers of printed circles in one scan crop.
TICKS = np.array([69, 179, 294, 413, 529, 646, 769, 886, 1004, 1122, 1240, 1358, 1478])
RAW = [
    (
        (91, 729),
        (103, 717),
        (115, 651),
        (127, 538),
        (139, 378),
        (151, 232),
        (162, 187),
        (174, 189),
        (185, 229),
        (195, 312),
        (207, 419),
        (219, 505),
        (229, 561),
        (241, 608),
        (251, 649),
        (274, 700),
        (295, 715),
        (321, 722),
        (346, 725),
        (366, 726),
        (392, 727),
    ),
    (
        (463, 727),
        (485, 723),
        (511, 674),
        (534, 568),
        (558, 400),
        (581, 258),
        (605, 260),
        (628, 328),
        (652, 421),
        (674, 502),
        (700, 573),
        (724, 626),
        (747, 661),
        (770, 685),
        (795, 705),
        (816, 715),
        (842, 722),
        (864, 725),
        (888, 729),
    ),
    (
        (911, 724),
        (936, 695),
        (961, 623),
        (984, 502),
        (1007, 357),
        (1031, 242),
        (1055, 169),
        (1079, 180),
        (1102, 237),
        (1125, 312),
        (1149, 390),
        (1172, 466),
        (1196, 534),
        (1219, 587),
        (1266, 657),
        (1312, 696),
        (1358, 715),
        (1407, 725),
        (1453, 727),
    ),
]


def samples(xy, origin=0, threshold=0):
    x, y = np.array(xy).T
    t = np.interp(x, TICKS, np.arange(15, 76, 5))
    c = np.maximum(0, 728 - 2 * (x - TICKS[0]) / (TICKS[-1] - TICKS[0]) + origin - y)
    c[c < c.max() * threshold] = 0
    return t, c


def assess(q, xys=RAW, origin=0, threshold=0):
    geom = np.array([moments(*samples(xy, origin, threshold))[1:] for xy in xys])
    k = moment(q, geom[0], geom[-1])
    return geom, k


def check():
    q = catalog()[3300]
    printed = []
    for _, r in groups(q.key):
        printed.append(r.mean(0))
    p = np.array(printed)
    derived, k = assess(q)
    rng = np.random.default_rng(3300)
    st = []
    for _ in range(2000):
        xy = [p0 + rng.uniform(-2, 2, np.shape(p0)) for p0 in RAW]
        g, v = assess(q, xy, rng.uniform(-1, 1))
        st.append([*g[:, 1], v])
    sensitivity = np.array(st)
    save(
        "variance",
        {
            "table11_replicate_mean_t_var": p.tolist(),
            "figure21b_t_var": derived.tolist(),
            "table11_to_figure_variance_ratio": (p[:, 1] / derived[:, 1]).tolist(),
            "figure21b_variance_sensitivity": [summary(v) for v in sensitivity.T[:3]],
            "printed_K": q.observed,
            "moment_K_literal": moment(q, p[0], p[-1]),
            "moment_K_divided_by_ten": moment(q, p[0], p[-1]) / 10,
            "figure21b_K": k,
            "figure21b_last_pair_K": moment(q, derived[1], derived[2]),
            "figure21b_K_thresholds": {
                str(f): assess(q, threshold=f)[1] for f in (0.002, 0.005, 0.01, 0.02)
            },
            "figure21b_K_sensitivity": summary(sensitivity[:, -1]),
        },
    )


if __name__ == "__main__":
    check()
