# Does the shoreline or the bed respond more slowly?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/emmaton-shear-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Reversing the assumed lag improved a single day of the vertical range test.

## Question

Does near-bed velocity lead the surface in a reversing tide, or is slow bank conveyance the important lag?

## Method

Use the same six streams and relax the upper current toward its equilibrium on H/u*, leaving the lower current to close the instantaneous section total. Separately lag the two banks on H/u* and let the middle column close the total by depth-weighted redistribution. Third, test an oscillatory boundary layer. Use the linear response to a varying core velocity, with a depth-averaged adjustment time H/u* and a complementary vertical split that conserves the section. First two use the mixing control. Third uses the combined stability and convective response. Compare both signed probe contrasts and bulk skill.

## Measured

Require conservation and original west-reversing-columns and emmaton-stability limits. Keep this a hypothesis in the absence of local current profiles. A stronger but wrong-way signal is a failure. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Delaying the upper current met the signed daily range criterion once under each clock. Delaying the banks or changing the response of the depth profile did not meet it on any day.

The largest median range ratio among the three was 0.22 in daylight time. All three failed the broader station checks.

## Physics

Equal and opposite flow changes kept water volume intact. Local velocity profiles are still missing.

## Prediction

The six observations do not support any of these current splits.

## Decision

Retain the previous bulk output. Prioritize simultaneous current and probe profiles.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the previous bulk output. Prioritize simultaneous current and probe profiles.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/emmaton-shear-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/emmaton-shear-20261228.json)
