# Does a regional forecast of wind direction transfer to the moving-water heat calculation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-localwind-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Local forecast vectors rotated the wind at the channel by 11–21° on average. That barely changed the water temperature score and left the inland error larger.

## Question

With modeled current and the common wind speed held fixed, does spatial interpolation of pre-issue wind vectors improve the direction correction across Delta channels?

## Method

The four weather stations have weak coverage, especially inland. They suggest that local forecast directions could improve on the center. A direct water calculation can test this without giving post-issue measured winds to the solver.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

The five archived weather series represented four unique grid locations. The weighted directional difference from the center ranged from 11.14° to 20.73° by launch. The eligible water covered 98.72–99.18% of area and time inside native wind support. The relative speed change against the static calculation was 0.194–0.234 m/s RMS.

Inverse-distance interpolation gave channel RMSE of 0.81399°C and station RMSE of 0.53917°C, compared with 0.81396°C and 0.53922°C using the center direction. The nearest grid gave 0.81398°C and 0.53922°C. Uniform weighting gave 0.81422°C and 0.53929°C. The small differences have no established observational significance.

Compared to the static calculation at 0.81555°C channel and 0.54180°C station RMSE, local direction reduced western channel error by 0.00548°C and increased inland error by 0.00283°C. Three of the six station channels improved. Holding the last reading gave 0.84688°C.

## Physics

The native forecast includes broad regional gradients. Relative wind speeds and transported temperatures changed too little with those directions to explain the regional error contrast.

## Prediction

The candidate did not beat the earlier relative-wind calculation or the nearest grid across both scores. All three variants missed the existing station and regional safeguards.

## Decision

Reject the spatial direction refinement for the present heat calculation. Preserve the air verification separately from the channel forecast.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

All cases keep a common forecast wind magnitude and a depth-average current. Meteorological grid locations differ from the water stations. Local wind exposure and vertical shear remain unresolved.

## Reproduction

Run python -IB tools/validation/heat216_optics_20261230/audit_optics.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:15:58.154512+00:00.
- 2026-12-30 · Reject the spatial direction refinement for the present heat calculation. Preserve the air verification separately from the channel forecast. Recorded at 2026-12-30T16:24:09.638534+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-localwind-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-localwind-20261230.json)
