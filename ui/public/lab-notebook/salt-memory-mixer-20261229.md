# Can we trust a model’s tide without inheriting its long-term level drift?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-mixer-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Reducing the predicted background movement when recent daily means were noisy improved the average and left major local losses.

## Question

A point sensor can sit in a sharper front than the channel average. A large recent tidal swing indicates excursion through the front, not necessarily sustained movement of the mean.

## Method

Separate full physical fluctuations from background motion. Exchange one component at a time for the robust lunar meter predictor. Test scaling the background response by signal to noise in the recent movements of the tidal mean. Compare direct and inverse weighting to each component alone. Evaluate switching under no local support and an estimated meter floor of three percent.

## Measured

Use each of the original six dated launches plus September 18, with the first observed result used only after sealing every raw prediction for that launch. Do not let a later initialization train an earlier issue. Require at least 24 valid target readings per scored band and the previous support rule of 126 occupied hours in seven days and a recent reading before any adjustment. Preserve the physical model elsewhere. Measure magnitude, excluded stations, paired hold, deletion of each entire station or start and DSM2 QUAL at five and seven sites on the matching three launches. Keep first five days, week two and day 14 separate. Retain the original seven-window 5 percent station stress gate. Show unmodified control results on identical samples. No direct promotion on known data.

## Results

The response-weighted estimate gave 398.2 µS/cm, 157 improvements and 125 wins against holding. It won 10 of 15 and 16 of 21 comparisons with DSM2 at about 589.4 and 672.5 µS/cm.

Equal parts local lunar estimate and modeled concentration gave 396.7 with 141 of 231 beating holding. But 50 whole-period cases lost by more than 5%, and the wider DSM2 advantage disappeared. The day-14 error was 428.6 rather than the original 434.7.

## Physics

The background response matters more than blindly replacing the tidal signal. A single global combination does not distinguish quiet and moving salt fronts.

## Prediction

The same sites have already been examined. Whole-period losses remain substantial.

## Decision

Keep the decomposition and test a criterion using only information known before release. Do not replace network transport.

## Limitations

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-mixer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-memory-mixer-20261229.json)
