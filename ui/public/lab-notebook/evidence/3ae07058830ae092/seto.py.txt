"""Reproduce scale and late-inventory bounds from three distinct Seto archives."""

import math
from pathlib import Path
import csv

DAY = 24 * 3600
m2 = 12.4206 * 3600
cycles = 365.25 * DAY / m2


def write(label, rows):
    with Path(__file__).with_name("seto-" + label + ".csv").open("w", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


a = []
for dx, dz in [(2000, 159), (50000, 500), (100000, 1000)]:
    clock = dx / math.sqrt(dz)
    a.append(
        dict(
            horizontal=dx,
            vertical=dz,
            clock=clock,
            seconds_per_M2=m2 / clock,
            hours_28s=28.2 * clock / 3600 if dx == 2000 else "",
            hours_85s=84.6 * clock / 3600 if dx == 2000 else "",
        )
    )
write("scales", a)

# Throughflow with newly supplied water and perfectly mixed effluent.
# The interior and the exterior swept zone in series have an effective
# exchange K = g*r/(g+r), with contact conductance g and replacement r.
# No throughflow is required to change K. Infinite renewal removes r.
rows = []
for still, active in [(460, 350), (455, 355), (465, 345), (435, 375), (485, 325)]:
    a = math.log(2) / still
    b = math.log(2) / active
    for label, v in (
        ("enclosed", 881.5 - 88.7 - 197 - 19.5),
        ("two_channels_removed", 881.5 - 88.7 - 197),
        ("reference_total", 881.5),
    ):
        z = 350 / (v * cycles)
        # An example with interior contact twice the larger rate, and
        # another with weaker restriction. Neither identifies r uniquely.
        for factor in [2, 10]:
            g = factor * b
            r1 = a * g / (g - a)
            r2 = b * g / (g - b)
            assert abs(1 / (1 / g + 1 / r2) - b) < 1e-14
            rows.append(
                dict(
                    still=still,
                    circulation=active,
                    mask=label,
                    km3=v,
                    still_loss=-math.expm1(-a),
                    circulation_loss=-math.expm1(-b),
                    percent_rate_change=100 * (b / a - 1),
                    contact=factor,
                    renewal_ratio=r2 / r1,
                    delta_km3yr=(b - a) * v * cycles,
                    throughflow_km3yr=350,
                    via_clean_inflow=math.log(2) / (b + z),
                    throughflow_only=math.log(2) / z,
                    uniform_offshore=still,
                )
            )
write("contrast", rows)
print(rows[0], a, b, len(rows))
