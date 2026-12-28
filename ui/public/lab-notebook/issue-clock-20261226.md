# Which regional forecasts could actually be scored?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/issue-clock-20261226.html) · Forecast verification · 2026-12-26 · completed

Seven 120-second steps gave 840 seconds instead of 900. All eight repaired publishers wrote 96 records per complete day for 15 days. The archive yielded 21 Mississippi matches, four at Lido, one at North Spit and none at Istanbul.

## Question

Do the saved sample times and publication times support genuine forecasts in Mississippi, Venice, Humboldt and the Bosporus?

## Method

Read field headers, compare native steps with UTC quarter hours and require measurements after publication. Recover older runs only where start time and both midnight anchors agree.

## Measured

Quarter-hour records on complete days, downstream flow and level matches, use of proxy sites and recoverability.

## Results

Seven 120-second steps gave 840 seconds instead of 900. All eight repaired publishers wrote 96 records per complete day for 15 days. The archive yielded 21 Mississippi matches, four at Lido, one at North Spit and none at Istanbul.

## Physics

This tested the sample clock and eligibility only.

## Prediction

The result applies to the named test windows. A separate comparison is needed to establish forecast skill outside them.

## Decision

Keep the UTC sampling and publication checks. Exclude recovered diagnostics and distant Bosporus proxies from ordinary forecast scores.

## Limitations

Lido and North Spit also supply earlier inputs. There are too few pairs for a claim about predictive accuracy.

The archived review is in tools/validation/scorecard_20261225/twentieth at 09721bf23058941a2616acc7e4a097abdddda46f. This identifies the report revision. Further diagnostics are dated separately.

## Reproduction

Start with the attached report for review 20 and the exact files in its reproduction section. Use its gauge and time filters. Raw archives and production inputs may require the original compute environment. The attached files preserve the comparison criteria and results.

## Record history

- 2026-12-27 · Retrospective write-up on 27 December 2026 from preserved reports and evidence. The study date identifies the original review. This page was added later and is not evidence of advance registration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/issue-clock-20261226.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/issue-clock-20261226.json)
