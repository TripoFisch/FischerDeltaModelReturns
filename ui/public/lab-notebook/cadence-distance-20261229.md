# Does the distance water has travelled predict a velocity reversal better than elapsed time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cadence-distance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Slowing the drag response around slack water failed to rescue it. Separating flood from ebb recovered detections but also increased false alarms.

## Question

If a parcel moves slowly, some shear might survive until enough water has passed to replace it. Is a distance clock more useful than a fixed decay time?

## Method

Use exactly the same two-layer inputs and controls as the fixed drag test. Replace elapsed relaxation time by cumulative absolute motion in the predicted current, scaled by each training record’s root mean square speed times one hour. Compare a pure distance response, a half-time half-distance rate and a separate response to flood and ebb stresses. Initialize and score identically, excluding less than three accumulated relaxation lengths from training after gaps. Preserve the common velocity exactly. The estimated length is a scale hypothesis, without a site lookup. Include a synthetic check on the rate, decay and a period of slack water.

## Measured

Retain paired metrics by site and issue, day 14, opposition hits, false alarms, missed turns, 90-minute penalized timing both ways and held last readings where available. Check the mean to 1e-12 m/s, causal input and earlier controls. Require lower root mean square error across both archives, better detection without more false alarms, no worse penalized timing either way, no site regression above 5% and independent confirmation before promotion. Use issue month blocks within USGS. Treat the sparse NOAA dates as descriptive only.

## Results

The pure travel-distance response found 153 USGS opposing samples and made 414 false calls. The blended clock gave 150 and 405. The earlier tidal estimate gave 269 and 633.

Separating directions raised the USGS count to 253 with 684 false calls and a mean error of 0.137720 m/s. NOAA error was 0.147626 versus 0.145473 for the tide. No NOAA site improved. One NOAA site regressed more than 5% under the blend.

All three alternatives beat the last complete reading on the 30 matched issues. The unit checks for constant flow, slack, reversal, split-stress accounting and gap restart passed.

## Physics

A pure distance memory persists during slack as intended. It cannot by itself distinguish the source of a vertical density contrast.

## Prediction

Keeping a memory in space rather than time did not improve the velocity estimates in either archive.

## Decision

Reject direct replacement by this distance response.

## Limitations

The local travel distance was inferred from the historical speed scale. No measured exchange length or depth profile set this distance.

Add the same 27 eligible 2021–22 USGS site-months as the previous seven-frequency forecast study to the previously opened NOAA profiles with 28 days before the 2013-08-27 Bay and 2019-09-29 Hudson cutoffs and 14 days after. The three Bay sites share a date. All 31 target intervals have been inspected. Use the same full timestamp pairs, coverage, bins and orientation as the tide-prediction transfer test. Leave the USGS 2023 shelf closed. No true competitor has a matched two-layer record here. This diagnostic uses archival data and cannot prove when the readings were delivered.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cadence-distance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cadence-distance-20261229.json)
