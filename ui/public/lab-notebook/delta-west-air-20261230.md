# Can western air and clouds explain Rio Vista's September error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-west-air-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Travis air and dew point patterns cut the September error at Rio Vista from 0.523 to 0.472 °C. This remained more than twice the original 0.221 °C error. A single western weather pattern made the regional September average slightly worse.

## Question

Can local air, dew point and cloud patterns reduce the loss while keeping the same drainage and initial water?

## Method

Compute an hourly pattern from the preceding week of air temperature, dew point and cloud observations. Compare the western stations and Stockton separately with the average of the supported stations. Require observations on at least four days for each hour and give each station equal weight.

Change only the weather applied to the water surface. Apply one exposure to all channels. Test the western pattern, the Stockton pattern and a western air-only correction. Keep the same initial water state, forecast wind, temperature of agricultural drainage and subsequent water flow.

## Measured

The six earlier periods provided 43,000 matched 15-minute water temperatures. A separate September 18 replay provided 7,954. Compare root mean square error in °C with equal weight per station within a start and equal weight per start. The original comparison stopped at 334 hours of archived forecast weather, or 332 hours where the November 19 water record ended.

Use every eligible thermometer for the travel-time start. Compare against the previous travel-and-weather calculation and the original fallback. Score holding the most recent water temperature only when all methods have that same observation available.

## Results

In the seven days before September 18, Travis supplied 177 air readings, Stockton 200 and Sacramento 172. All three airports covered 168 hourly bins for air temperature, dew point and cloud. Rush Ranch had no reports in that window, so the western estimate came entirely from Travis.

On that start, the western pattern lowered the Rio Vista error from 0.523 to 0.472 °C. Western air alone scored 0.488 °C while Stockton gave 0.595 °C. The original fallback was much closer at 0.221 °C. The western result exceeded the 5% deterioration limit by a wide margin.

Across the six September water gauges, the western correction changed the prior error from 0.850 to 0.854 °C. Stockton scored 0.848 °C and western air alone 0.852 °C. Holding the last measured temperature scored 0.425 °C.

Across six earlier periods, the western pattern lowered Rio Vista's error from 0.480 to 0.456 °C. However, the regional error rose from 0.759 to 0.827 °C. The western pattern improved the region on only one of those six starts, October 3. Stockton scored 0.758 °C and western air alone scored 0.773 °C across the six periods.

The station pattern repeated in the six-period averages and the separate September 18 test. Western weather helped BDL, MAL and Rio Vista and hurt HOL, OH4 and TRN. Stockton had the reverse effect at all six stations. For example, the six-period error at OH4 rose from 0.804 to 1.062 °C under western weather but fell to 0.609 °C under Stockton weather. This pattern suggests testing weather across the landscape using independently measured locations.

For context, 50,345 water readings across all seven starts supported every comparison, including holding the last observation. With equal weight per start the earlier travel and weather method scored 0.772 °C, the western pattern 0.829 °C, Stockton 0.775 °C, western air alone 0.784 °C, holding 0.847 °C and the original fallback 1.015 °C. Those averages do not override the limit on local losses.

## Physics

The mean Travis air contrast was −0.294 °C in the September test, with differences from −1.53 to +0.63 °C by hour. The mean dew point contrast was −0.172 °C. The three airports' median cloud patterns agreed at every hour. That leaves air temperature and dew point to explain the change in this calculation. This experiment cannot resolve cloud effects for that week.

## Prediction

The western air cycle reduced the local September miss, but neither it nor either alternative restored the original accuracy at Rio Vista. A uniform exposure cannot establish what a resolved marine front would do.

## Decision

Reject these uniform weather substitutions. Leave the solver unchanged. Assess spatially resolved observations of heat exchange before making any regional adjustment.

## Limitations

Airport air measurements may differ from conditions over water. Missing reports do not imply still air or clear skies. Hourly medians can suppress short cloud episodes. Rush Ranch did not contribute a September comparison.

All 15,682 earlier weather reports counted across variables and starts were retrieved after issue. The calculations used only measurements dated at or before issue. This replay cannot establish which reports would have reached a live forecast in time. No reserved forecast was opened.

The station pattern emerged from reviewing the errors. Selecting weather by which treatment won at each thermometer would reuse the verification measurements and overstate likely performance.

## Reproduction

The standalone summary check uses the published station statistics. Reruns require the private water controls, verification archive and earlier weather records. The attached guide gives the prerequisites and commands.

## Record history

- 2026-12-30 · Registered the three exposure tests before inspecting local weather coverage and treatment outcomes.
- 2026-12-30 · Completed the seven registered periods. None of the three substitutions met the Rio Vista safeguard. No solver or operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-west-air-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-west-air-20261230.json)
