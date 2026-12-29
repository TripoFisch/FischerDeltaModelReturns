# Why an ordinary-tide improvement struggled during Pia

Improving water delivery inland made the model more sensitive to when the storm barrier shut. A newly reconstructed survey graph passed water faster, but the original measured-stage trigger responded late compared with a reconstruction based on the published warning. Substituting an alert on the old graph gave a very different result.

## Compare the same 361 readings per gauge

Each entry is the mean of the three station RMS errors in centimetres, on the same exact ten-minute observations and a five-minute solver step. Lower is closer. The area terms are specified in [the opening analysis](tides.md). A **warning** uses the earlier trial's assumed three-hour lead before the forecast peak. **Gradual** uses the same start and spreads the area reduction over 75 minutes. **Target** reconstructs one possible start from the published +1 m first-crest target at Stavenisse. It also uses the gradual area change.

| Network and opening | Measured exterior trigger | Warning | Gradual | Target |
|---|---:|---:|---:|---:|
| Original graph, original opening | 49.14 | 62.31 | 44.96 | 45.39 |
| Original graph, revised dimensions | 47.86 | 59.95 | 42.70 | 43.56 |
| Original graph, historical effective area | 48.24 | 58.56 | 42.23 | 42.23 |
| Surveyed braid, original opening | 32.90 | 29.14 | 25.68 | 25.40 |
| Surveyed braid, revised dimensions | 30.89 | 17.88 | 18.59 | 17.49 |
| Surveyed braid, historical effective area | 34.74 | 12.48 | 19.94 | **11.79** |

All 24 settings were repeated at 150 seconds. See the [original-step scores](notice-300.json), [half-step scores](notice-150.json) and [timing procedure](notification.md). The historical alert had already been studied on the unmodified graph. Earlier warning alone worsens that model. The same warning helps once the survey carries water through separate western passages.

## What information the replay uses

The reported first warning was issued on 21 December 2023 at 09:11 UTC for a 3.20 m high water at 20:50 UTC. The historical calculation uses the exterior record through 09:10, using a trace from two lunar cycles earlier, to approximate the rising tide. It searches 20 candidate times against the published first-event target using the model's own Stavenisse response. It receives **no measured interior levels**. The [forcing table and all target residuals](prior-notice.json) preserve those assumptions and resulting hypothetical timings.

For the all-active braid and historical opening, that procedure gave a predicted Stavenisse level of 1.070 m at the forecast peak. It implies motion beginning at 17:05 UTC and full modeled closure at 18:20 UTC. In the measured-exterior replay, this inferred schedule is fixed, and the original reopening rule resumes flow at 01:55 UTC. Those are model outputs. We have no timestamped actuator record to verify them.

## See the loss at the gauges

| Scenario | Roompot inside | Stavenisse | Marollegat | Fixed reference closure interval, mean |
|---|---:|---:|---:|---:|
| Current model | 30.32 cm | 30.99 cm | 86.12 cm | 41.17 cm |
| Braid with historical effective area, current trigger | 34.20 cm | 34.38 cm | 35.65 cm | 99.80 cm |
| Same, warning | 8.28 cm | 12.66 cm | 16.50 cm | 23.71 cm |
| Same, gradual | 18.89 cm | 20.07 cm | 20.86 cm | 47.70 cm |
| Same, target | 7.37 cm | 11.95 cm | 16.03 cm | 21.90 cm |

The last column always compares 19:20 UTC on 21 December through 00:45 UTC on 22 December. It never rewards a shorter sealed interval. The target case gives 11.78 cm on the strict exterior-and-interior quality subset, and 11.80 cm with the half time step. Its model reports zero flow while sealed. Total stored-water drift is less than a millionth of one modeled tidal prism. A budget check does not validate the geometry.

The useful result is the interaction between timing and shape. These are diagnostic, measured-exterior replays. A single storm, an approximate motion history and instability of the original fine braid all limit transfer. The early-warning results are separate from the [unchanged-operations decision](fresh.md). No real controller, alert feed or forecast has been modified.
