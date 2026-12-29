# Can the passage of the salt front tell us the local gradient?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-front-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Converting a change at one salt gauge into a passing spatial front worsened the current reconstruction.

## Question

Does a moving salt front have a much sharper local slope than the mean over the five-kilometre gap?

## Method

Compare the existing coupled local law with a short trailing Taylor estimate. An advected lower-water front obeys dC/dt ≈ U G. Estimate G from the ratio of summed previous interval displacement times change in lower conductivity to summed displacement squared. Test one hour and one quarter of a lunar semidiurnal tide rounded to three hours. Use the measured mean only for this kinematic proxy. If fewer than half of the relevant 15-minute intervals are complete or RMS speed is below the 0.05 m/s slack threshold, fall back to the adjacent slope.

Test the local estimate for the straining source alone, both pressure and straining, and a blended guard using the smaller absolute gradient when signs disagree. Do not calibrate a clock or use future samples. Report sign disagreement and potential noise amplification. Preserve the existing support, instability adjustment, conservative vertical moment and gate. Check sign and tracer invariance.

## Measured

Require smaller vertical-difference and velocity RMS than the coupled law, a stable flood and ebb response, and no excessive or negative concentration. Score recovery of known imposed slopes in a synthetic translated front. Separate first and second fortnight results.

## Results

The synthetic translation recovered the imposed slope under either axis orientation. In the field the one-hour estimate applied to both forces raised Bay Point current error from 5.70 to 6.33 cm/s. The three-hour estimate gave 5.99.

The one-hour version also increased flood timing error from 9.93 to 12.81 minutes. Mean vertical difference remained about 9 µS/cm. Neither the scalar-only nor disagreement controls established a portable correction.

## Physics

Time variation at a meter includes sources other than advection by the measured mean.

## Prediction

Handing the inferred gradient to both salt and momentum failed the joint check.

## Decision

Reject this moving-front shortcut. Retain the spatial gauge pair.

## Limitations

The moving-front approximation fails when mixing, a tributary, lateral exchange or instrument fouling contributes to temporal change. The measured lower sensor contributes to both forcing and verification.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject this moving-front shortcut. Retain the spatial gauge pair.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-front-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-front-20261229.json)
