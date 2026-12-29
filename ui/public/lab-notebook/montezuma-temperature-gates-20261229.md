# Can a temperature-triggered summer gate schedule improve marsh salt levels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-temperature-gates-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Using the Rio Vista cooling trend improved average marsh salt and discharge errors on both summer starts. September 3 improved greatly at Hunter Cut but deteriorated at National Steel. Neither seasonal nor autumn changes cleared the regional tests.

## Question

Do the seasonal gate changes anticipated from pre-issue Rio Vista measurements help the hydraulic solver and the observed salinity field?

## Method

Test an issue-only temperature trend against the archived schedule, a no-crossing case and a retrospective threshold. Check a separate all-season persistence scenario and a bounded response to modeled shutdowns.

## Measured

National Steel discharge and the original marsh and regional conductivity benchmarks over the same windows. Recheck four river flows, reversals, holding the last reading and paired DSM2 measurements.

## Results

On August 19, keeping the tidal regime reduced mean conductivity RMSE over three sites from 1,234 to 1,225 µS/cm and National Steel discharge RMSE from 57.26 to 41.28 m³/s. On September 3, anticipating release on September 7 reduced those errors from 1,718 to 1,467 µS/cm and from 84.52 to 70.97 m³/s.

On September 3 the trend lowered Hunter Cut error from 2,506 to 1,488 µS/cm. National Steel rose from 1,284 to 1,476, a 14.92% loss on 1,344 readings. Waiting for the observed temperature in hindsight reduced the three-station mean further to 1,390 but still raised National Steel error by 8.55%. Holding the last temperature gave 1,635.

Across all six issues the trend reduced network error from 433.93 to 429.91 µS/cm. Of 233 station-starts, 46 improved, 38 worsened and 149 were unchanged. Three of the six affected marsh comparisons improved. Wins over holding each gauge fell from 96 to 95 of 231. The summer changes missed the matched DSM2 period entirely. The comparison remained 14 wins in 21, with mean errors of 853.08 for Sturgeon and 859.41 for DSM2.

Holding the gate regime at autumn issue raised regional error to 436.24 and lost a DSM2 win. Overriding only the autumn shutdown raised the regional mean to 434.01 and November 2 National Steel error from 705 to 892. Both passed the four river-flow checks. All salt and water remainders stayed below one part per million.

Separate sensor 324 verification at Beldon Landing improved from 923 to 733 µS/cm in August and from 2,131 to 1,778 in September. Overriding the November 2 shutdown helped Beldon from 3,347 to 2,264 while hurting National Steel. Those observations remained outside the selection rules.

## Physics

The summer rule moves the gate regime in a useful direction for flow. The large differences between National Steel and the western marsh show that correcting the schedule alone leaves important transport errors.

## Prediction

The date averages passed both summer tests. The broader gauge checks failed. Known transitions and historical forcing limit forecast interpretation.

## Decision

Keep the current model. Test the interaction with channel momentum and restored storage under the separate combined protocol. Require a new season of observations before using an operating rule in forecasts.

## Limitations

The September gate transition is known from the earlier timing study. The schedule is specific to the 2026 provision. Other boundary conditions remain historical reconstructions.

## Reproduction

Follow season-guide.md. Check the complete control-vector aliases, every current archived trajectory and the separate late-gauge results.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the five distinct hydraulic runs and all six date comparisons. The separate late gauge checks used frozen trajectories and left the original score unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-temperature-gates-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-temperature-gates-20261229.json)
