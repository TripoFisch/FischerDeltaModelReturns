# Ten channel loops and two hydraulic corrections

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/channel-walks-20261226.html) · River budgets and transport · 2026-12-26 · completed

Ten routes repeated vertices. The flood replay reduced error at Wax Lake from 1,633.0 to 1,580.5 m³/s and at Morgan City from 692.7 to 681.8. Belle Chasse stayed at 816.6.

## Question

Which repeated sections of the mapped channel paths change simulated discharge?

## Method

Walk all 264 routes, check repeated vertices and segment crossings, then replay only channels whose hydraulic length was affected against the b37cc673 control.

## Measured

Route defects and discharge root mean square error in cubic metres per second on the same flood dates.

## Results

Ten routes repeated vertices. The flood replay reduced error at Wax Lake from 1,633.0 to 1,580.5 m³/s and at Morgan City from 692.7 to 681.8. Belle Chasse stayed at 816.6.

## Physics

Separating the map route from the length used by the solver isolates the two changes that affected the flow.

## Prediction

The result applies to the named test windows. A separate comparison is needed to establish forecast skill outside them.

## Decision

Keep the ten route repairs and the two supported hydraulic changes. Leave the other effective lengths alone.

## Limitations

Removing a loop in a drawn line does not demonstrate improved flow in that reach.

The archived review is in tools/validation/scorecard_20261225/twentieth at 09721bf23058941a2616acc7e4a097abdddda46f. This identifies the report revision. Further diagnostics are dated separately.

## Reproduction

Start with the attached report for review 20 and the exact files in its reproduction section. Use its gauge and time filters. Raw archives and production inputs may require the original compute environment. The attached files preserve the comparison criteria and results.

## Record history

- 2026-12-27 · Retrospective write-up on 27 December 2026 from preserved reports and evidence. The study date identifies the original review. This page was added later and is not evidence of advance registration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/channel-walks-20261226.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/channel-walks-20261226.json)
