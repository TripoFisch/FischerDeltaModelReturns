"""Direct-rain and solar-latent constraints, conditional on fixed thermal and catchment areas."""

from datetime import date
import math
import numpy as np
from outlet_sources import emit, HERE, read, DAY, calendar, rain
from water_balance import records

LAT = 38.23
LAMBDA = 2.45  # MJ per kg
C_VOL = 4.186  # MJ per cubic metre per kelvin
DENSITY = 1000.0
G_SC = 0.0820  # MJ per square metre per minute


def solar(latitude, d):
    """FAO-56 daily extraterrestrial radiation, horizontal surface, MJ/m2."""
    phi = math.radians(latitude)
    angle = 2 * math.pi * d.timetuple().tm_yday / 365
    dr = 1 + 0.033 * math.cos(angle)
    decl = 0.409 * math.sin(angle - 1.39)
    cos_omega = -math.tan(phi) * math.tan(decl)
    set_angle = math.acos(max(-1.0, min(1.0, cos_omega)))
    return (
        1440.0
        / math.pi
        * G_SC
        * dr
        * (
            set_angle * math.sin(phi) * math.sin(decl)
            + math.cos(phi) * math.cos(decl) * math.sin(set_angle)
        )
    )


def potential(r, area, extra_day=False):
    days = calendar(r["a"], r["b"])
    if extra_day:
        days.insert(0, date.fromisoformat(r["a"]))
    heat = sum(solar(LAT, d) for d in days)
    return heat * area / (LAMBDA * DENSITY * r["seconds"])


def least_gap(gross, capacity):
    """Smallest range for other sinks given one efficiency for all periods."""
    x = [0.0, 1.0]
    for i in range(len(gross)):
        for j in range(i):
            if capacity[i] != capacity[j]:
                t = (gross[i] - gross[j]) / (capacity[i] - capacity[j])
                if 0 <= t <= 1:
                    x.append(t)
    # Maximum minus minimum of affine functions is convex and piecewise linear.
    return float(min(np.ptp(gross - t * capacity) for t in x))


def test():
    solstice = date(1986, 6, 21)
    assert solar(-84, solstice) == 0 and solar(84, solstice) > 40
    assert 39 < solar(LAT, solstice) < 44
    assert 34 < solar(0, date(1986, 3, 21)) < 40
    assert abs(LAMBDA * DENSITY * 0.001 - 2.45) < 1e-12
    assert least_gap(np.array([4.0, 5.0, 6.0]), np.array([2.0, 4.0, 6.0])) == 0.0
    assert least_gap(np.array([4.0, 5.0, 6.0]), np.array([2.0, 2.0, 2.0])) == 2.0


def run():
    test()
    full = read(HERE / "budget.json")["full_area_m2"]
    detail = []
    for r in records():
        warming = []
        for choice, area in [("initial_wet", r["begin_area_m2"]), ("whole", full)]:
            data = dict(
                area_m2=area,
                solar_ceiling_m3s=potential(r, area),
                extra_day_solar_ceiling_m3s=potential(r, area, True),
                ten_K_cooling_m3s=r["begin_m3"]
                * C_VOL
                * 10
                / (LAMBDA * DENSITY * r["seconds"]),
                if_net_all_evap_mm_day=r["net_loss_m3s"] * DAY * 1000 / area,
                if_net_all_evap_W_m2=r["net_loss_m3s"] * DENSITY * LAMBDA * 1e6 / area,
            )
            warming.append((choice, data))
        detail.append(
            dict(first=r["a"], last=r["b"], phase=r["phase"], **dict(warming))
        )
    tests = []
    for phase in [0, 1]:
        windows = records()[phase::2]
        q = np.array([r["net_loss_m3s"] for r in windows])
        cooling = np.array(
            [item["whole"]["ten_K_cooling_m3s"] for item in detail[phase::2]]
        )
        for source in ("airport", "Daymet"):
            for shift in (0, -1, 1):
                precip = np.array(
                    [rain(source, r["a"], r["b"], shift) for r in windows]
                )
                per_second = precip * 0.001 / np.array([r["seconds"] for r in windows])
                for area in (0.0, full * 0.5, full):
                    gross = q + area * per_second
                    for mode in ("initial_wet", "whole"):
                        src = detail[phase::2]
                        primary = np.array(
                            [item[mode]["solar_ceiling_m3s"] for item in src]
                        )
                        relaxed = (
                            np.array(
                                [
                                    item[mode]["extra_day_solar_ceiling_m3s"]
                                    for item in src
                                ]
                            )
                            + cooling
                        )
                        assert np.all(primary <= relaxed)

                        # Independent period efficiencies and an unrestricted common other
                        # removal give the evaporation explanation its best chance.
                        def minimum(limit):
                            return max(0.0, float(max(gross - limit) - min(gross)))

                        gap = least_gap(gross, primary)
                        assert (
                            -1e-8
                            <= minimum(relaxed)
                            <= minimum(primary) + 1.0e-8
                            <= gap + 2.0e-8
                        )
                        tests.append(
                            dict(
                                phase=phase,
                                source=source,
                                shift=shift,
                                rain_area_fraction=area / full,
                                evap_area=mode,
                                rain_mm=precip.tolist(),
                                gross_m3s=gross.tolist(),
                                common_efficiency_gap_m3s=gap,
                                independent_efficiency_gap_m3s=minimum(primary),
                                relaxed_gap_m3s=minimum(relaxed),
                                required_later_fraction_if_zero_initial=(
                                    (gross[1:] - gross[0]) / primary[1:]
                                ).tolist(),
                            )
                        )
    # Allow even different catchment fractions / sources / timing in each interval.
    outer = []
    for phase in (0, 1):
        for mode in ("initial_wet", "whole"):
            lowest = np.min(
                [v["gross_m3s"] for v in tests if v["phase"] == phase], axis=0
            )
            highest = np.max(
                [v["gross_m3s"] for v in tests if v["phase"] == phase], axis=0
            )
            free = []
            for extra in [False, True]:
                cap = np.array(
                    [
                        w[mode]["ten_K_cooling_m3s"]
                        + w[mode]["extra_day_solar_ceiling_m3s"]
                        if extra
                        else w[mode]["solar_ceiling_m3s"]
                        for w in detail[phase::2]
                    ]
                )
                free.append(
                    dict(
                        extra_day_plus_cooling=extra,
                        minimum_other_spread_m3s=max(
                            0.0, float(max(lowest - cap) - min(highest))
                        ),
                        first_to_second_lower_m3s=float(
                            lowest[1] - cap[1] - highest[0]
                        ),
                    )
                )
            outer.append(dict(phase=phase, evap_area=mode, scenarios=free))
    emit(
        dict(
            latent_MJ_kg=LAMBDA,
            specific_MJ_m3K=C_VOL,
            latitude=LAT,
            solar_MJ_m2_min=G_SC,
            windows=detail,
            cases=tests,
            relaxation=outer,
        ),
        "energy",
    )
    print(
        "window caps",
        [
            (
                w["first"],
                w["phase"],
                *[
                    round(w[m]["solar_ceiling_m3s"], 3)
                    for m in ["initial_wet", "whole"]
                ],
                round(w["initial_wet"]["if_net_all_evap_mm_day"], 2),
            )
            for w in detail
        ],
    )
    for ph in [0, 1]:
        for mode in ("initial_wet", "whole"):
            chosen = [v for v in tests if v["phase"] == ph and v["evap_area"] == mode]
            print(
                ph,
                mode,
                *[
                    round(min(v[k] for v in chosen), 3)
                    for k in (
                        "common_efficiency_gap_m3s",
                        "independent_efficiency_gap_m3s",
                        "relaxed_gap_m3s",
                    )
                ],
            )
    print(outer)


if __name__ == "__main__":
    run()
