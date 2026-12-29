# Does a drain sample represent all the land connected to its model node?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/drain-history-identity-20261229.html) · Delta water sources · 2026-12-29 · completed

The area accounting is compatible with both Upper Jones outlets belonging to the same island. Several other sampled outlets must drain land beyond their named island under these maps.

## Question

What is the largest fraction of a node's drainage area the sampled island could account for?

## Method

Compare the island's split fractions at multiple outlets with each outlet's total upstream land area.

## Measured

Upper bounds on drainage area shares and possible unrepresented return sources.

## Results

All 40 mapped subareas had complete drainage splits and matching land records. At 34 of 88 island and outlet combinations, the sampled island could account for less than 95% of the modeled drainage area.

For Upper Jones, 14.29% of island drainage goes to node 115 and 85.71% to node 121. Their total upstream areas of 3.90 and 23.40 square kilometres both imply about 27.30 square kilometres for the island. The departures from proportionality are consistent with rounding.

At Holland Tract node 216 the sampled island can explain at most 63.48% of the assigned area. At Pescadero node 167 the upper bound is 85.42%. At Jersey node 45 it is 24.67%. These are upper bounds on area shares only.

## Physics

The maps do not require an unrepresented island at node 121. Shared drainage proportional to the recorded split is still possible. The calculation cannot establish pump volumes, return concentration or present land use.

## Prediction

This is a survey consistency check. No forecast was changed or scored.

## Decision

Keep node-specific fields. Verify the source assignment and operating history at both Upper Jones outlets before replacing either concentration.

## Limitations

A land area bound cannot measure pumping flow. Both files derive from DeltaCD and cannot validate its mapping independently.

## Reproduction

Run the accompanying source study scripts from the guide against trusted experimental histories. Verify the compact evidence independently.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked all mapped land fractions from the crosswalk against the aggregated drainage areas. No new field observations were inferred.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/drain-history-identity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/drain-history-identity-20261229.json)
