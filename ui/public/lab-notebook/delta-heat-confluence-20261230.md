# Does an earlier tributary signal help downstream at Rio Vista?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-confluence-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The main tributary estimate helped Rio Vista on September 18, yet increased average error across the Delta. Repeating a single pulse also gave misleading estimates of a persistent upstream change.

## Question

Does a transported three-river signal improve the Delta, and could the upstream placement of the inflow affect the result?

## Method

Change the Sacramento inflow in seven full thermal replays. Keep archived forecasts, flows, earlier thermal histories and all other sources unchanged. Separately estimate the same effect by adding shifted copies of the previously measured response to one day of warmer water.

Apply the resulting changes to the earlier combined station estimate over a 25-hour handoff. Test the travel distance to the American River join as an alternative endpoint because the model takes the Freeport input upstream of the actual gauge. Keep all observation clocks fixed.

## Measured

Use the earlier 50,345 matched station observations over seven starts. Average errors across sites within each start and then across starts equally. Require gains on five dates, four sites and both regions with no serious regressions. Check the earlier station and daily change safeguards separately.

## Results

On September 18 the full rerun cut Rio Vista error by 34 percent. Across the seven starts Rio Vista worsened from 0.493 to 0.526°C. The full Delta error rose from 0.8156 to 0.8329°C. Only three starts improved and no station improved on average.

Adding the exact change to the previous station estimate took its error from 0.5418 to 0.5594°C. The correction beat the simpler starting estimate on three of seven dates. Error in 24-hour changes increased from 0.2512 to 0.2525°C.

At Rio Vista the shifted pulse missed the exact change by more than 0.05°C on five dates and by 0.169°C on September 3. Shortening the route reduced approximate station error from 0.5570 to 0.5554°C. It still lost to the original estimate.

## Physics

Strong temperature changes can encounter different currents on later days. A single impulse response can give the wrong downstream amplitude when repeated for two weeks.

## Prediction

One date's improvement did not persist across either region. The approximate calculations are insufficient to select an operating forecast.

## Decision

Keep the previous forecast. Rerun measured-input attribution through full transport as a retrospective test before assigning errors to an upstream source.

## Limitations

This is a historical replay with no verified delivery time for the gauge archive. The two regional representations differ. The tidal network describes roughly 19 km from its upstream node to Freeport, while the river geometry used here gives 23.43 km from the American join.

The original weak perturbations tested a smaller range of changes. Their 0.028°C maximum approximation error cannot be used as a bound on stronger pulses. The previous retrospective attribution needs a full rerun.

## Reproduction

Run review_upstream.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the downstream comparison and confluence geometry test before checking new forecast scores.
- 2026-12-30 · Seven full replays failed the aggregate checks. Recorded the approximation failure separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-confluence-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-confluence-20261230.json)
