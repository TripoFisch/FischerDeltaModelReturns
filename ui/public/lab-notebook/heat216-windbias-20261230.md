# Could an unknown thermometer offset erase the relative-wind advantage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-windbias-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The relative-wind station gain survives the assumed gauge errors. The direct channel advantage is fragile when a single August launch or an influential gauge is omitted.

## Question

For fixed temperature forecasts, how large would observation offsets need to be to reverse the apparent improvement from the relative direction of water and wind?

## Method

Subtraction of squared errors cancels the quadratic term in a shared observation error. The resulting paired advantage is linear in any hypothetical temperature offset. Independent bounded offsets for each gauge, shorter periods of fouling, or measurement-by-measurement quantization can have different leverage. This sensitivity concerns evaluation only and does not address assimilation of inaccurate inputs.

## Measured

Direct and adjusted estimates with the earlier matched station errors, plus exact worst-case bounds on the equally weighted mean squared error difference at fixed forecasts.

## Results

Registered before comparing these estimates.

All 39 station-start combinations and 50,345 temperatures reproduced the earlier paired biases and RMSE values. For this sensitivity only, equal-start mean squared error favored relative wind by 0.003016°C² for the station forecast and 0.003144°C² in the channel solver against their respective controls.

With all launches, reversing those gains via independently chosen fixed offsets per gauge requires at least 0.224°C at stations and 0.233°C in channels. Allowing a different sign for every 25-hour period lowers those thresholds to 0.216°C and 0.224°C respectively.

Omitting August 19 reduced the channel threshold for persistent offsets to 0.0245°C. Omitting BDL reduced it to 0.0442°C and dropping MAL to 0.0875°C. Against holding, the direct channel threshold was 0.0626°C overall. Holding already performed better in squared error if October 18, November 19 or Rio Vista was omitted individually.

The adjusted station estimate beat its unchanged, perpendicular and reversed wind controls and holding under both offset stress levels and every individual date or station omission. Both station and channel estimates passed those tests against the two directional controls.

## Physics

A shared observation offset changes the difference in squared errors in proportion to how far apart the predictions are. A slight improvement can therefore be stable against sensor error. Omission sensitivity still limits the evidence for the modeled water itself.

## Prediction

The station comparison alone passed these tests. The regional and coverage failures of the original experiment still govern its decision.

## Decision

Retain the directional result for research. Reject a claim of robust improvement for the simulated channel across these starts.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The perturbations apply only to the verifying observations. They do not change the values used to start forecasts. The bounds are stress tests and are unrelated to any certified sensor tolerance.

## Reproduction

Run python -IB tools/validation/heat216_optics_20261230/audit_windbias.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:11:02.666836+00:00.
- 2026-12-30 · Retain the directional result for research. Reject a claim of robust improvement for the simulated channel across these starts. Recorded at 2026-12-30T16:12:56.189037+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-windbias-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-windbias-20261230.json)
