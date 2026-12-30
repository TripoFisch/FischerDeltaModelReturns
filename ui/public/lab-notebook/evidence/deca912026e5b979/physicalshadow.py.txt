"""Reproduce every tested exposure time and donor omission in the portable estimator."""

from dataclasses import replace

import numpy as np
from jointclock import OMIT, cases, donors
from scenes import compose
from sections import fraction
from targets import LAYOUT, U, campaign, each
from thermal_point import Donor, Section, Timing, Unsupported, estimate


def ingredients(frame, name, clock, feeds):
    timing = Timing(
        clock.issue,
        clock.cutoff,
        clock.weather_cycle,
        clock.weather_published,
        clock.support_end,
        clock.issue,
    )
    raw = np.where(frame.observed_clock <= timing.cutoff, frame.observed, np.nan)
    reach = Section(
        int(LAYOUT[name]["channel"]),
        frame.length,
        frame.length * fraction(name, frame.length),
        np.r_[frame.observed_clock, frame.t],
        raw,
        frame.sun,
        frame.stage_volume,
        frame.area,
        frame.hydraulic,
        frame.thermal,
        frame.energy,
        frame.wind_loss,
    )
    sources = [
        Donor(int(ch), timing.issue, item.sampled, None, frame.t, y)
        for ch, (item, y) in feeds.items()
    ]
    return timing, reach, sources


def rejected(clock, reach, sources, archives=True):
    try:
        estimate(clock, reach, sources, allow_unverified_archive=archives)
    except Unsupported:
        return 1
    raise AssertionError("Expected an inadmissible thermal record")


def controls(t, r, q):
    count = rejected(t, r, q, False)
    count += rejected(replace(t, weather_published=t.issue), r, q)
    count += rejected(replace(t, weather_published=None), r, q)
    count += rejected(replace(t, valid_through=int(r.clock_s[-1] - 1)), r, q)
    count += rejected(replace(t, thermometer_received=t.issue + 1), r, q)
    count += rejected(replace(t, input_cutoff=t.issue + 1), r, q)
    count += rejected(replace(t, input_received=t.issue + 1), r, q)
    count += rejected(t, replace(r, solar_w_m2=None), q)
    count += rejected(t, replace(r, net_w_m2=np.full_like(r.net_w_m2, np.nan)), q)
    count += rejected(t, replace(r, observations_c=np.r_[r.observations_c, 18]), q)
    count += rejected(
        t, replace(r, observations_c=np.full_like(r.observations_c, np.nan)), q
    )
    count += rejected(t, r, q + [q[0]])
    alter = next(a for a in q if a.channel != r.channel)
    count += rejected(t, r, [replace(alter, latest_observation=t.cutoff + 1)])
    count += rejected(t, r, [replace(alter, forecast_times=alter.forecast_times + 900)])
    count += rejected(t, r, [replace(alter, received=t.issue + 1)])
    if t.cutoff < t.issue:
        data = r.observations_c.copy()
        data[-1] = 20.0
        count += rejected(t, replace(r, observations_c=data), q)
    return count


def run():
    report = {"archive": campaign.ARCHIVE, "issues": {}}
    for d, params, db, source in each():
        clocks = {h: donors(d, params, h) for h in (0, 4)}
        rows = {}
        for name, (_, _, idx, y, _) in source.items():
            frame = compose(db, name, params)
            reference, notes = cases(frame, name, clocks)
            rows[name] = {}
            for h, (clock, feeds) in clocks.items():
                t, r, src = ingredients(frame, name, clock, feeds)
                rejected_count = controls(t, r, src)
                values = []
                worst = 0
                fallback = 0
                for omit in OMIT:
                    removed = (
                        () if omit == "all" else (LAYOUT["cdec:" + omit]["channel"],)
                    )
                    selected = [x for x in src if x.channel not in removed]
                    candidate = estimate(t, r, selected, allow_unverified_archive=True)
                    assert candidate.missing_receipts and not candidate.issued
                    want = notes[str(h)]["donors"][omit]
                    assert candidate.channels_used == want and bool(
                        candidate.fallback
                    ) == (want < 3)
                    fallback += int(bool(candidate.fallback))
                    prior = reference[str(h) + "_" + omit]
                    actual = candidate.temperature_c
                    gap = float(np.max(np.abs(actual - 0.5 * (prior[1] + prior[2]))))
                    assert gap < 1e-6
                    values.append(float(np.sqrt(np.mean((actual[idx] - y) ** 2))))
                    worst = max(worst, gap)
                # A masked historical value cannot affect forecast reconstruction.
                if h:
                    alternative = frame.observed.copy()
                    alternative[frame.observed_clock > t.cutoff] = 41.0
                    other = ingredients(
                        replace(frame, observed=alternative), name, clock, feeds
                    )[1]
                    np.testing.assert_array_equal(
                        other.observations_c, r.observations_c
                    )
                rows[name][str(h)] = {
                    "max": worst,
                    "rmse": values,
                    "fallback": fallback,
                    "refused": rejected_count,
                }
        report["issues"][d] = {"receipt": params[0]["extended"], "sites": rows}
    campaign.save(U / "physicalshadow.json", report)


if __name__ == "__main__":
    run()
