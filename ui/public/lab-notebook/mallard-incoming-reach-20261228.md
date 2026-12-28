# Can incoming tides carry a better marsh starting concentration?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mallard-incoming-reach-20261228.html) · Delta salinity · 2026-12-28 · completed

First Mallard got slightly worse overall when the start reached farther into the surrounding channels.

## Question

Will a flow-supported transition beyond the First Mallard start reduce the salt loss at the fork?

## Method

Keep the current wet-cell inventory and change only the initial tracer in a connected feeder beyond an existing update. A sharp end to a correction can import the old concentration on the next tide. Use the largest uninterrupted volume flowing toward the junction during the preceding 25 hours. Taper the adjacent corrected end's increment linearly to zero over that volume in the feeder, capped at one channel. Require both flow directions during history. At shared ends average the incident corrected ends. At two corrected ends limit each taper to half the reach. Preserve clipping and all flow, mixing and geometry. No station multiplier, lead correction or tuning. Book additions and removals explicitly. No change to the pre-existing tapered approaches or their memory. Apply only to unassigned channels next to the First Mallard start, leaving existing 515 and 522 tapers alone. First Mallard is primary. Check Second Mallard and the independent gauges.

## Measured

Require a gain exceeding five percent in primary full-window RMS across all supported starts on their matched samples, better pooled MAE, no loss of primary full-window RMS in any supported event, no more than five percent harm at any supported site and band and no loss of prior hold victories. Require at least two distinct supported starts and 24 matched observations per site and band for decisions. Show smaller samples separately. Guard the other original verification stations. Even success only qualifies a candidate for independent follow-up without matching operational controls.

## Results

On November 2 First Mallard worsened from 1.126 to 1.133 PSU. On November 19 it improved from 1.092 to 1.090. Second Mallard also worsened on the earlier date.

For November 19 the hold errors were only 0.345 and 0.534 PSU at First and Second. A wider starting field does not account for the discrepancy.

## Physics

The candidate used the previous 25 hours of flow to taper the initial correction in unassigned feeders. Channels 515 and 522 kept their existing tapers. The existing channel 491 storage was unchanged.

## Prediction

First Mallard RMS rose from 1.1090 to 1.1116 PSU over 2,642 readings. Holding the last reading beat both versions on each start.

## Decision

Reject the wider marsh initialization. Nothing was deployed.

## Limitations

The reserve observations initialized First Mallard. Second Mallard was independent. The original marsh water discrepancies were common to both arms.

These are historical experiments with no matched DSM2 forecast. The early periods used observed boundary conditions. The November 19 archive is sparse and ends after 332 hours. Measurement times alone do not establish real-time availability.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_tidal_flux_20261228. The reports can be checked from the archived arrays with Python, NumPy and pytest. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Reject the wider marsh initialization.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mallard-incoming-reach-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mallard-incoming-reach-20261228.json)
