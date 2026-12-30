# How large a gauge error could hide the gain from the new weather?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeinterval-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

At ten gauges the new weather advantage survived ±0.10°C perturbations in the verification readings. At six the smaller daily-change advantage remained sensitive.

## Question

Can the smaller squared errors of the serial air forecast survive uncertain readings shared between consecutive changes?

## Method

The general uncertainty calculation compares the earlier pair with the original. The serial air calculation separately improves levels and daily changes. Establish sensitivity of that improvement before attributing the change to physics.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

For fresh reported temperatures the equal-launch mean squared error fell by 0.02388°C² at six and 0.03713°C² at ten versus the earlier pair. Independent errors could reverse the difference only at bounds reaching 0.261 and 0.384°C, respectively.

For 24-hour changes the gains were 0.00229 and 0.00463°C². The smallest worst-case error bounds capable of erasing them were 0.0810°C and 0.1136°C. Four-hour delays gave respective thresholds of 0.0776 and 0.1122°C. The fixed five remained above 0.11°C at both cutoffs.

## Physics

Adjacent daily changes share readings. A coherent station offset cancels. Allowing a distinct sign at every measurement gives the most conservative sign-reversal bound on this fixed-prediction comparison.

## Prediction

These calculations concern a secondary squared-error measure. They say nothing about the probability of a hardware fault, the uncertainty in the launch conditions or how errors in the incoming data might have altered the two forecasts.

## Decision

Keep the ten-site result as evidence for testing the model further. Maintain caution on daily changes at the earlier six and do not promote based on a worst-case sensitivity calculation.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changeinterval.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:53:25.385636+00:00.
- 2026-12-30 · Keep the ten-site result as evidence for testing the model further. Maintain caution on daily changes at the earlier six and do not promote based on a worst-case sensitivity calculation. Recorded at 2026-12-30T18:57:03.001259+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeinterval-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changeinterval-20261230.json)
