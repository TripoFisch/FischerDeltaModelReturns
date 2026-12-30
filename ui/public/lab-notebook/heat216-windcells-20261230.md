# Does resolving each bend and each tidal flow reversal improve the moving-water correction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-windcells-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Resolving the changing current and bearing within a channel left the relative-wind score almost unchanged. It reproduced the same inland weakness.

## Question

Can a resolved current and local bearing across a transport cell rescue a directional heat-exchange effect that was uneven across stations?

## Method

A channel can change direction from one reach to the next. Its upper and lower ends may even carry water in opposite directions as storage changes. Multiplying a spatially averaged current by a spatially averaged tangent then misses wind work where flow and orientation change together. The previous [reach average](slip.md) separated two directional controls but failed the inland safeguard.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

The direct replay resolved 6,278 transport cells and 551 mapped reaches. Wet-area and time coverage was 98.72–99.18% on native wind intervals. Opposing end flows accounted for 6.59–6.85% of supported surface and time across the seven cases. The adjustment to wind speed was 0.203–0.238 m/s RMS.

Modeling local current and orientation together gave 0.813965°C channel RMSE and 0.539282°C station RMSE. The simpler channel approach gave 0.813964°C and 0.539221°C respectively. These extra digits show the size of the numerical effect only. The unadjusted controls were 0.81555°C and 0.54180°C. Holding gave 0.84688°C.

Resolving current alone returned 0.813966°C and 0.539222°C. Resolving bends alone returned 0.813963°C and 0.539282°C. All three treatments improved five launches and three stations against the static channel, improved western error and increased inland error.

## Physics

Opposing flows really occur within the simulated water network. A finer resolution of this heat-transfer term alone has negligible leverage on the sampled temperatures. This does not test the importance of bends for flow routing or mixing.

## Prediction

The treatment failed the registered comparisons with the simpler reach calculation and the two component alternatives. Its differences are too small for a physical or operational claim.

## Decision

Reject the finer wind correction. Retain the cheaper reach calculation only as the experimental control.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The end-flow interpolation conserves the supplied channel average. The thermal test has no observations of surface currents or cross-channel wind.

## Reproduction

Run python -IB tools/validation/heat216_optics_20261230/audit_optics.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:09:15.434286+00:00.
- 2026-12-30 · Reject the finer wind correction. Retain the cheaper reach calculation only as the experimental control. Recorded at 2026-12-30T16:20:33.876031+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-windcells-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-windcells-20261230.json)
