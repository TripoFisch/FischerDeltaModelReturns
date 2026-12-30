# Does centering each flow at the time it represents improve parcel travel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-route-center-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Centering the flow on the period it represents helped even with a single stored sample. It could still miss the direction around slack water.

## Question

Does centering each flow at the time it represents improve parcel travel?

## Method

Shift the time assigned to a mean flow by half of its own interval. Preserve the time of storage measurements and run the same releases.

## Measured

Compare the distributions of hourly endpoints across channels and tenths of channels. Check the water mass left and the fraction in pools or gone.

## Results

With a 150-second correction to the flow clock alone, the average difference in the fine endpoint distribution fell from 7.94% to 2.37% at quarter-hour spacing and from 8.03% to 1.60% at five-minute spacing.

Interpolating centered quarter averages yielded 2.06%. All three beat both original schedules on the group movement tests, but individual differences in mass gone reached 0.286 percentage points.

Compared with the held reference at minute midpoints, the centered samples disagreed on direction or zero flow 9,608 and 6,365 times. Centered quarter averages disagreed 12,312 times.

## Physics

A reversal can send water back toward a different branch. The branches need consistent flows and a shared clock to carry water through a junction.

## Prediction

No field forecast skill is inferred.

## Decision

Keep time alignment as a separate control. Do not shift storage times or assume that a clock correction alone preserves reversals.

## Limitations

Each hour holds the outermost rate if interpolation needs an unavailable neighbor. The test uses the native engine and synthetic release positions, without browser rendering.

This tests numerical consistency. Forecast improvement remains unverified.

## Reproduction

Follow the methods to check the summaries or repeat the encoded transfers and native releases using the three verified water histories.

## Record history

- 2026-12-30 · Registered before inspecting the comparisons.
- 2026-12-30 · Keep time alignment as a separate control. Do not shift storage times or assume that a clock correction alone preserves reversals.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-route-center-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-route-center-20261230.json)
