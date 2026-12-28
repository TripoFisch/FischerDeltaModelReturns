# Does forecasting later tides beat repeating the first modeled cycle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cycle-repeat-20261228.html) · Delta salinity · 2026-12-28 · completed

At 13 records, repeating the first modeled cycle cut later RMS error by more than 5% in every main group on both clocks. Only three of those consistently beat the last reading.

## Question

Does the later modeled water add information beyond the first complete modeled tide?

## Method

At the same complete cycles compare unmodified Sturgeon to repeating its first 25 hourly predictions, and to keeping its predicted first mean with its later modeled deviations. Use no observations for these diagnostics. Score absolute RMS, bias and MAE, against observed later hours alongside DSM2 and complete holds. Flag any nonpositive reconstructed concentration. Do not rescale or clip.

## Measured

Show strict and over-five-percent wins against unmodified Sturgeon by later cycle and pooled. Require improvements by over five percent in every main group on both clocks before suggesting a physical follow-up. Compare to holding and DSM2 there too. Report unsupported and negative cells. No use of this nonconservative diagnostic in the solver.

## Results

At 13 records, repeating the first modeled cycle cut later RMS error by more than 5% in every main group on both clocks. Only three of those consistently beat the last reading.

Keeping only the first mean while using later tidal departures passed the same margin at 11 records. Only DSJ and HOL then beat holding throughout. No nonpositive values occurred.

The primary repeat raised wins over holding from five to ten of 23, but cut wins over DSM2 from 24 to 22 of 29. In the evening group the DSM2 count fell from 27 to 19 of 30.

## Physics

The repeat isolates unwanted drift but does not transport salt between cells or preserve the network budget. Later tides can carry real changes.

## Prediction

Repeating a cycle improves Old River while remaining far behind holding. It makes Middle River worse on the primary starts.

## Decision

Reject a general repeat or fixed-mean correction. Use these results to prioritize a physical salt budget across the connected branches.

## Limitations

These are December development replays through hour 119. The issues overlap. This does not establish performance on new forecasts or day 14.

The final short group does not support an inference. Different instruments can observe related water. Every comparison uses the same eligible targets for both models.

These comparisons use complete later cycles only. The denominator differs from the full 6–119 hour level comparison. The diagnostics cannot substitute for a conservative transport simulation.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-28 · Registered on December 28 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Reject a general repeat or fixed-mean correction. Use these results to prioritize a physical salt budget across the connected branches.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cycle-repeat-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cycle-repeat-20261228.json)
