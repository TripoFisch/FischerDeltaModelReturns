# A five-minute delay was hiding between two tide gauges

The daily forecasts missed part of the timing between Martinez and
Amorco Pier. At the twelve independent 2023 starts, fitting one signed
lag reduced Martinez error from **10.009 to 9.764 cm**. It changed other
locations in the wrong direction. Keep the current general fit.

| Test site | Starts | Existing RMS cm | Signed lag cm | Six-hour changes cm | Existing → signed M2 timing error, minutes |
|---|---:|---:|---:|---:|---:|
| Martinez | 12 | 10.009 | 9.764 | 9.794 | 5.85 → 3.62 |
| Alameda transfer | 12 | 9.782 | 9.793 | 9.800 | 1.93 → 2.08 |
| Port Chicago | 12 | 10.350 | 10.428 | 10.486 | 2.61 → 4.80 |
| Richmond | 10 | 8.440 | 8.518 | 8.510 | 2.25 → 2.63 |
| San Francisco | 12 | 8.324 | 8.410 | 8.375 | 2.13 → 2.78 |

The independent panel had 59 of 60 supported forecast starts. A second
Richmond window lacked eligible verification. At Martinez the level
fit improved both absolute and centered errors in seven cases. The
difference fit did so in ten. The earlier 2024 and January–August 2026
diagnostics also favor the signed fit there, with RMS improving from
9.169 to 8.843 and 9.165 to 8.715 cm.

The third rule only changes a fit when the observed water and the tide
forecast come from different sites. Its second test deliberately applied
San Francisco astronomy to [Alameda](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414750).
The old fit already estimated about 31 minutes, well beyond the small
delay at issue. The new fit lost slightly. No general transfer passed.

The first automated table compared even the derived harmonic summaries
for exact identity. Last-digit rounding from solving multiple harmonic
fits together made that flag false. The [independent identity check](identity.json)
reopened the sealed arrays and compared all 35 colocated predictions
directly. All were identical. Recomputing this flag left the failed
Alameda transfer and decision unchanged.

## Why look at the lag near zero?

The current boundary takes the better of [two one-sided
searches](../../../python/fdmr_runner/delta.py). The [underlying peak
finder](../../../crates/fdmr-math/src/signal.rs) refines an interior
maximum using both neighbors. At zero, neither search has both neighbors.
That leaves a range of small offsets rounded to zero. The delay is in
the estimate of tide transfer. The actual gauge timestamps were never
changed.

In a synthetic daily and twice-daily wave we imposed every whole-minute
delay from −12 to +12. The largest miss was seven minutes. A signed search
on earlier levels missed by at most 0.011 minutes. A search on six-hour
changes missed by at most 0.014. These are algorithm checks, far below
what the gauge study can resolve. A more precise lag estimate need not
produce a more accurate forecast if it also follows noise.

[Clock checks and synthetic evidence](clock-lock.json) retain both signs,
flat series, missing intervals and datum tests. The estimates use the
same earlier observations for each integer lag from minus eight through
plus eight quarter-hours. A parabola refines the best interior peak. Keep
the original fit for weak or unsupported peaks. Preserve the seven-day
fit and 24-hour join throughout.

## Gauge evidence

The [State Water Resources Control Board's station listing](https://waterboards.ca.gov/bay_delta/bay_delta_plan/docs/dec2025-rev-draft-sacdelta-bdplan-app-a.pdf#page=6)
places MRZ at approximately 38.02762, −122.14052. The
[NOAA station](https://tidesandcurrents.noaa.gov/stationhome.html?id=9415102)
is at approximately 38.0346, −122.1252. That gives about 1.55 km
straight-line separation. The two locations warrant a transfer test. A
straight-line distance alone does not specify the path or the speed of
a tidal disturbance. Stage at either gauge may reflect filtering,
timing, local hydraulics or instrument errors.

A separate caution applies to the 2024 diagnostic. [NOAA reports that
storm sediment biased the old San Francisco sensor](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414290).
The replacement at Torpedo Wharf has valid levels from 24 July 2024. The
earlier [band study](../delta_tide_bands_20261231/README.md) had already
excluded January through July. Its first eligible San Francisco lookback
starts on 25 July. Keep verification flags and actual observed values.

The 7,980 paired observed half hours tell a consistent story. The main
lunar tide at Amorco arrived **5.55 minutes later** on average. Across
the twelve windows the range was 4.90–5.99 minutes. The three standard
time windows averaged 5.34 minutes, the seven daylight windows 5.74
and the two transition windows 5.18. The smallest correlation of actual
30-minute changes was 0.963. There is no evidence of a one-hour clock
error in these records. These estimates do not resolve smaller sensor
or hydraulic differences.

## Reproduction

Use the [previous tide study environment](../delta_tide_bands_20261231/README.md)
and its pinned control. The private WORK folder stores source and issue
files. MONTHS means the twelve ISO year-month values for 2023 in order.

1. Run `python clock_seal.py WORK --check` and
   `python clock_development.py WORK OLD FOLDER STORE` using the earlier
   2024 and 2026 private inputs. OLD is the prior bands workspace.
   See [older starts](development.csv) and [development summary](prior.json).
   The shorter November 19 challenge is excluded from this 14-day check.
2. A fresh panel starts with `python clock_files.py WORK MONTHS` for
   earlier levels and astronomy. Then `python clock_seal.py WORK`
   writes an immutable issue under WORK/sealed. Match its exact hash
   before accessing its later inputs. Retrospective receipt times rule
   out an as-issued operational score.
3. Run `python clock_files.py WORK MONTHS --verify` only against that
   lock. It also retrieves the separate 9415102 water measurements.
   These observations never enter the 2023 estimates.
4. Run `python clock_score.py WORK`. Check [paired rows](cases.csv)
   against the [aggregate and thresholds](clock-screen.json). A revised
   input needs a separate receipt and trial.

All arms compare the same 15-minute Martinez observations or actual
half-hour NOAA coincidences. A comparison needs 80 percent hourly
coverage. The CDEC event records must agree in both encodings.
[NOAA verification flags](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html)
screen out preliminary water levels. A positive signed timing error
means late. Metrics average the matched-issue RMS values, weighting
starts equally within a station.

5. Run `python clock_identity.py WORK` to check identical raw forecasts
   and the two observed gauges independently of model fit.
