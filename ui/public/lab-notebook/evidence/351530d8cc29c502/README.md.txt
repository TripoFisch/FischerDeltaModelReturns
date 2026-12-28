# The Delta salt forecast and water temperature in the Feather River

Seven experiments on December 27, 2026. Each question has a separate plan. The three local river temperature repairs are confined to the working copy. The salt trials and short temperature projections remain research. No issued forecast or protected test changed.

## Does equal weighting by hour help?

Compare daily mean conductivity at the eight original withheld stations, one vote per station-day. Values below are mean absolute errors in µS/cm. Each of the first three events has 112 such pairs. The November 19 replay had only 58 pairs at five stations and ended four hours short of a fortnight. Holding steady uses the last measured value in the six hours through origin at that site. The free branch, original initialization and hourly alternative all use Sturgeon for water and salt. No competing model’s salt forecast was available on this support.

| Origin | Free | Original | Hourly | Hold |
|---|---:|---:|---:|---:|
| September 3 | 628.28 | 468.74 | 468.91 | 361.12 |
| October 3 | 827.92 | 626.95 | 627.02 | 371.75 |
| November 2 | 610.15 | 514.47 | 515.30 | 867.76 |
| Three complete cases | 688.79 | 536.72 | 537.08 | 533.54 |
| November 19, sparse archive | 800.9 | 747.5 | 730.6 | 792.8 |

The three complete events reproduced the original prediction hashes and all measured means exactly. The original and trial initializers used 34, 32 and 33 stations respectively in the three events. The hourly trial took the mean of readings within each hour, then weighted occupied hours equally. It worsened the three-case result by 0.36 and each event deteriorated slightly. No station or lead group regressed by five percent, and the absolute conductivity-volume residual was below 0.000001 of final content for every run. The gain in the sparse archive still lowered the four-event error from 567.75 to 565.57. This fails the separate requirement to avoid a loss across the three other cases. Reject the general change. Port Chicago stands out with 2,239 µS/cm of original error over the three events, compared with 24 at Middle River.

The seasonal runs were conditional on historical boundary inputs of mixed origin and later revisions. They repeat earlier published research windows. They cannot demonstrate real-time forecast skill or prove an improvement against DSM2.

## Does the Sacramento inflow explain the late salt error?

The previous controlled test replaced future Sacramento inflow after November 19 at 12 UTC with the most recent complete 25-hour mean. Reuse the exact same substitution, subtracting 181,224,126 m³ relative to the original input. Every saved flow and volume in the sampled reaches agreed with that trial. The analysis, initial and branching states, concentration inputs and measurement arrays all matched. Compare only like times and sites.

| Days | Pairs | Original initialization | Same initialization with fixed inflow | Hold |
|---|---:|---:|---:|---:|
| 1–2 | 10 | 595.2 | 596.9 | 1,104.7 |
| 3–5 | 15 | 410.0 | 835.9 | 580.8 |
| 6–10 | 18 | 552.6 | 1,181.0 | 737.0 |
| 11–14 | 15 | 1,420.5 | 223.0 | 864.0 |
| All | 58 | 747.5 | 743.3 | 792.8 |

The final partial day fell from 1,496.7 to 222.0 µS/cm. That late sensitivity is large. A constant inflow also more than doubled error on days 3–10. The free branch worsened from 800.9 to 853.4 overall. The modified initialized run worsened at Port Chicago and Emmaton. Keep the original input. This experiment shows where upstream timing and storm magnitude can matter. It does not justify switching forecasts at a particular lead.

## Local river temperature changes

1. **Heat at a confluence.** The old calculation moved the full downstream discharge at the upstream temperature, then mixed each branch into that result in sequence. Interchanging two tributaries changed a test by 0.41 °C. At 300 m³/s of side inflow and a local routed 100 m³/s, the old one-step result exceeded 31 °C even though the warmest source was 18 °C. Combine all incoming heat fluxes before advection. Reserve the remaining discharge for main-stem water, and use the full incoming turnover for the stability limit. If the known side flow exceeds local discharge, assume the excess leaves at the mixed temperature. The model does not resolve a storage change in that approximation. Ordinary weather and advection without tributaries remain identical. The controlled 50/50 junction with 10 and 18 °C water now settles at 14 °C.
2. **Thermometer location.** A gauge between two cell centers had been compared with the next center downstream. An exact linear profile could receive a false correction of 0.60 °C. Interpolating between centers for both corrections and checks removes that error to roundoff. Outside this range, use the nearest endpoint value.
3. **Excluding a thermometer.** A gauge removed from the correction had still been used to initialize the water. Recalculate history without that station only when the starting state changes. On a deliberately extreme fixture the reported withheld RMS changed from 11.65 to 8.05 °C and now equals the independent omission. This check still depends on the prescribed release, weather and tributaries. Also mask all station readings after issue in the thermal routine. The publisher already clips them. Injecting a future value in a direct call no longer changes a forecast.

The three changes address numerical errors. They do not establish the degree of improvement in a real weather forecast. On a 32-cell, seven-day desktop fixture, three stations supplying initial values increased median time from 35 to 74 ms because of the extra conditional integrations. Without initial values the comparison was 36 to 32 ms. Three repetitions are only a timing indication.

## Tracking heat from Thermalito to Gridley

At the historical Feather thermometers we have 3,089 readings at Thermalito, 3,101 at FOW and 3,034 at Gridley from November 1 to December 3 at 08 UTC. Their mean temperatures were 11.98, 12.22 and 12.35 °C. Use the previously proposed three-hour wave delay and the model’s wave-to-water speed ratio of 1.5 to test a provisional 4.5-hour heat travel time. Add only the release temperature change already observed by issue to the latest Gridley reading. At 4.5 hours this reduced RMS error from 0.452 to 0.252 °C on 1,409 pairs. The change improved all five leads in both chronological groups, with smaller gains during the day.

A separate follow-up added yesterday’s same-hour change in the downstream temperature difference after allowing for travel. On its own matched support the RMS errors were as follows, in °C.

| Ahead | Pairs | Local hold | Release change | Plus prior daily heating |
|---|---:|---:|---:|---:|
| 1 h | 1,377 | 0.108 | 0.085 | 0.079 |
| 2 h | 1,371 | 0.210 | 0.143 | 0.110 |
| 3 h | 1,361 | 0.308 | 0.194 | 0.137 |
| 4 h | 1,355 | 0.402 | 0.236 | 0.158 |
| 4.5 h | 1,353 | 0.446 | 0.253 | 0.167 |

At one hour the additional term worsened nighttime results and the later chronological block. The trials use exact historical measurement times, not proven receipt times. Adjacent origins overlap. Never infer catch, habitat occupancy or two-week performance from this short November comparison.

## Reproduction

Run `python -B tools/validation/bay_seasons_20261227/verify.py` with the project’s Python dependencies and matching native extension. Run `python -B -m pytest -q python/tests/test_heat.py python/tests/test_river_thermal_balance.py`. The three formulation tests share `thermal.py` and the saved before and after results. The patch shows only the shared river temperature module and new tests. Before applying the patch run `thermal.py` with the earlier heat module from revision 511623e1. Use `cost.py PRIOR_HEAT_FILE` with an unchanged copy of that Python module to repeat the timing example.

For full solver runs, use the archived research materializations referenced in the previous November study and in `assimilation/conditional_events.toml`. Verify each against its manifest first. Run `season.py SEASON_SNAPSHOT CASE` from scratch with cases sep03, oct03 and nov02. Run `inlet.py STORM_SNAPSHOT` and `temperature_source.py STORM_SQLITE` in empty working directories. The clipped inputs and summaries are provided. Use `paired.py` with no arguments for the seasonal comparison, `paired.py --inlet` for the controlled inlet study, `temperatures.py` for transport and `diurnal.py` for the daily heating test. The latter use fixed local clock blocks, 08–20 Pacific standard time and its complement.

Three one-thread processes completed the seasonal comparisons in 367 s together with 4,475,846,656 bytes peak memory. Both analysis branches share each seasonal water solution. The inlet simulation took 354 s and 1,264,492,544 bytes peak. The thermometer read took one reported second and 10,403,840 bytes. The 53-file manifests were checked before and after both solver batches. Seasonal package SHA-256 `ba6a3d45769870e54bde48b8a6b4accc971be631803d1089169caeee9924f874`. Storm package SHA-256 `579c43ba8bd230f2f9fe02fdb6446e70c2c193861452e2dff46b63a18ea63a3d`. Both used the driver and native module identified in the previous storm audit. No new observation downloads or changes to the source archives.

The desktop passed 100 targeted tests, including river heat, other estuaries and the ecological sidecar. The research guest reproduced all five numerical summaries and the synthetic conservation and cutoff checks. The first Linux regression attempts were missing test fixtures for river storage and regional thermometers. Only the isolated test directory needed those files. The numerical summaries did not depend on those missing fixtures.
