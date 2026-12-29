# Does the Port Chicago result depend on the last meter reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-delay-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Withholding the final day still left all three Port Chicago estimates ahead on the original readings. A three-percent downward change in the verification scale reversed the November result.

## Question

Is the tied response still useful with missing late data or realistic changes in a gauge’s scale?

## Method

Take only the tied equilibrium astronomical prediction with the prior signed and capped agreement correction from the envelope trial. Keep both bounded and plain variants. Hold out the final one, six and 24 hours of prelaunch conductance without adding earlier data. Never update during verification. Retain the exact archived eligibility mask, require at least 126 hours and a last sample within three hours of the earlier cutoff. Leave ineligible results missing.

For each cutoff reconstruct the undelayed version to the earlier prediction hash or numerical precision. Recheck the candidate against the same hydraulic and historical references plus the actual delayed holds. Recompute RMS under ±3% verification-scale changes as a sensitivity, separately for the candidate, reconstruction and persistence. Exclude QUAL sensitivity because matching competitor traces are out of scope.

## Measured

Test whether all three Port Chicago launches improve over the reconstruction and last reading, summarizing strict five-station and full regional support too. Include both lost coverage and adverse changes.

## Results

With zero, one, six and 24 hours withheld, the tied response scored 2,004, 2,010, 2,060 and 2,041 µS/cm at Port Chicago. Each variant beat the hydraulic replay, corresponding latest available reading and historical QUAL reference three times on the original scale.

At 24 hours of delay, lowering November readings by 3% gave 2,572 versus 2,025 for the reconstruction. The nominal result was 2,277 versus 2,540. The two October comparisons still favored the gauge estimate at either scale.

With a day withheld, 120 station launches remained. The gauge predictor won 67 against the reconstruction, 72 against a delayed hold and 12 of 21 against the earlier QUAL results. Only seven of the stricter 15 matched cases beat QUAL.

## Physics

An early station estimate can retain tidal phase without the latest high or low. A modest offset in the observations can reverse the smaller advantage.

## Prediction

The scale perturbation is a sensitivity bound. It is not evidence of a particular sensor bias or the uncertainty of an issued forecast.

## Decision

Prioritize an independent Port Chicago trial and check station placement. Do not promote the local estimator into the hydraulic solver.

## Limitations

Selected after the first Port result. This is a sensitivity check with launch-data omissions, not a new period. Scale errors in targets alone do not simulate a consistently miscalibrated meter.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Prioritize an independent Port Chicago trial and check station placement. Do not promote the local estimator into the hydraulic solver.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-delay-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-supply-delay-20261229.json)
