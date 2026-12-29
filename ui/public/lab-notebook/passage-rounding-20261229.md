# Did the event-aware clock actually lose two transfers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-rounding-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Two apparently out-of-order backward events differed from the sample clock by 0.000000000000227 seconds each.

## Question

Two apparent event-directed failures differ from the recorded handoff by less than a billionth of a second. Do floating-point comparisons explain both?

## Method

Reopen the frozen native driver output from the arrival study without changing the Rust code, routing, launches, clock sequence or thresholds. Check the full raw table including positions, intended and observed destinations, received mass and the maximum regional balance error. Compare exact event-order assertions with a 10⁻⁹ second tolerance applied only to reconstructing elapsed time from the backward clock. Retain both strict results and all original rows.

Check that every disagreement is a backward calculation and that the absolute difference is smaller than the spacing of a few representable floating-point times at the 7,200 second origin. Keep the original minute and return thresholds. Do not recover a missing transfer, wrong destination or mass discrepancy by rounding.

## Measured

Reclassify an arithmetic decision only if the original difference is within 10⁻⁹ seconds, the corrected duration is independently supported by the raw clock, and every other original condition holds. No tuning or solver change.

## Results

The original exact comparison accepted 286 of 288 event orderings. Both disagreements involved a turning current on channel 528, one for each representation.

Both events had been received at the intended location with unchanged mass. Converting a reverse time relative to 7,200 seconds produced the 2.27 × 10⁻¹³ second difference.

The registered one-nanosecond arithmetic allowance recovered both orderings. No position, handoff timestamp, documented travel delay or physical tolerance was changed.

## Physics

The arithmetic difference is consistent with subtraction of nearby floating-point timestamps. It cannot explain travel-time differences measured in whole seconds.

## Prediction

No model prediction changed.

## Decision

Count 288 valid event orderings while retaining the exact comparison and the physical timing failures.

## Limitations

A sub-nanosecond reporting issue cannot explain minutes of actual advance or delay.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Count 288 valid event orderings while retaining the exact comparison and the physical timing failures.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-rounding-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-rounding-20261229.json)
