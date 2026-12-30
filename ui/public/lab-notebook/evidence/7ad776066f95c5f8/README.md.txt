# How reliable are the Delta thermometer forecasts?

**The biggest gain was a 6.8% decrease in overall temperature error when we applied a correction only on days 2–7.** The correction helped three starts. It hurt October 3 at five thermometers. We chose that time span after seeing the weak second week on those same cases, so the size of the gain needs a new test. None of the proposals met all requirements for a follow-up forecast. The operational heat model and published forecasts are unchanged.

## Comparison

The [frozen forecast study](../delta_temp_transfer_20261230/README.md) used seven 2026 development starts. We replayed 50,345 matched quarters and scored the last four starts on 26,382 of them. The same gauges, lead times and observations enter every comparison. A forecast start can have fewer than six reporting thermometers. The original estimate reduces a modeled temperature change when two simulations disagree. The fallback is the existing heat calculation. Holding uses the last reading at issue.

For each start use only earlier events ending before issue. These finished at least 26 hours before their next target, or 78 hours for November 19. **Every training reading in the archive has a late or unverified retrieval time.** The chronology is by measurement time. There is no proof those observations were available at issue. The simulations use reconstructed water movement. The errors describe retrospective comparisons. The four starts are related through their training history, and adjacent quarter-hours share weather and tides. No protected dates entered this test.

### When should we trust the range?

A nominal 80% range aims to contain four out of five measurements. A narrow range is useful only if it covers enough readings. The interval score is the full width plus ten times the distance outside the range. Smaller scores are better. These measures pool quarters. The site and date minima cover all leads together. The last day contains only 20 or 22 hours of forecasts.

| Range | Coverage | Width °C | Score °C | Worst gauge | Worst start |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hold | 53.4% | 1.900 | 4.955 | 48.0% | 20.7% |
| Fallback | 81.1% | 2.971 | 3.755 | 54.4% | 65.6% |
| Original shared | 76.4% | 1.564 | 2.351 | 58.5% | 51.3% |
| Partial pooling | 75.5% | 1.549 | 2.293 | 56.6% | 47.6% |
| Adaptive pooling | 76.6% | 1.568 | 2.329 | 60.1% | 51.2% |
| Shared signed errors | 73.2% | 1.480 | 2.367 | 55.4% | 42.4% |
| Daily transitions | 69.5% | 1.408 | 2.430 | 51.6% | 38.6% |
| Adaptive with whole-event correction | 79.3% | 1.661 | 2.310 | 60.8% | 57.0% |

[Partial pooling](delta-heat-pooling.md) gives a thermometer's own history more influence as it accumulates starts. Its [score](pool.json) beat the original even after omitting each station or start from the comparison, one at a time. At Beldon Landing, however, coverage was worse. The [signed alternative](delta-heat-tails.md) let the lower and upper limits differ. It reduced misses below the range from 4,667 to 4,321 but increased misses above it from 1,549 to 2,744. Weighting each successive issue twice as much as its predecessor [hurt further](tails.json).

The [whole-event correction](delta-heat-recalibration.md) rehearsed each earlier forecast with all that event's measurements omitted from the other training records. Recalibrating adaptive ranges this way lifted October 3 coverage from 51.2% to 57.0%. It [improved the interval score](calibrate.json) over the adaptive estimate only on that start. It widened the last-day range to 2.50 °C without improving last-day coverage. Overall coverage alone would have obscured these misses.

### What happened on the cooling days?

The [trajectory study](delta-heat-analogs.md) looked for days with similar simulated warming or cooling in earlier events. The [combined match](analog.json) used five features and often depended heavily on just one or two starts. Its median effective number of starts before shrinkage was 1.83. Using just the daily changes of the two simulations increased that to 2.96. The corresponding point correction lowered the error on days 2–7 from 0.518 to 0.427 °C. It raised the error in week two from 0.687 to 0.743 °C.

The [timing follow-up](delta-heat-decay.md) tests a hard limit and two smooth alternatives. For the point scores, first calculate the root mean square at each thermometer on an issue, then average thermometers equally and finally average dates equally. The daily comparison uses the root mean square of qualified daily errors at each station and weights stations equally.

| Estimate | All leads °C | Week two °C | Daily °C |
| --- | ---: | ---: | ---: |
| Hold | 1.113 | 1.285 | 1.134 |
| Fallback | 1.026 | 1.103 | 1.089 |
| Original | 0.616 | 0.687 | 0.633 |
| Full daily transition | 0.605 | 0.743 | 0.615 |
| Only days 2–7 | 0.574 | 0.687 | 0.586 |
| Half sine during days 2–7 | 0.585 | 0.687 | 0.598 |
| Gradual withdrawal | 0.590 | 0.688 | 0.604 |

On days 2–7 the [limited correction](decay.json) changed October 3 from 0.647 to 0.817 °C, October 18 from 0.470 to 0.380, November 2 from 0.349 to 0.189 and November 19 from 0.605 to 0.321. Removing each earlier issue in turn from the training history preserved all four directions. Removing any single target date or site from scoring left the overall gain positive. Six station-periods exceeded the 5% loss guard. Neither smooth replacement avoided substantial losses. Investigate the early October weather and the sign of the incoming heat error before choosing another timing rule.

### How useful are the fishing temperature ranges?

Use the [two configured ranges](../../../regions/sf-bay-delta/fishing.toml) with daily means. The [range comparison](delta-heat-ranges.md) requires at least 18 hours with three or more quarters each. Average the readings within the hour, then average eligible hours. Calculate the predicted mean from the entire available model day so that later gauge outages cannot affect it. Of the original 514 usable days, 263 fall on the four target starts. These are station-days.

All 263 were inside the white sturgeon range of 9–24 °C. For green sturgeon, 242 were inside 11.9–21.9 °C and 21 were outside. The 21 outside days came from only two starts. At the last partial day all 18 qualified station-days were inside. This is a measurement of water conditions alone. It cannot verify fish presence or catch.

The Brier score is the mean squared difference between predicted probability and the observed zero or one. Smaller is better. The [probability results](fishing.json) give 0.0798 for holding, 0.0608 for directly using the temperature estimate, 0.0529 for partial pooling and 0.0516 for regional pooling on the green range. Only October 3 improved over direct calls. At a 50% decision threshold the regional method missed seven days inside the range while incorrectly putting 15 outside days inside. Direct calls missed zero inside and put 16 outside days inside. Excluding observations within 0.3 °C of a boundary leaves only one start with outside days. More seasons with crossings are essential.

## Reproducing the comparison

Use the dependencies and verified W, X and REF archives in the [preceding guide](../delta_temp_transfer_20261230/README.md). Run from the repository root with Python assertions enabled. Use a fresh scratch directory OUT. The first command after setting the environment checks synthetic inputs and all six stored reports without private observations. The replay loop requires the trusted archives.

```sh
V=$PWD/tools/validation
Q=$V/delta_heat_reliability_20261230
export PYTHONPATH="$PWD/python:$V/delta_temp_transfer_20261230:$V/delta_temp_cycles_20261230:$V/delta_light_20261230:$V/delta_water_tags_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:$V/delta_thermal_memory_20261230:$V/delta_quality_paths_20261230:$V/delta_heat_mud_20261230:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$Q/checks.py"
for m in pool tails analog calibrate fishing decay
do
    python "$Q/$m.py" "$X" "$REF" > "$OUT/$m.json"
    cmp "$Q/$m.json" "$OUT/$m.json"
done
```

The [pairing code](support.py) verifies the original water and temperature receipts, gauge archive digest, reconstructed absolute errors, earlier uncertainty results and original date, lead and gauge controls. Errors stored as observed minus model are positive when the simulation was cold. The analogy report includes all supported station-days, even ones without enough hours for the daily comparisons. Only aggregated diagnostics are included here.
