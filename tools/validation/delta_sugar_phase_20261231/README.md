# How early is the tide in Old River and Sugar Cut?

By late November, the modeled tide arrived more than an hour early at Sugar Cut. The lead in discharge was larger still. Nearby Old River gauges already had much of the water-level timing error. The branch gate alone cannot explain this pattern.

The [Sugar Cut discharge comparison](../delta_sugar_cut_20261231/README.md) motivated this retrospective test. Its two November starts were chosen because the historical flows looked early. These are repeated historical cases, with the same input packages for both hydraulic models and different initialization histories. They cannot establish prospective forecast performance.

## How close were the water levels?

Each score is a mean of individual station and start root mean square errors. The table uses feet, the unit of the NAVD88 records. The last two columns remove the mean of each matched period from both predictions and measured levels.

| Gauge | Matched readings | Sturgeon | DSM2 | Sturgeon, mean removed | DSM2, mean removed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Doughty Cut (DGL) | 8,019 | 0.35434 | 0.35421 | 0.24362 | 0.24349 |
| Grant Line east (GLE) | 7,940 | 0.41352 | 0.41336 | 0.24219 | 0.24227 |
| Old River near Tracy (OLD) | 8,027 | 0.53690 | 0.53679 | 0.31599 | 0.31591 |
| Old River above Doughty Cut (ORX) | 7,921 | 0.41772 | 0.41764 | 0.32254 | 0.32261 |
| Sugar Cut (SGA) | 7,937 | 0.48667 | 0.48650 | 0.31862 | 0.31864 |
| Tom Paine pump (TPP) | 8,047 | 1.34373 | 1.34247 | 0.68730 | 0.68655 |
| All 36 cases | 47,891 | 0.59215 | 0.59183 | 0.35504 | 0.35491 |

All 36 comparisons tied within 5% on either measure. Ignoring that tolerance, Sturgeon had lower raw error in 15 cases and lower mean-removed error in 25. Its strict wins over holding the latest valid measurement were 29 and 31 respectively. Persistence averaged 0.95216 ft raw and 0.58891 ft with the means removed. The small inter-model differences are below credible field precision. The extra decimal places make the arithmetic auditable.

## The clock test

For each row below use exactly the same valid quarter hours for both controls, local level and discharge. Values give the modeled lead relative to the corresponding measured M2 peak in minutes. Positive numbers in this table mean earlier. The underlying [phase report](phase.json) stores signed error as model minus observation, so negative means earlier.

| Start, Sturgeon | Old River near Tracy | Above Doughty | Sugar Cut level | Sugar Cut discharge | Extra discharge lead |
| --- | ---: | ---: | ---: | ---: | ---: |
| Oct 3 | 32.4 | 18.1 | 44.6 | 32.8 | −11.8 |
| Oct 18 | 35.8 | 20.5 | 36.5 | 68.7 | 32.2 |
| Nov 2 | 45.7 | 19.4 | 42.6 | 74.9 | 32.3 |
| Nov 19 | 68.3 | 45.2 | 66.1 | 82.4 | 16.4 |

We expected a branch-specific error to add over 30 minutes on both November starts while the controls stayed within 15 minutes. Neither start met both conditions. The final two rows also showed an additional lead with hourly sampling (32.8 and 17.0 min), a single constituent (30.8 and 12.9 min) and instantaneous local flow (34.4 and 18.5 min). Quality-screened WDL flow on Nov 2 gave 28.3 minutes and did not qualify on Nov 19. The agency’s August and September discharge records had insufficient temporal coverage. The pump's fitted twice-daily signal did not meet the minimum amplitude.

The least-squares diagnostic uses an intercept, centered linear trend and sine and cosine columns at M2, S2, K1 and O1. The [NOAA frequency table, p. 20](https://tidesandcurrents.noaa.gov/publications/techrpt21.pdf#page=20) supplies the angular rates. Each measured or modeled series gets its own fit, with no correction to predictions. We require a full-rank common design, condition number below 20, M2 amplitude of at least 0.1 ft for heights and 10 ft³/s for flow. Errors wrap to the nearest half cycle. A fortnight does not resolve all adjacent constituents. These are diagnostics of the sampled periods.

## Verification and reuse

The [water seal](levels-lock.json) identifies the original native executable and study sources. Both hydraulics use the assigned map coordinates. Each model's instantaneous profile is interpolated to the projected position. The separately saved endpoint interpolation has mean raw error 0.59202 vs 0.59166 ft. In the DSM2 file, the channel stage field contains depth relative to its bed. Adding each end's bed elevation reproduces its independently stored instantaneous surface to within 0.000001 ft. The prior flow trial did not score its auxiliary depth array against level sensors.

The original Sturgeon driver is at commit `c33471fdd674e58a669b4d2a607c249e605ff6e5`. Reproduce in a fresh isolated folder with the pinned research environment. Use the original source tree and ABI-matched native build. The earlier [archive checks](../delta_channel_sampling_20261231/README.md) and [paired package verification](../delta_sugar_cut_20261231/README.md) must already pass. Compare all canonical hydraulic digests with the original warm cases before accepting any recovered stage.

```sh
study=tools/validation/delta_sugar_phase_20261231
export PYTHONPATH="$historical/python:$original_native:$historical/tools/validation/assimilation:$historical/tools/validation"
for case in aug19 sep03 oct03 oct18 nov02 nov19 seal
do
  python "$study/surface.py" "$case" "$store" "$inputs" "$previous" "$stage"
done
```

For a new replication, copy its generated levels-lock.json into the fresh study folder and allow the receipt second to pass. Run `gauge_levels.py` with the earlier metadata directory and a new readings folder under the stage folder. Record its level-sources.json with the scripts. This captures CDEC event sensor 1 under both time conventions at five sites. SGA uses the already frozen data. No duplicate, flagged, ambiguous or conflicting sample enters. A repeated value over 48 consecutive samples is withheld. At least 80% of hourly blocks and 24 pairs are needed. No released forecast, timestamp or rule is changed.

For the preserved inputs, use the original receipts and run `PYTHONPATH=python python "$study/phase_scores.py" "$previous" "$stage" "$output"`. The [per-case rows](heights.csv), [stage rollups](heights.json), [station receipts](level-sources.json) and shared phase results then reproduce. Run `python "$study/audit.py"` for the public arithmetic without site files, and `python "$study/checks.py"` for synthetic clock tests with NumPy.
