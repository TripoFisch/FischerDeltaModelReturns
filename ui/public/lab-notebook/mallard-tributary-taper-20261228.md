# Can the Second Mallard start follow the inflow through 491?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mallard-tributary-taper-20261228.html) · Delta salinity · 2026-12-28 · completed

Fading the correction through 491 lowered the November 19 Second Mallard RMS from 1.607 to 1.411 PSU. On November 2 it rose from 1.615 to 1.631.

## Question

Does a change that fades along the continuous upstream channel preserve the salt contrast for more than one tide?

## Method

Interpolate linearly between the second gauge correction at the near end of 491 and the original first gauge correction at node 425. Leave 522 unchanged. Apply this to cell centers before forecasting.

## Measured

Use the common tests and specifically check the initial 48 hours and any tradeoff at the other branch.

## Results

Fading the correction through 491 lowered the November 19 Second Mallard RMS from 1.607 to 1.411 PSU. On November 2 it rose from 1.615 to 1.631.

On November 2 the first two days at First Mallard worsened from 0.834 to 1.214.

## Physics

Changing the supply gradient reached both branches and preserved the total budget.

## Prediction

The early losses and errors relative to holding fail the tests.

## Decision

Reject the short taper.

## Limitations

Historical starts with unverified issue receipts. One window used future boundary observations. Both gauges supplied the local starts. No paired DSM2 series.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-28 · Registered on December 28 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Reject the short taper.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mallard-tributary-taper-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mallard-tributary-taper-20261228.json)
