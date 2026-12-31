# Does deep-channel momentum transfer from the northern forks to other Delta channels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-transfer-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

With momentum following the outer bend, all three southern test gauges improved. Gains ranged from 0.08 to 0.42%, below the planned 1% mark. Turner Cut lost slightly.

## Question

Does the same unadjusted model explain other reversing channels and remain stable across two survey depths?

## Method

We used the same three path models and equal-third control in a 553-channel network on seven seasonal starts from August 19 through November 19. Old River at Bacon Island, Old River at Highway 4 and Middle River had enough mapped sections. Four additional dates and a second survey elevation checked transfer. Repeating the northern runs reproduced all 24 original arrays and their scores.

A nonpositive path length at the first Middle River section stopped generation before measurement scoring. The documented positivity rule treated this transect as unsupported. We preserved the full and partial observation clocks. The last November trajectory has 1,328 quarter hours, four hours short of fourteen days. A strict check caught the shorter interval. We verified the original last timestamp and kept the observed support without padding it.

## Measured

Root mean square discharge error, water-level error after removing the mean difference, flow-direction contradictions, verified samples, pooled and split-week results, continuity and energy balances.

## Results

With paths crossing to the outside of the bend at the original survey level, Bacon Island went from 63.320 to 63.051 m³/s on 9,346 pairs. Highway 4 went from 59.806 to 59.713 on 9,046 pairs. Middle River went from 137.577 to 137.464 on 9,355 pairs. All three improved on the four additional dates and at the second survey level. At Middle River this reduced samples moving opposite the observed direction from 770 to 768.

Holding the last reading gave 392.035, 194.298 and 403.210 m³/s respectively on the matched archived times. Turner Cut rose from 43.328 to 43.353. The other two alternatives also missed the transfer requirement. The equal-thirds control recovered the original estimates at both levels.

## Physics

The effect at Bacon Island is consistent in direction across alternative surveys and dates. It is too small to explain most of the discharge error. Near the first Middle River section a simple curved-channel representation is not physically defined.

## Prediction

These are retrospective hydraulic perturbations with control-derived mean properties. No forward forecast or DSM2 win is established.

## Decision

Retain the original solver and move the path representation to research only. Examine what the map shows near the unsupported Middle River junction before revising it.

## Limitations

The seven open simulations include one slightly shorter period. The reference year is 2026. These are not new forward issues. The archived DSM2 series for the northern forks do not cover this set of southern channels. Holding a historical reading does not prove it was received in time.

Discharge at RRI and both fields at PPT lacked support for a pooled test. The original issue averages are from the entire computed trajectory. No sealed dates were opened.

## Reproduction

Use the Python module paths and W and X archives from fork_impedance_20261231. Run southern.py with a fresh destination and then verify.py with that same directory. Run the earlier northern controls unchanged and compare every array on their recorded clocks. The pooled table keeps shorter pre-start hold coverage separate.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Retain the original solver and move the path representation to research only. Examine what the map shows near the unsupported Middle River junction before revising it.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-transfer-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-transfer-20261231.json)
