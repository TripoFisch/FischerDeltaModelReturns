# Can measured river heat explain Rio Vista errors in a full replay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-direct-attribution-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Using later Freeport measurements in a full replay reduced Rio Vista's remaining error from 0.471 to 0.387°C. The other five sites worsened. This helps explain one station's error. It gives no new forecast skill.

## Question

Does the earlier diagnosis survive a direct simulation, including heat variations within a day?

## Method

Make two retrospective replays on each of the seven existing starts. In the first, add the measured daily temperature difference to water entering from the Sacramento River. In the second, retain the measured differences within each day and keep exactly the same total added heat. Do not alter the water history, prior temperature state, atmosphere or any other source.

Use only days with at least 48 measured receiving intervals covering 80 percent of entering volume. Give missing quarters the daily increment, and change nothing on unsupported days. Compare the resulting changes with the earlier approximation, a mathematical reversal of their sign, and the unchanged predictions.

## Measured

Compare 50,345 matched downstream quarters in six channels. At Rio Vista separate times before the first measurable heat signal and times from its first peak onward. Test signed heat balance and mean root mean square error on all seven starts and with each start left out.

## Results

The direct daily adjustment reduced mean Rio Vista solver error from 0.493 to 0.420°C. Applying the same change to the combined station estimate reduced its error from 0.471 to 0.387°C. Reversing that change increased the combined error to 0.632°C. Removing any start left gains above 0.041 and 0.050°C, respectively.

One October start had no usable daily input and the other changed Rio Vista error by only three billionths of a degree. The strict counts of five and six improvements include that negligible difference. Of the five dates with appreciable effects, four improved in the solver and five in the combined estimate.

Before the first detectable response the combined error stayed near 0.222°C. From the first peak onward it fell from 0.535 to 0.428°C. Using measured changes within each day gave 0.388°C overall at Rio Vista. The daily heat additions agreed to within five parts in ten quadrillion.

The former shifted-pulse approximation differed from direct transport by over 0.05°C on four starts. Across all sites the combined error fell only from 0.542 to 0.538°C. The other five station averages worsened, by up to 0.0284°C. Leaving out one start could reverse the overall gain.

## Physics

Incoming temperature can explain part of the delayed Rio Vista residual in this model. Changing the timing within each day while conserving heat had little effect there. The result does not explain the whole Delta.

## Prediction

No forecast claim is possible. Measured future values served only to test a mechanism.

## Decision

Focus on predicting daily upstream heat before issue and check adverse effects outside Rio Vista. Do not feed later observations into the forecast.

## Limitations

These replays use observations that were unavailable at forecast time. Shared weather and sensor error could explain some correlation. The first two five-minute steps retained their original transition from issue. All observed source flows were positive, so a separate synthetic test checks withdrawals.

The initial record specified both replays. The linked plan file mistakenly held the preceding protocol. The intended text was restored before examining scores, as documented in the registration note.

## Reproduction

Run review_origins.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered direct daily and within-day tests before running either measured-input replay.
- 2026-12-30 · Corrected the two protocol links before reading results. Their initial contents came from the preceding study. The registration note records the timing and the prior texts. Kept the original five-minute interpolation and applied the increments relative to quarter-hour values.
- 2026-12-30 · Completed fourteen retrospective heat replays. The Rio Vista response persisted, with weak support on two dates and adverse effects elsewhere.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-direct-attribution-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-direct-attribution-20261230.json)
