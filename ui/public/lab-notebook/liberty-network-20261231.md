# How sensitive is the Ryer Ferry tide to terrain-based marsh storage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-network-20261231.html) · Forecast scoring · 2026-12-31 · completed

Putting less of Liberty Island in the north helped Sutter but lost much of the Shag improvement. Neither the map allocation nor either hydraulic travel map held up against the previous one-third test.

## Question

Do the gains at Shag Slough and Ryer Ferry survive when the northern storage fraction follows the island terrain and its connected water paths?

## Method

Keep the original area at every stored elevation and replace only the fraction draining north. The three alternatives allocate storage by the northern third of the mapped footprint, first arrival across wet ground or first arrival allowing for depth. Keep the contact areas and two-way exchange paths fixed.

Run each of the three alternatives with both surveyed channel representations, each of three wetland combinations and all six previously examined starts. Verify 108 predictions, including their water accounts, before reopening the same station evidence. Report stronger-current sign errors, timing, upper-stage flows, each supported week and ten-site comparisons.

## Measured

Discharge root mean square errors in cubic metres per second, mean-removed stage errors in metres, strong-sign opposition and fitted tidal amplitude and timing discrepancies. Site summaries count each supported location once. Sensitive comparisons retain both Shag positions separately.

## Results

All 108 hydraulic solves passed their numerical checks. None of the 264 available Shag or Ryer comparisons with one start removed beat the corresponding one-third control. This count describes repeated sensitivity checks on six shared dates.

With the full linked geometry and distributed sections over the later starts, the one-third test had discharge errors of 31.28 m³/s at Shag and 207.45 at Ryer. The geographic partition gave 43.68 and 217.04. The depth-dependent route gave 51.48 and 219.86, close to the constant-speed route at 51.40 and 219.84. Retaining resistance in one equivalent section led to the same decision.

The depth-dependent route increased Shag’s twice-daily amplitude error from 26.35 to 58.61 m³/s at the state location. Ryer’s mean absolute phase difference rose from 4.51 to 4.82 minutes. Sutter’s flow error fell from 29.05 to 28.31 m³/s and opposed strong currents fell from 236 to 208. Steamboat moved from 44.37 to 44.25, still above the original Sturgeon and matched DSM2 errors of roughly 41.6.

Against the original Sturgeon, the later linked depth case cut discharge error pooled across 46,221 matched readings from 206.65 to 95.32 m³/s. Individual discharge errors increased at five of ten sites. Mean-removed stage improved at all ten. In the earlier interval the Miner error rose from 24.55 to 108.81 m³/s, consistent with a previously identified operation-date problem.

## Physics

Water transfer through the two-way passage remained consistent with storage change. A first arrival describes where a pressure signal arrives earliest. It does not locate the divide in oscillating flow. Geometry alone did not support the earlier, much larger northern allocation.

## Prediction

Shag and Ryer continued to beat the unmodified models with a connected wetland. The better Sutter result coincided with other losses and remained conditional on questionable operation dates. These are historical replays of previously seen measurements.

## Decision

Reject the three new allocations. Keep the prior one-third case as a diagnostic control only. Test the separately documented Little Holland compartment while preserving total area, and keep its routing decision distinct from the storage allocation.

## Limitations

The date groups contain two earlier and four later starts. Station support varies. The November 19 run has a shorter last week and Steamboat has only two well-supported later starts. Neither surveyed geometry nor nominal area divisions verify the operating dates of mapped contacts.

The strongest station controls are reused observations. A pooled result in cubic metres per second gives more weight to larger flows. Earlier evidence does not identify a unique hydraulic connection or confirm individual sensors.

## Reproduction

Use the ryer-sections environment and controls. Run marsh_flow.py with the same ARCHIVE_BASE, REFERENCE and fresh output folder, the partition, channel variant and DAY:MODE labels listed in the protocol. Generate all 108 attempts.

Run grade_marsh.py PRIVATE LAB216 REFERENCE SPUR_SCORE SECTIONS RUNS NEW_SCORE. Copy the aggregate subfolders only. Run verify_marsh.py to recheck source identity, transfer directions, water balance and the decisions.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject the three new allocations. Keep the prior one-third case as a diagnostic control only. Test the separately documented Little Holland compartment while preserving total area, and keep its routing decision distinct from the storage allocation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-network-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-network-20261231.json)
