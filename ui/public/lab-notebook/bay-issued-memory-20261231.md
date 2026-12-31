# Do neighboring forecasts carry the same useful signal as measured water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-issued-memory-20261231.html) · Forecast verification · 2026-12-31 · completed

The advantage of borrowing temperature changes shrank when we used real forecasts instead of observations elsewhere. The best transfer helped during week one and lost in week two.

## Question

If we replace later observations at other stations with the temperatures Sturgeon actually predicted at issue time, does transferring their change still beat holding the last reading?

## Method

Use live publications that finished all 14 days by 00:00 UTC on December 31. Match actual predictions to the original scored observations from the same issue. Restrict spatial donors to temperature stations in the quality configuration, excluding every check-only sensor, the target vertex, and any point not in the same archived release. Only two archived Bay salinity stations occur in this period and both are independent checks, so there is no eligible salt donor. Do not infer one.

Start from a prior sealed station history published in the 24 hours before the model cycle. Verify its hash, units and receipt. Require a final observation within six hours before the cycle, and at least 18 distinct observed hours during the trailing 25 hours. Compare the released forecast, holding the most recent earlier observation, and the prior 25-hour mean. Transfer changes in issued temperature relative to the first 25 hourly values of that forecast. Test the local change, the inverse-distance network, and the uniform and depth-weighted mesh. Anchor each change on the pre-cycle local mean. The only geometry input is the fixed study mesh. Other stations provide issued forecasts only. Never use another gauge's realized future water as an input.

Require paired target times for all alternatives. Report overall equal-site RMS error, station counts, independent checks, days 1–2, 3–7 and 8–14, and the earliest eligible publication per reading. Require gains against release and holding through both early and late leads with no station worsening by more than 5% before any prospective test. Report missing coverage separately.

## Measured

Error in degrees Celsius at the archived observation times. Receipt exclusions, forecasts and distinct readings.

## Results

Of 288 mature station issues, 48 had no configured position for this test and 190 lacked the required earlier observations. We scored 4,713 paired forecasts from 50 station issues at nine gauges across 21 publications. The only two archived salinity points were check-only, so no salt result was possible.

Equal-site temperature RMS error was 0.910 °C as released, 1.062 for holding the earlier reading and 0.949 for holding the prior mean. Shifting the local series gave 0.942. Transferring forecast changes by distance gave 0.888, against 0.910 and 0.900 for the two connected meshes. Distance transfer gave 0.946 versus 1.015 as released across 2,270 distinct station readings.

The distance result went from 0.608 to 0.547 °C over days 1–2 and from 1.062 to 0.987 on days 3–7. On days 8–14 it worsened from 1.180 to 1.219. At China Camp the full period improved from 1.780 to 1.451. At Collinsville error grew from 0.435 to 0.878. Mallard Island and Richmond also regressed by over 5%.

Three synthetic controls passed. Generalizing the shared row count to accept a score table without a holding estimate reproduced the two original study outputs byte for byte.

## Physics

The short-term shared signal does not persist for an entire fortnight. A local temperature offset can rapidly go out of date where water properties change with river flow.

## Prediction

An earlier station history anchors each series. Actual forecasts from the same release supply the other stations. The benefit over holding in a simulated outage cannot be carried over unchanged to predicting the future.

## Decision

Reject wholesale transfer. Test whether anchoring only the start, retaining local fluctuations and returning to the original forecast as water changes can limit the damage upstream.

## Limitations

This uses an earlier archived model and a fixed modern geometry for diagnostic replay. Sparse issued observations constrain the spatial test.

## Reproduction

Use issued.py with the December 31 scoring snapshot root, the frozen native cycle directory for geometry and a new result path. Run pytest on test_issued.py and on the accompanying bay_water_memory study.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Verified the paired forecast targets. All network methods missed the long-lead safeguard.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-issued-memory-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-issued-memory-20261231.json)
