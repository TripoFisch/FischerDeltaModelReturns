# Can a measured tidal excursion carry the Old River start into connected feeders?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/old-river-incoming-reach-20261228.html) · Delta salinity · 2026-12-28 · completed

Widening the salt update into reversing feeders reduced Bacon Island error by only 0.2%.

## Question

Does replacing a sharp salt boundary with a flow-supported transition improve Old River without damaging the neighboring channels?

## Method

Keep the current wet-cell inventory and change only the initial tracer in a connected feeder beyond an existing update. A sharp end to a correction can import the old concentration on the next tide. Use the largest uninterrupted volume flowing toward the junction during the preceding 25 hours. Taper the adjacent corrected end's increment linearly to zero over that volume in the feeder, capped at one channel. Require both flow directions during history. At shared ends average the incident corrected ends. At two corrected ends limit each taper to half the reach. Preserve clipping and all flow, mixing and geometry. No station multiplier, lead correction or tuning. Book additions and removals explicitly. No change to the pre-existing tapered approaches or their memory. Extend the 35-channel OH4 start only. Skip all other configured initialization footprints and approaches. The blind primary is Bacon Island. Guard Highway 4, Victoria Canal and the held sites.

## Measured

Require a gain exceeding five percent in primary full-window RMS across all supported starts on their matched samples, better pooled MAE, no loss of primary full-window RMS in any supported event, no more than five percent harm at any supported site and band and no loss of prior hold victories. Require at least two distinct supported starts and 24 matched observations per site and band for decisions. Show smaller samples separately. Guard the other original verification stations. Even success only qualifies a candidate for independent follow-up without matching operational controls.

## Results

There were 1,650 matched readings on two supported dates. Each improved slightly without a loss to the guard gauges. The pooled change failed the required 5% gain.

September RMS changed from 44.63 to 44.62 versus 41.36 for holding. November 19 changed from 171.22 to 170.80 versus 19.72.

## Physics

The inflow volume measured during the preceding tidal day limits the added reach. The tracer change was explicitly counted and water stayed identical.

## Prediction

Bacon Island RMS fell from 84.02 to 83.85 µS/cm. Absolute error fell from 63.91 to 63.82. Holding the last reading still won on both starts.

## Decision

Reject the wider Old River initialization. Nothing was deployed.

## Limitations

Highway 4 was unavailable for the October 3 and November 2 starts. Their controls remain visible. Neither counted as a successful update.

These are historical experiments with no matched DSM2 forecast. The early periods used observed boundary conditions. The November 19 archive is sparse and ends after 332 hours. Measurement times alone do not establish real-time availability.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_tidal_flux_20261228. The reports can be checked from the archived arrays with Python, NumPy and pytest. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Reject the wider Old River initialization.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/old-river-incoming-reach-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/old-river-incoming-reach-20261228.json)
