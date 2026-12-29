# Gridley on the lower Feather

The dam release upstream can tell us about the next few hours at Gridley. It cannot tell us when the next release will be ordered. This is the main difference between the two tests below. None of these candidates passed the full set of checks. The forecast and production code remain unchanged.

## How accurate was the next fortnight?

We tested water flow, in cubic metres per second, at the California station GRL against archived forecasts for NOAA point GRIC1. Each row has four 08 UTC starts. Errors are hourly root mean square errors on the same observed hours. Smaller is better. The middle column applies Sturgeon's usual one-day transition to the agency ensemble mean. It depends on that forecast. The other three comparison columns use only earlier measurements.

| Period | Paired hours | Agency mean | One-day transition | Last GRL reading | Last upstream release | Dispersed release changes |
|---|---:|---:|---:|---:|---:|---:|
| Summer 2024 | 1,340 | 24.78 | 24.78 | 25.31 | 24.35 | 25.40 |
| Summer 2026 | 1,142 | 50.75 | 50.75 | 54.26 | 46.99 | 47.98 |
| Winter 2026, locked transfer | 1,339 | 80.71 | 80.71 | 62.69 | 66.50 | 62.72 |

The upstream release looked promising in both summers, but its mean absolute error worsened in both. Winter brought a different problem. The transition beat holding the gauge by a wide margin on day one, 3.72 against 36.30. That reversed in week two, 105.42 against 69.90, and on day fourteen, 118.59 against 87.75. Just one issue made much of the difference. Omit February 15 and the full-period error becomes 55.46 against 55.61. Treat these as four winter cases, not thousands of independent forecasts.

**Could we beat NOAA with the same information cutoff?** Through hour 336 from NOAA's nominal bulletin, the ensemble mean beat the independent release control in both summers, 25.05 against 25.39 and 49.87 against 59.72. The release won in winter, 63.73 against 77.64, but holding the gauge at the earlier cutoff did better at 60.33. This is a reconstruction with a cutoff on measurement times. The archive does not establish exactly when each observation reached a forecaster. See [the protocol](methods.md) for the two clocks and different horizons.

## Why operators and timing matter

* After large measured release changes, translating the signal by three hours cut third-hour winter error from 62.60 to 17.73 on 14 eligible starts. In summer 2023 that approach lost to holding the gauge, 18.24 against 14.37. Neither summer 2026 release trigger had a usable starting gauge. A finite-volume wave and several spreading and partial-arrival alternatives also had losses. These short-window tests assume the change has **already** been measured.
* In some bulletins all 45 Gridley members followed exactly the same path for two weeks. The middle 80% of the ensemble covered zero of 93 complete summer days and just 2 of 52 winter days. Allowing a hypothetical 5% measurement tolerance increased overlaps to 54 and 15. A library of earlier operating weeks covered 67 and 45, at the cost of wider ranges and excessive misses in summer 2026. On winter day fourteen the raw range covered 0 of 4 and the historical range 3 of 4. Neither qualifies as a reliable error band.
* A major apparent storage loss at Oroville coincided with a documented reservoir survey change. Differencing across it would create a spurious water transfer. We kept the readings and guarded that calculation in the experiment.

The next useful evidence is a dated archive of planned changes in total release with issue and revision times. It would allow us to separate a wrong release assumption from a wrong downstream arrival. The current data cannot resolve that question by adjusting channel geometry alone.

## Evidence

Read [the design](design.md), [the methods and result guide](methods.md) and [offline verification](reproduce.md). The dated questions are in the individual plan files. [The pre-transfer lock](before.json) fixes all development files and choices. [Final receipts](receipts.json) also cover the late-winter test and document the first collection time. This work is research on Sturgeon 2.1.3. No forecast was issued by the study.
