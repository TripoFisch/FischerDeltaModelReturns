# Is the missing freshening already visible at Holland Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/holland-bacon-gradient-20261228.html) · Delta salinity · 2026-12-28 · completed

The bias at Holland Cut was the larger part of the Bacon Island error in October and on both November starts. September had a larger error between the gauges.

## Question

The first budget identifies persistent supply through channel 115 and net transport into the north end of 106. How much of the Bacon Island error is already present at the upstream gauge? Does the model carry the wrong conductivity into Holland Cut or change it by the wrong amount on the way to Bacon Island?

## Method

Regenerate the four repaired water histories and grouped transport controls from the signed historical packages. Add a read-only observation at Holland Cut near Bethel Island in 117. Match predictions, observations and baseline on the original clocks. Require exact equality of the ten other station series to the recorded control, original station coordinates and transport budget. Calculate Bacon error = Holland error + error in the change from Holland to Bacon. Report same-time pairs, plus Holland 6, 12 and 24 hours earlier than Bacon. Keep the original issue boundary, never use a pre-issue lead as a predicted outcome. Report observed and modeled mean changes, signed errors, timing coverage, RMSE and the last-reading comparison. Do not select a best lag.

## Measured

Require at least 24 valid pairs at each lag. Compare absolute mean upstream error and absolute mean error in the difference. Prioritize one mechanism only where its contribution is larger and in the direction of Bacon bias at all four offsets. If supported periods disagree, report by start. Do not pool missing starts, substitute a different solver, or adjust any initialization, speed or concentration. Stop if the inputs, station histories, water hashes or tracer budget fail to reproduce. A station difference is not a measured travel time or a causal salt source.

## Results

Same-time mean errors at Holland were +10.8, +127.6, +111.3 and +118.9 µS/cm. The change from Holland to Bacon added +24.0, +63.2, +10.3 and +49.7 µS/cm of error.

Measured conductivity dropped between gauges on both November starts. The model showed a rise. All three earlier Holland time offsets retained the same priority on every start.

The ten original predictions matched at every time. Relative mass residuals were at most 3.81 × 10⁻⁸.

## Physics

Three periods warrant an upstream source check. Channel mixing and the separate September gradient still need investigation.

## Prediction

On matching pairs, holding the last measurement beat Sturgeon at Bacon Island all four times. At Holland, Sturgeon won only in September.

## Decision

Keep the original model. Trace both ends of channel 117.

## Limitations

Archive periods start September 3, October 3, November 2 and November 19, 2026. Use frozen-20261204 for the first three and nov19-frozen for the fourth. Require the make_fields checks against bay_tidal_flux_20261228 and identical held-out Bacon observations, plus the archived Holland verification rows. Match availability exactly and check for absent hold values. Holland supplied initialization information. Measured boundary forcing in historical replays prevents a live skill claim. No post-issue station data allowed in state preparation. No protected reserve, production edits or DSM2 forecast claim.

Different gauges do not follow a single parcel. Travel time and dispersion cannot be inferred from mean gradients alone.

## Reproduction

Run python gradient.py --check in tools/validation/bay_exchange_20261228. The methods page documents the full hydraulic and transport regeneration.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the local compute server after the 2.1.3 checkpoint. Keep the original model. Trace both ends of channel 117.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/holland-bacon-gradient-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/holland-bacon-gradient-20261228.json)
