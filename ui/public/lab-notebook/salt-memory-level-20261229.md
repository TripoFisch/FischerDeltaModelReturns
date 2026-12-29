# How well can we predict an entire fortnight by continuing the observed lunar day?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-level-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A shrinking lunar-day pattern alone still lost to the conditional hydraulic calculation.

## Question

A single held sample is noisy when tides matter. A whole recent cycle should often be a fairer baseline than one reading.

## Method

Retain the last, 25-hour daily level, weekly level and earlier two harmonics as controls. Infer a tidal pattern from separate recent lunar days and estimate the inter-day variance of the underlying means. Draw the diurnal and semidiurnal amplitudes toward zero according to their observed cross-day uncertainty. Compare a fixed level, a two-timescale level, seven-day median and a robust linear drift ending after one tidal day. Hold a final robust innovation for at most the existing half-cycle in the impulse variant.

## Measured

Use each of the original six dated launches plus September 18, with the first observed result used only after sealing every raw prediction for that launch. Do not let a later initialization train an earlier issue. Require at least 24 valid target readings per scored band and the previous support rule of 126 occupied hours in seven days and a recent reading before any adjustment. Preserve the physical model elsewhere. Measure magnitude, excluded stations, paired hold, deletion of each entire station or start and DSM2 QUAL at five and seven sites on the matching three launches. Keep first five days, week two and day 14 separate. Retain the original seven-window 5 percent station stress gate. Show unmodified control results on identical samples. No direct promotion on known data.

## Results

At 230 eligible starts plus three hydraulic fallbacks the recent level and repeatable tide gave 584.2 µS/cm and 114 wins over holding. The hydraulic mean was 433.93 with 96 such wins.

The short drift, local impulse and seven-day median gave about 585.4, 584.7 and 614.4. The harmonic-only control was about 620.4. Complete comparable coverage of every meter is unavailable.

## Physics

A point tide does not provide the background motion of the salt front. A greater number of wins over a held value can accompany a much larger average miss.

## Prediction

This is an actual earlier-observations-only estimate on supported rows. The comparator knows historical boundary conditions.

## Decision

Keep the tidal component as a baseline. Reject it as a universal replacement for the hydraulic forecast.

## Limitations

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-level-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-memory-level-20261229.json)
