# Did the gauge dip once or did we miss a sustained change in salt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-tail-20261231.html) · Forecast verification · 2026-12-31 · completed

At the latest starts nearly 84% of readings below the proposed range belonged to a sustained run. DSM2, the issued Sturgeon forecast and holding the last value all overestimated the same reading in 81% of these cases.

## Question

Why were measurements often below the new ranges in the later day-ahead forecasts?

## Method

Use the complete, unchanged set of conductivity targets and capped ranges from delta-salt-weathering-20261231. Keep only published and verified matches with a range. Preserve the original full-period day one and the later three-day and one-day groups separately. Start from the exact lower and upper bounds and reproduce the earlier counts, including missing series and repeated observations.

Call a miss sustained only if three or more consecutive matched readings lie beyond the same side of the interval in the same forecast and at the same gauge. Break sequences at a gap exceeding six hours or a change of sign. Also count isolated misses that have an in-range observation on both sides within six hours. Treat forecast edges, gaps and short sequences separately. Repeat with three hours as a stricter limit. Repeated forecasts can reuse a reading. Give each distinct observation equal total weight as a second view.

For lower misses check if the last available reading, original Sturgeon and DSM2 each exceeded the observed value. Show the number shared by all three, how often a simple hold is closer than the candidate, the lead distribution, and results by location. Keep the upper side as a control. No gauge exclusions, fit, reforecast, causal identification or new thresholds after inspection. Treat a majority in sequences and a majority shared by the controls under both time limits and weights as a reason to investigate sustained change before single-reading filters.

## Measured

Conductivity observations inside and outside the frozen bounds. Distinct timestamps, same-side runs, bracketed misses, signed errors shared with the controls and relative performance of holding.

## Results

The latest 2,200 conductivity matches included 343 below-range misses on 259 distinct readings and 95 above-range misses on 69. Among the 343 lower misses, 83.7% belonged to runs and 4.4% were isolated. A three-hour limit gave the same rates as a six-hour limit.

Weighting each observation equally across forecasts, 84.1% of lower miss weight was sustained and 77.4% had all three controls overestimating. The corresponding run fraction above the range was 50.0%.

Mossdale had 62 lower misses and Freeport had 50. All 112 belonged to sustained runs. At VCU only 14% of its 21 lower misses belonged to such a run.

On the latest lower misses the previous reading was closer 63.3% of the time, even though all three controls overestimated in 80.8% of cases. These figures describe misses alone. They do not measure overall skill.

## Physics

Sustained low conductivity could reflect fresher water reaching several gauges, a shared forecast input error or a persistent measurement issue. A run of misses cannot distinguish those causes. Removing isolated observations would leave most of the discrepancy.

## Prediction

Assess whether most lower misses persist for three or more readings and whether most are shared by the controls under both time limits and weights.

## Decision

Check the arrival of freshwater at Mossdale and Freeport before changing the range or filtering individual measurements. Keep all observations and all model estimates in the benchmark.

## Limitations

Forecast windows overlap. A sustained measurement problem or a shared input problem could also affect consecutive observations. Run length measures persistence in the matched record only. The latest starts were already used to identify this question.

## Reproduction

Use the frozen ranges and matched conductivity archive. See README.md for weighting, thresholds and the exact replay command.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Check the arrival of freshwater at Mossdale and Freeport before changing the range or filtering individual measurements. Keep all observations and all model estimates in the benchmark.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-tail-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-salt-tail-20261231.json)
