"""Hand-read transverse patterns from the Caltech figures.

These are estimates from a raster scan, not original instrument files.
See methods.md for crop scales and physical conversions.
"""

from dataclasses import dataclass

import numpy as np

from fc_data import TRAP, catalog

# Figure 21a and Figures 39a through 44a. The outer x locations of
# the paired contour boundaries give total span for each speed.
# Four slices from surface to bed at 1/8,3/8,5/8,7/8 of maximum depth.
# Outer border, speeds in cm/s, then active-water borders and nested
# contour crossings. Approximate very weak and unresolved extreme cells
# by a half contour increment. Smooth case has no rock margin.
TRANSECTS = {
    2800: (
        (94, 1270),
        (15, 20, 25, 30, 35),
        [
            (
                (180, 1130),
                [(258, 1084), (292, 1056), (309, 1012), (354, 964), (411, 900)],
            ),
            (
                (208, 1128),
                [(243, 1076), (272, 1064), (300, 1019), (350, 968), (430, 891)],
            ),
            (
                (239, 1116),
                [(239, 1079), (271, 1065), (307, 1009), (366, 953), (485, 861)],
            ),
            ((241, 1105), [(252, 1082), (301, 1045), (392, 975), (497, 897)]),
        ],
    ),
    2900: (
        (113, 1207),
        (30, 40, 50, 60, 65),
        [
            ((216, 1088), [(309, 970), (352, 938), (395, 895), (464, 844), (492, 801)]),
            (
                (228, 1088),
                [(295, 1003), (330, 968), (365, 926), (458, 855), (498, 787)],
            ),
            ((261, 1044), [(311, 1005), (343, 966), (388, 902), (495, 839)]),
            ((271, 1040), [(354, 970), (402, 916), (529, 797)]),
        ],
    ),
    3000: (
        (69, 1284),
        (20, 30, 40, 50, 60, 70),
        [
            (
                (177, 1139),
                [
                    (265, 1100),
                    (284, 1055),
                    (326, 1016),
                    (359, 965),
                    (401, 924),
                    (466, 843),
                ],
            ),
            (
                (178, 1134),
                [
                    (242, 1104),
                    (257, 1066),
                    (289, 1032),
                    (342, 986),
                    (398, 917),
                    (512, 819),
                ],
            ),
            (
                (203, 1120),
                [(242, 1103), (258, 1065), (302, 1024), (359, 970), (437, 879)],
            ),
            ((202, 1118), [(264, 1082), (315, 1031), (381, 996), (503, 871)]),
        ],
    ),
    3100: (
        (159, 1221),
        (30, 40, 50, 60),
        [
            ((305, 1065), [(379, 1013), (414, 967), (451, 930), (515, 861)]),
            ((328, 1050), [(358, 1041), (392, 985), (444, 939), (514, 862)]),
            ((332, 1056), [(356, 1040), (398, 980), (454, 932)]),
            ((323, 1060), [(371, 971), (451, 925)]),
        ],
    ),
    3200: (
        (194, 1183),
        (20, 30, 40, 50, 60, 70),
        [
            (
                (289, 1081),
                [
                    (331, 1046),
                    (358, 1024),
                    (393, 991),
                    (413, 951),
                    (450, 927),
                    (587, 766),
                ],
            ),
            (
                (291, 1077),
                [(317, 1050), (345, 1031), (380, 997), (416, 948), (482, 911)],
            ),
            (
                (294, 1070),
                [(308, 1049), (335, 1027), (380, 995), (427, 940), (535, 866)],
            ),
            ((299, 1058), [(310, 1040), (359, 1009), (404, 980), (483, 913)]),
        ],
    ),
    3300: (
        (124, 1180),
        (30, 35, 40, 45, 50),
        [
            (
                (124, 1180),
                [(151, 1148), (173, 1120), (201, 1091), (240, 1044), (407, 891)],
            ),
            (
                (124, 1180),
                [(163, 1130), (187, 1104), (216, 1072), (264, 1037), (544, 786)],
            ),
            ((124, 1180), [(183, 1102), (206, 1083), (244, 1056), (390, 901)]),
            ((124, 1180), [(210, 1088), (247, 1051), (501, 796)]),
        ],
    ),
    3400: (
        (59, 1297),
        (20, 30, 40, 50, 60, 70, 75),
        [
            (
                (220, 1128),
                [
                    (259, 1049),
                    (310, 1049),
                    (353, 996),
                    (393, 956),
                    (432, 930),
                    (497, 868),
                    (586, 795),
                ],
            ),
            (
                (242, 1105),
                [
                    (247, 1074),
                    (279, 1074),
                    (317, 1039),
                    (357, 1002),
                    (413, 949),
                    (495, 869),
                ],
            ),
            (
                (245, 1094),
                [
                    (247, 1083),
                    (266, 1083),
                    (301, 1054),
                    (344, 1029),
                    (428, 948),
                    (570, 864),
                ],
            ),
            (
                (250, 1091),
                [(256, 1060), (291, 1060), (330, 1030), (393, 1001), (504, 847)],
            ),
        ],
    ),
}

# Figure 61, station, bed depth, then 4 equal local-depth slices
# in feet and ft/s. Renton Junction on the Green-Duwamish.
RENTON = np.array(
    [
        (62.5, 0, 0, 0, 0, 0),
        (65, 2.2, 0.1, 0.1, 0.1, 0.08),
        (67.5, 2.8, 0.17, 0.15, 0.14, 0.11),
        (70, 3.3, 0.31, 0.32, 0.32, 0.22),
        (72.5, 3.55, 0.46, 0.45, 0.4, 0.29),
        (75, 3.9, 0.6, 0.62, 0.61, 0.43),
        (77.5, 4.1, 0.69, 0.7, 0.68, 0.45),
        (80, 4.15, 0.86, 0.87, 0.84, 0.58),
        (82.5, 4.15, 1, 1, 0.93, 0.61),
        (85, 4.2, 1.13, 1.09, 1.08, 0.76),
        (87.5, 4.25, 1.22, 1.12, 0.99, 0.69),
        (90, 4.35, 1.22, 1.02, 0.91, 0.73),
        (92.5, 4.6, 1.23, 1.16, 1.02, 0.78),
        (95, 4.85, 1.24, 1.23, 1.14, 0.84),
        (97.5, 5, 1.26, 1.24, 1.14, 0.81),
        (100, 5.15, 1.31, 1.31, 1.17, 0.91),
        (102.5, 5.05, 1.4, 1.36, 1.23, 0.84),
        (105, 4.9, 1.52, 1.45, 1.24, 0.86),
        (107.5, 5.25, 1.57, 1.46, 1.24, 0.86),
        (110, 5.65, 1.58, 1.45, 1.29, 0.85),
        (112.5, 6.18, 1.44, 1.42, 1.3, 0.98),
        (115, 6.62, 1.43, 1.37, 1.3, 0.92),
        (117.5, 7.1, 1.46, 1.39, 1.35, 0.98),
        (120, 7.5, 1.43, 1.34, 1.29, 0.85),
        (122.5, 7.2, 1.2, 1.17, 1.13, 0.63),
        (125, 6.9, 0.83, 0.81, 0.81, 0.65),
        (127.5, 5.69, 0.51, 0.54, 0.47, 0.31),
        (130, 4.37, 0.17, 0.17, 0.17, 0.13),
        (132.5, 2.51, 0.1, 0.1, 0.08, 0.06),
        (135, 0, 0, 0, 0, 0),
    ]
)


@dataclass(frozen=True)
class Strips:
    dx: float
    depth: np.ndarray
    u: np.ndarray
    star: float
    raw_u: float
    raw_variance: float
    open_fraction: np.ndarray

    def w(self):
        return len(self.u) * self.dx

    def mean(self, y):
        return np.average(y, weights=self.depth)

    def mean_u(self):
        return self.mean(self.u)

    def variance(self):
        return self.mean((self.u - self.mean_u()) ** 2)

    def discharge(self):
        return np.sum(self.depth * self.u) * self.dx


def flume(k, n=64, porosity=0.20, shift=0.0, normalize=True, match=False):
    # Discretize the symmetric half section. Include the drawing's
    # complete insert and rock, distinguishing it from effective 2*l.
    q = catalog()[k]
    edges, speeds, slices = TRANSECTS[k]
    lens = edges[1] - edges[0]
    half = TRAP[k][-1] / 200 + q.d
    x = half * (np.arange(n) + 0.5) / n
    h = np.minimum(half - x, q.d)
    # Equal local-depth averaging, sampling each measured span at its
    # fraction of the full depth without extrapolating below the bed.
    field = (np.arange(24) + 0.5)[:, None] / 24 * h / q.d
    y = field * 4 - 0.5
    bands = []
    borders = []
    for outer, contours in slices:
        gap = 5 if k in (2800, 3300) else 10
        # Merge contours whose outer span cannot be resolved.
        knots = np.array([(b - a) / lens for a, b in contours])
        assert np.all(np.diff(knots) < 0)
        s = np.array(speeds[: len(knots)], float)
        left = s[0] - 0.5 * gap
        right = s[-1] + 0.5 * (s[-1] - s[-2])
        bands.append(
            np.interp(x / half, knots[::-1], s[::-1], left=right, right=left) / 100
        )
        borders.append((outer[1] - outer[0]) / lens * half)
    i = np.arange(n)
    lo = np.floor(y).astype(int)
    w = y - lo
    data = np.array(bands)
    v = (1 - w) * data[lo.clip(0, 3), i] + w * data[(lo + 1).clip(0, 3), i]
    edge = np.interp(y, np.arange(4), borders)
    # Cell fractions for a partially resolved stone boundary.
    f = np.clip(0.5 + (edge + shift - x) / (half / n), 0, 1)
    if k == 3300:
        f = np.ones_like(f)
    wet = f + (1 - f) * porosity
    areas = wet * h
    slow = (1 - f) * porosity * 0.03
    raw_u = np.sum((v * f + slow) * h) / np.sum(areas)
    raw_var = np.sum(
        (f * (v - raw_u) ** 2 + (1 - f) * porosity * (0.03 - raw_u) ** 2) * h
    ) / np.sum(areas)
    if match:
        # Upper-shear sensitivity. Constrain the measured *total*
        # variance here while preserving positive local speeds, area,
        # discharge and the author's 3 cm/s pore convention.
        from scipy.optimize import brentq

        assert normalize

        def test(power):
            transformed = (v / q.u) ** power
            adjusted = (
                transformed
                * (q.u * np.sum(areas) - np.sum(slow * h))
                / np.sum(transformed * f * h)
            )
            return (
                np.sum(
                    (f * (adjusted - q.u) ** 2 + (1 - f) * porosity * (0.03 - q.u) ** 2)
                    * h
                )
                / np.sum(areas)
                - q.variance
            )

        v = (v / q.u) ** brentq(test, 0.001, 8)
    scale = (
        (q.u * np.sum(areas) - np.sum(slow * h)) / np.sum(v * f * h)
        if normalize
        else 1.0
    )
    speed = np.sum((v * scale * f + slow) * h, axis=0) / np.sum(areas, axis=0)

    def mirror(a):
        return np.r_[a[::-1], a]

    return Strips(
        half / n,
        mirror(areas.mean(0)),
        mirror(speed),
        q.star,
        raw_u,
        raw_var,
        mirror(f.mean(0)),
    )


def renton(n=29, depth_scale=1.0, contrast=1.0, shear=1.0):
    # Match the documented integration support 62.5 to 135 ft.
    x = 62.5 + (np.arange(n) + 0.5) * 72.5 / n
    h = np.interp(x, RENTON[:, 0], RENTON[:, 1]) * 0.3048 * depth_scale
    layers = np.stack([np.interp(x, RENTON[:, 0], v) for v in RENTON[:, 2:].T]) * 0.3048
    u = layers.mean(0)
    mean = np.average(u, weights=h)
    v = (layers - mean) * contrast + mean
    return Strips(
        72.5 * 0.3048 / n,
        h,
        v.mean(0),
        0.161 * 0.3048 * shear,
        mean,
        np.average(np.mean((v - mean) ** 2, 0), weights=h),
        np.ones(n),
    )
