# Can channel shape explain the eastern Discovery Bay tide error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-pressure-20261229.html) · Discovery Bay · 2026-12-29 · completed

The eastern tide verdict changes with the assumed pressure drop. The mapped section record leaves the inner 232 m without a supported cross section.

## Question

Does using surveyed sections in place of a straight distance fraction preserve the western tide improvement without worsening Indian Slough?

## Method

Use the same measured gauge positions and endpoint solutions. Integrate three candidate pressure gradients over the earlier survey and check exact stage-error propagation against omitted positions.

## Measured

Paired centered stage error in feet for DBI, DBD and their difference. Preserve hourly, early and late checks across six dates.

## Results

Of 44 sampled positions at the nominal 1 m level, 23 had supported sections. The first was at 92 m and the last at 382 m along the 614 m approach. DBI projects to 305 m but lies 58 m off this axis. All 864 omitted-position error checks agreed within 0.000001 ft.

Distance alone assigns DBI 49.6% of the total level difference. Weighting by acceleration assigns 13.9%. Friction alone assigns 2.8%. Allowing discharge to decline along a blind arm assigns 61.4%. These estimates use extrapolation at both ends.

With linear distance, six-date mean centered error at DBI was 0.255 ft in the original model and 0.282 with two basins and inertia. Weighting by friction gave 0.295 and 0.293 ft. That small matched gain came from a substantially worse original-model comparison. With blind storage the same pair gave 0.246 and 0.280 ft.

At western DBD the same split improved mean error from 0.321 to 0.285 ft. The friction interpretation gave four or more full-period improvements in both stations and their difference in only 26 of 45 trace, level and location combinations for that split. No other gradient achieved this consistently. The earlier nearby conductivity losses remain.

## Physics

A narrow section can concentrate head loss. Projected distance is therefore a weak surrogate for hydraulic support. The inner gap and unknown continuity dominate a positive interpretation here.

## Prediction

No robust combined gauge improvement. The western signal persists but the east depends on the section assumptions.

## Decision

Retain the original operational geometry. Test a finite wave and bound the effect of any static pressure distribution before attributing the discrepancy to the survey gap.

## Limitations

The axis misses the gauge laterally. Incomplete underwater coverage requires explicit assumptions for unsupported sections.

## Reproduction

From this directory run python inlet_pressure.py with NumPy and the original sibling study. Set DISCOVERY_RECORDS only when the sixteen input files sit in another read-only directory. sources.json gives the frozen byte digests. Results contain all four original configurations and preserve matching support.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the four paired pressure operators and retained all alternate survey interpretations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-pressure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/discovery-followup-pressure-20261229.json)
