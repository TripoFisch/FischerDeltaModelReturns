# Can a moving tidal range survive a week of gauge history?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-envelope-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Tying the solar and lunar responses and shifting the starting level improved Port Chicago on all three launches. The same change hurt mean regional accuracy.

## Question

Can we recover the first Port Chicago issue without sacrificing the other two dates or moving any location?

## Method

The initial transfer overestimated Port Chicago error on October 3 relative to the hydraulic replay. Preserve its eligible masks and test two simpler local admittances. The first links lunar and solar forcing at the global 0.46 ratio used by the earlier equilibrium clock, replacing separate terms. The second follows just M2 and K1 and their local M4 and compound distortion with a common response. For both, retain signed recent change evidence and bounded support as in the previous forecast.

Also test a front-distance response. Use logistic coordinates inside physical bounds of 1 and 60,000 µS/cm for the combined astronomical response. Compare fixed, agreed shift and seven-day saturating extrapolation of the fitted low-frequency residual. Train only on the prior launch week.

Verify both legacy score and predictor hashes. Use exactly the same targets, support and comparison references. Assess all 43 sites, seven previously matched, strict five, omitted eight and Port Chicago.

## Measured

For follow-up require a gain over both hold and hydraulic references on all three Port Chicago launches and check regional regression. Count station losses, short-term and late errors.

## Results

At Port Chicago the October 3, October 18 and November 2 14-day errors were 1,834, 1,932 and 2,246 µS/cm. The three mean errors were 2,004 for the new local estimate, 2,877 for the hydraulic replay and 3,772 for a held reading. The archived matched DSM2 QUAL errors were 2,864, 3,228 and 2,543. The local estimate won twice against QUAL over days 1–5 and three times over days 8–14.

Across 122 shared regional cases the gauge estimate won 69 against the reconstruction and 76 against persistence but averaged 479 versus the reconstruction’s 426 µS/cm. It beat QUAL on 13 of 21 comparisons and eight of 15 with uncertain sites excluded. The existing replay beat QUAL on 14 and ten respectively.

A separate log-odds estimate won all three Port launches at 2,059 µS/cm on average. The reduced M2 and K1 response won twice at 2,537. Neither was a general solution.

## Physics

Nearby tidal components are hard to separate from a single week. A shared solar and lunar response reduces degrees of freedom while the prelaunch shift handles a displaced background.

## Prediction

Strong development result at a known sensor with uncertain hydraulic placement. No change to channel salt budgets has been demonstrated.

## Decision

Advance the tied response to a reporting-delay and gauge-scale challenge. Retain the full regional losses.

## Limitations

Only three previously inspected launches. The 0.46 ratio assumes a shared response at nearby forcing frequencies. Calculating the same level range at future dates can suppress an advancing front.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Advance the tied response to a reporting-delay and gauge-scale challenge. Retain the full regional losses.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-envelope-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-supply-envelope-20261229.json)
