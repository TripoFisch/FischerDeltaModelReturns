# Where do the salt level and tidal timing go wrong?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-reversal-audit-20261228.html) · Delta salinity · 2026-12-28 · completed

Threemile mostly turns on time but moves too much water. Rio Vista turns early.

## Question

Does flux through the connected routes explain mean errors at Bacon Island and Middle River? Are missed reversals the likely cause at Threemile, Rio Vista and Emmaton?

## Method

Reproduce the previous local start, inspect mapped flow directions and the DWR terrain, record the incoming and departing salt proxy and water by port at both ends of each target. Resolve the pre-issue inventory and the level versus tidal component by channel, direction and time. Compare observed flow or stage with the solver where aligned observations and signs exist. Distinguish principal lunar conductivity timing from flow reversals. Compare sensor and reach geometry. Check available pre-issue monitoring and all evaluation support. Diagnose only. Register new candidates separately.

## Measured

Verify all six original water digests and sampling calendars. Reject a changed control over 1e-5 at any of 43 sites or a relative tracer budget discrepancy over 1e-6. Do not infer an additional passage from height alone or use a target measurement as a boundary.

## Results

All 43 control series reproduced exactly on each start. At Threemile 299 of 323 matched crossings were within 15 minutes. At Rio Vista 20 of 323 were that close.

Median absolute timing error across starts was 5.52 minutes at Threemile and 27.58 at Rio Vista. The median absolute M2 flow amplitude error was about 250 and 45 cubic metres per second respectively.

Highway 4 left the paired correction unavailable in four starts. The sign and support of nearby observations became separate questions.

## Physics

Timing of peak conductivity need not equal timing of a reversal.

## Prediction

The four discharge records are independent of the tracer scores.

## Decision

Separate excessive transport from late or early water. Test the starting inventory independently.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.

Discharge is provisional. Model flow is interpolated to a point along each reach.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Separate excessive transport from late or early water. Test the starting inventory independently.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-reversal-audit-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-reversal-audit-20261228.json)
