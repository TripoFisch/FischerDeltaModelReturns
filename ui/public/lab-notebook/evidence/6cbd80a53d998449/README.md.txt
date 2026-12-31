# Can a single tide correction represent the Bay?

At Martinez a correction based on the signed tidal rate reduced level
error by **3.2%** across twelve independent 2024 starts. The timing
error in the main lunar tide nearly halved. The same method increased
error at the other three gauges. **Keep the existing boundary.**

| Gauge | Eligible starts | Ordinary RMS cm | Rate method RMS cm | Mean absolute M2 timing, minutes |
|---|---:|---:|---:|---:|
| Martinez | 12 | 9.169 | 8.877 | 7.110 → 3.487 |
| Port Chicago | 10 | 9.245 | 9.257 | 3.006 → 3.663 |
| Richmond | 12 | 9.299 | 9.360 | 1.939 → 3.337 |
| San Francisco | 5 | 4.759 | 4.871 | 1.544 → 1.785 |

Of 40 eligible input sets, 39 had enough verification. The loss of San
Francisco starts also blocked the predeclared coverage criterion.
Martinez had 15,872 paired readings. Both its uncentered and centered
errors fell on 10 starts for the rate method, five for the split bands
and two for the squared tide method. Its respective RMS errors were
8.877, 9.047 and 9.212 cm. None passed the full screen.

The rate coefficient advanced the tide on nine of twelve Martinez
starts. This could be absorbing timing bias. The current estimator refines
a [correlation peak](../../../crates/fdmr-math/src/signal.rs) only if it
has a neighbor on both sides. Zero lies at an endpoint in each of the
[two separate searches](../../../python/fdmr_runner/delta.py). All twelve
Richmond fits and five San Francisco fits landed at zero. Test small
signed delays and the measurement clocks before drawing any conclusion
about physical drag.

## How to read the experiment

The ordinary Sturgeon boundary already estimates a fractional lag. It then
scales the entire tide once. This test asks whether a daily and twice-daily
wave arriving together need different gains and phases. The other two
methods test nonlinear distortion. None of these is a substitute for a
freshwater, pressure or wind forecast.

| Method | Change to the previous boundary |
|---|---|
| Tide | The unchanged seven-day transfer and 24-hour join |
| Bands | Estimate a separate gain and rate contribution in each frequency band |
| Overtide | Add the squared departure and its derivative as a shallow-wave hypothesis |
| Drag | Add a signed rate times its magnitude as a nonlinear loss proxy |

The known astronomical series supplies a centered 24-hour trapezoid mean.
Half the difference between the central value and the mean of its two
12-hour neighbors isolates a daily component. Subtracting that component
from the departure leaves a band dominated by the twice-daily tide.
These are approximate bands. The empirical rate term can test a tidal
shape without measuring actual bottom stress.

Only prior-to-prior six-hour changes constrain the added terms. The fixed
control offset stays in place. Centering the fitted correction over the
same training instants and joining at the last observed level prevents
an arbitrary jump. A weak signal, rank deficiency, missing pairs, condition
number above 20 or correction above one quarter of tidal RMS retains the
original control. [Synthetic checks](check_transfer.py) cover the band split,
known weight recovery, failure paths and signed datum changes.

## What counts

The 2026 development set had earlier analyses. All 86 available controls
reproduce their earlier forecast within 10⁻¹² m. The 19 November challenge
ends at 332 hours, and the other cases at 336. The [development
lock](development-lock.json) stays separate from the [2024
lock](blind-lock.json). For 2024 we sealed all eligible forecasts before
requesting the corresponding later levels. Past readings were retrieved
after the fact, so this is historical evidence.

Use [CDEC](https://cdec.water.ca.gov/) MRZ event height and the
[NOAA CO-OPS](https://api.tidesandcurrents.noaa.gov/api/prod/) tide at
Martinez-Amorco Pier. At the companion stations each NOAA gauge uses
its own tide. Both CDEC formats must agree. Reject non-verified NOAA
water levels, nonzero flags, duplicates and sustained stuck readings.
The first seven San Francisco cutoffs lacked eligible levels. For example,
February and July returned preliminary readings, identified by
[NOAA's quality flags](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html).
One Port Chicago cutoff was also missing. Excluding an unsupported
forecast keeps the original minimum of nine scored starts at each gauge.

CDEC targets are on the quarter hour. NOAA targets are actual coincident
half-hour observations. All methods use the same mask. Each case reports
centimeters and signed M2 peak timing in minutes. A positive timing
difference means late. Diagnostic high and low strata use the measured
upper and lower quartile. Fast tides use the fastest quarter of absolute
control rates. Each supported start has equal weight in station means.

## Reproduction on private data

Use the prior [tide study](../delta_pressure_tide_20261231/README.md)
environment with the pinned runner and compiled library. WORK is a separate
private directory. FOLDER holds that earlier study's NOAA and forecast
records and STORE is the matching historical observation archive.

1. Run `python check_transfer.py` and verify the prior hashes. Rebuild
   the development cases with
   `python lock_tides.py WORK --folder FOLDER --store STORE`.
2. For a fresh run, request all twelve earlier inputs with
   `python tide_files.py WORK MONTHS`. MONTHS is the explicit list
   2024-01 through 2024-12. Use `python lock_tides.py WORK --blind`.
   Preserve the original lock, code, time and earlier input receipts.
3. Only after both fresh lock files match in a separate workspace, use
   `python tide_files.py WORK MONTHS --verify`. Preserve revised gauge
   records separately from the original trial.
4. Against the private records and matching locks run
   `python assess_tides.py WORK FOLDER STORE NEW`. Compare the
   [paired errors](starts.csv) with the [summary and gates](screen.json).
