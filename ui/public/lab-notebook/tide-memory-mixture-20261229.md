# How much of the gain comes from the new gauge equation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-mixture-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

An older midpoint already provided most of the apparent gain. The new station component helped during the first five days but lost to a simpler weekly component over two weeks.

## Question

An equal average of hydraulic and gauge estimates looks better than either one alone. Was the same gain already available before changing the gauge calculation?

## Method

This is a diagnostic after the hydraulic experiment. Reconstruct the older tied weekly estimator and the existing half-weight hydraulic combination for all six 2026 launches. Audit the earlier point and combination against every already published comparable row. Compare against mixing the hydraulic estimate with the current direct weekly tide, the transition with direct fallback, their average, and a three-member consensus using both old and new gauges. Include the pure hydraulic correction wherever the gauge is unavailable as a separate operational-coverage diagnostic.

Measure the effect of mixing alone and of changing the gauge method on exactly matched clocks. Record first five days, second week, last day and whole runs, both broad and earlier 24-reading masks, changes over 5% and signs at individual launches, Port Chicago and QUAL sites. Check leave-one-launch, leave-one-station, and the earlier three starts apart from the other three. Separate the five best-aligned QUAL gauges from the complete seven. Compare both archived and genuinely recent holds where present.

Use the squared-error identity for a midpoint. The mean of the two squared errors less one quarter of the mean squared distance between the two predictions must equal the mixed squared error. Record this diversity term by case. Disaggregate signed level and varying error by site to test whether mixing simply cancels the wrong long-term level.

## Measured

A new station formula earns credit only if it also beats the prior midpoint and the simpler direct-tide midpoint on matched starts, including the outlying launches. Keep the conditional evidence separate from operational forecasts.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Results

Reproduced 494 older mixture scores and the frozen station predictions for all six dates. Across 213 recent station starts the original equal mixture gave 319.38 µS/cm, the new one 315.75 and an equal mixture using only the direct weekly tide 313.00. The three-member average gave 330.10. Combining the two newer mixtures gave 312.07.

For the first five days across 210 starts the respective first three scores were 301.19, 287.10 and 294.88. Omitting any one start date or gauge preserved the new mixture's lead over both. Over week two the new mixture lost to the old one, 347.61 against 345.35.

Mean absolute bias was 200.25 and 270.78 for the two components and 182.18 after averaging. Varying RMS fell from 291.14 and 281.48 to 242.03. Opposite average biases occurred in 85 of 213 cases. The exact squared-error identity held on each paired case.

The new mixture beat QUAL at 17 of 21 station starts in both five-day and full-window comparisons. Full-window errors averaged 595.25 against 859.41 for QUAL, and 491.62 against 616.17 on 15 better-aligned cases. At the weaker 24-reading threshold, including hydraulic fallback, the earlier combination led at 343.56 against 345.32 over 231 starts.

## Physics

Level errors sometimes canceled. Reducing the varying errors was also important. This comparison does not establish a better hydraulic balance.

## Prediction

The new mixture has useful short-lead performance in historical reconstruction. It fails the two-week comparison against a direct weekly component.

## Decision

Carry both shorter- and longer-lead controls into a separate transition test. Keep the solver unchanged.

## Limitations

A hydraulic reconstruction can use information unavailable at launch. The new forecasts share the gauge with earlier methods and share errors between adjacent days. No new validation set is opened here.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered the comparison, cases, eligibility and acceptance tests before evaluation.
- 2026-12-29 · Carry both shorter- and longer-lead controls into a separate transition test. Keep the solver unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-mixture-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-memory-mixture-20261229.json)
