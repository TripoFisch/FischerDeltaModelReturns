# What changes when we give the model the real future currents?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-drivers-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Knowing the later mean current removed most velocity error, while even observing both inputs failed to recover the two summer salt profiles.

## Question

How much of the forecast error comes from predicting the tide, predicting the gradient or moving salt between layers?

## Method

Keep the original prelaunch acoustic bin geometry fixed and the same first-fortnight spin-up. Compare forecasts to three explicitly retrospective calculations substituting observed future mean flow only, observed future horizontal gradient and midpoint only, or both. Mark every substituted result conditional. For missing future drivers use the predicted driver to maintain integration history and disclose where that happens.

Score comparison rows only when measured current, measured horizontal end members and the respective verification target exist. Compare to the preissue harmonic forecast and the first-fortnight mean salt control on the identical subset. Separately compare the archived bounded profile under the identical future drivers with gaps forcing the earlier state reset.

## Measured

Report errors separately at the three sites. Never add conditional scores to the causal leaderboard. Require exact equality of no-substitution forecast and previously sealed values.

## Results

On matched Bay Point rows, substituting only future mean velocity reduced current RMS from 22.17 to 4.74 cm/s in August 2021, from 28.98 to 6.57 in January and from 24.60 to 4.73 in August 2022.

Substituting both future drivers changed the same three conductivity difference errors from 1,415 to 1,652, 3,370 to 3,050 and 1,646 to 1,918 µS/cm. Restarting at gaps did not rescue summer skill.

The unsubstituted forecast matched the sealed column. Only simultaneous driver rows enter this diagnostic. August 2021 at Bay Point has 1,106 current rows on that mask.

## Physics

The observed mean directly supplies one velocity component. Measured endpoint gradients share the lower conductivity sensor at Bay Point. Neither provides independent evidence of predictive skill.

## Prediction

All substituted runs are conditional diagnostics. They cannot be combined with genuine preissue tests.

## Decision

Prioritize mean tidal timing. Test three-dimensional salt supply separately from single-column forcing.

## Limitations

Holding the observed mean directly removes one component of velocity error. Conditional salt gradients share one gauge with the verification pair. These are mechanism checks only.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Prioritize mean tidal timing. Test three-dimensional salt supply separately from single-column forcing.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-drivers-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-layers-drivers-20261229.json)
