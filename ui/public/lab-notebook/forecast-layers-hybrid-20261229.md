# Does a locally timed tide improve both halves of the water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-hybrid-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The combined forecast lowered 14-day current error from 20.84 to 11.60 cm/s and vertical conductivity difference error from 1,608 to 1,219 µS/cm. Most opposing currents still escaped detection.

## Question

Can we combine the friction-modified astronomical mean with a prelaunch tidal state estimate of the vertical difference while protecting the winter transition?

## Method

Use an unmodified delayed plus stress tide, the tide with the previously specified astronomical phase analog for shear, and a combination with prelaunch background. For each target, compare the closing 25-hour shift with the direction of the fitted linear fortnight trend in the compound residual. Where the signs agree, limit the shift to the smaller magnitude of the closing residual and the fitted intercept at launch. Where the signs disagree, keep zero adjustment. Apply this background equally to both current halves.

Keep the direct compound level, the earlier travel analog and an equal blend with the shifted delayed plus stress forecast for salt. Report each variant on the full calendar. Include a fresh reconstruction with a file-access guard preventing reads from the target directory during generation. Do not use target-dependent availability to choose any model.

## Measured

Require reduction relative to the original seven-band and prior mean controls across eligible sites, report first five days and second week, and compare to the strongest separate candidates. Retain common reversal errors and counts. A single adverse issue against strong controls blocks selection.

## Results

The combined current forecast beat the seven-component tide on all six eligible launches. Mean RMS fell from 17.42 to 11.68 cm/s on days 1–5 and 21.50 to 11.31 in week two. Without the background adjustment the full-window result was 11.80, with stronger summer forecasts.

On the same 282 turns into flood and 306 into ebb, mean absolute errors fell from 27.82 to 15.16 minutes and 23.07 to 21.07 minutes respectively. Correct opposing-flow detections rose from 25 to 50 of 227 measured quarter hours. False alarms fell from 126 to 59.

The signed conductivity estimate beat seven bands at all four supported issues. At Bay Point the three-date average fell from 1,813 to 1,322 µS/cm. January fell from 2,900 to 1,649. Toland in August 2021 has limited prelaunch current support and uncertain upper height.

A guard rejected the attempted sentinel access to the target folder. Forecast generation then completed under the same guard, with digests checked before scoring. These seasons had already been used for development.

## Physics

The current method combines local tidal delay, signed stress, analog shear and a background residual. It describes two measured velocity halves and a separate point chemistry difference. It cannot enforce channel-scale water or salt conservation.

## Prediction

The event-time replay is promising. Summer current regressions against the unadjusted stress and shear method, weak opposing-flow capture and missing historical release times prevent promotion.

## Decision

Freeze the combined and unadjusted methods for an independent study. Require matched competitors, true launch-time inputs and measured vertical exchange before any operational decision.

## Limitations

This is a follow-up on the same development record. Trends can agree under a temporary weather event. This is a measured-layer forecast rather than a closed salt or water budget.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Freeze the combined and unadjusted methods for an independent study. Require matched competitors, true launch-time inputs and measured vertical exchange before any operational decision.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-hybrid-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-layers-hybrid-20261229.json)
