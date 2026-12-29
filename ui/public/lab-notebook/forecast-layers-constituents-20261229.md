# Which tidal bands can a short current record support?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-constituents-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Damping weaker bands and adding overtides improved every current launch, though the astronomical driver gained more.

## Question

Can restrained harmonic fitting or extra shallow-water bands beat the seven-component benchmark on the same tide?

## Method

Test five principal constituents alone, seven with the two extra lunar coefficients damped by 0.05 times the training count, seven plus MN4 and MS4, and the same additions damped. Test a distinct compound nonlinear friction shape from M6 and 2MS6 with all secondary bands damped. Include the unaltered seven-component fits and prelaunch memory-shear controls.

Use stable feasibility checks, velocity and directional timing controls, paired salinity difference and five-day horizon benchmarks. A rank-deficient prelaunch fit is unavailable. No seasonal model choices.

## Measured

Require improvements at all eligible velocity issues and retain the weaker records and any error increase. Do not rank on a single gauge.

## Results

The five principal bands averaged 20.84 cm/s, approximately equal to the original seven on average and better at two sites and dates. Damping the extra bands lowered RMS to 20.09.

The friction-shaped harmonic expansion alone reduced RMS to 19.86 cm/s, or 19.78 with memory. All six current launches improved over the seven-band reference. Days 8–14 still averaged 20.55 with memory.

The same expansion forecast Bay Point conductivity difference with 1,792 µS/cm RMS on average. At Toland it worsened the error from 995 to 1,005.

## Physics

Regularization limits the unstable separation of nearby bands. These imposed frequencies approximate nonlinear responses without measuring the local phase delay.

## Prediction

The current changes are consistent but smaller than the 13.35 cm/s astronomical result. Chemistry is mixed.

## Decision

Retain damped harmonics as a stronger conventional comparator and advance the independent astronomical track.

## Limitations

Damping and additional harmonics are physically motivated sensitivities on known historical periods. They do not establish out-of-region skill.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain damped harmonics as a stronger conventional comparator and advance the independent astronomical track.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-constituents-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-layers-constituents-20261229.json)
