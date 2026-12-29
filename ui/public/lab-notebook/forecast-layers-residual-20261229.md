# Can a local salt history anchor the tide-driven forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-residual-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A prelaunch correction could not make the column track every summer and winter at Bay Point.

## Question

Does a physics forecast carry useful timing once the unresolved salt reservoir and site response are estimated entirely before launch?

## Method

Retain the unchanged causal profile model and prelaunch harmonic mean velocity. Reconstruct the profile at historical mean velocity and lower gradients. At each site estimate a prelaunch mean residual for signed half-shear and measured vertical difference. Compare a mean offset, direct seven-constituent residual harmonics, and a centered linear projection onto the profile that shrinks the response to zero using one extra sample-variance equivalent of prior information. Do not trim or tune the forecast by target behavior.

For a separate candidate, extend the previous one-hour current-memory regression with the simulated half-shear departure. Add a salt regression on the same bounded lagged-current terms, with and without the simulated vertical difference. For physical plausibility preserve the identical predicted current mean. Include an unmodified comparator and a nonnegative-jump sensitivity. Evaluate Toland separately because its reversed readings make that assumption suspect.

## Measured

Beat both the measured mean and direct harmonic jump at every eligible Bay Point issue. Assess current RMS against the independent lunar and memory controls and include detection failures and lost turns. Use exact time masks and whole-day score bands.

## Results

The one-hour current-history response improved winter conductivity difference RMS from 2,900 to 2,430 µS/cm against seven harmonics. It worsened both summers from 1,282 to 1,462 and 1,255 to 1,430.

An offset on the profile raised August 2022 error to 2,473 µS/cm. Adding the simulated profile to the current-history regression produced 1,420. Keeping only the harmonic residual prediction still left 2,434.

Mean current RMS for the earlier memory and the revised history estimates was approximately 20.75 and 20.76 cm/s. The mean tide was unchanged.

## Physics

A persistent offset cannot represent changing local reservoirs. A fitted point correction carries no conservation guarantee.

## Prediction

None of these corrections beat both earlier salt controls at all three Bay Point launches.

## Decision

Reject a fixed site correction. Test tides with similar prior excursion and transport history.

## Limitations

Site response is calibrated only in the prelaunch fortnight. A corrected sensor prediction does not establish a conservative model update.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject a fixed site correction. Test tides with similar prior excursion and transport history.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-residual-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-layers-residual-20261229.json)
