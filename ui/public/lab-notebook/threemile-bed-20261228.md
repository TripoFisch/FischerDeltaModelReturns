# Can bend resistance fix Threemile without adding artificial storage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-bed-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Extending the friction path fixed some of the local flow excess and damaged salt predictions elsewhere.

## Question

Does the model need more hydraulic resistance where the path bends or contracts?

## Method

Hold volumes, sections, section locations, clocks, existing restart and lengths fixed. Test three independent mechanisms on channels 309 and 310. First translate the map arc into friction length alone by multiplying Manning n by the square root of mapped over native length. Second transfer the existing layered bend loss law to the stage-dependent conveyance. Third transfer only its symmetric contraction law. Preserve every surveyed width and use perimeter only to encode resistance. No future gauge calibration.

## Measured

Require lower median tidal amplitude error at Threemile, lower flow RMSE on most starts and lower full conductivity error on most supported dates there. A zero-effect mechanism, nonfinite geometry or failure of the numerical solver disqualifies the candidate. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Across six starts median discharge RMSE fell from 220.30 to 174.32 m³/s. The mapped path improved Threemile conductivity on all five supported starts, a median 8.30% gain. The worst full-run loss was 38.55% at Bacon Island. Wins over holding fell from 96 to 92 out of 231.

The bend law added 15.11 minutes to median reversal error. Constrictions helped local flow on all six starts but raised overall mean conductivity error by 0.011%.

## Physics

Resistance affects both the size of tidal flows and the net supply delivered through the network. The effective perimeter implements a drag hypothesis at the survey levels.

## Prediction

All three alternatives failed the broader checks.

## Decision

Reject all three for model use. Trace the water paths that carry the changed salt supply.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 84ed5c45). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These six development dates have been examined before. Apparent gains are descriptive. Sensor locations and provisional readings have uncertainty. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for the six starts and matching hashes. Recheck the saved comparisons in matched.md. Full numerical runs require the original private packages. The production runner is unnecessary.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-28 · Completed the registered checks on the research guest. Reject all three for model use. Trace the water paths that carry the changed salt supply.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-bed-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-bed-20261228.json)
