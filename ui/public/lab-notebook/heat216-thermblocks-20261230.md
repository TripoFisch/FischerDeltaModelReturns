# Do the extra thermometers agree across launches or only in a changing station mix?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-thermblocks-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

A five-station panel confirms an average gain against simulated channel water. The signal against holding is much less certain.

## Question

How much repeated-start support is there for the apparent benefit of the damped point estimate and what is the uncertainty when dates rather than quarter hours are the units of comparison?

## Method

Successive quarter-hour temperatures share water masses, weather and instrument error. The added sites appear on different dates. Resampling individual readings would greatly overstate effective replication. Hold each forecast period intact and check a fixed panel of instruments available on every date.

## Measured

Seven distinct launches resampled intact. Include every ordered seven-launch resample, using multiplicities, and all 128 sign patterns of the paired differences.

## Results

Registered before comparing these estimates.

Across all ten additional sites the damped point forecast beat channel water on six launches and holding on four. It beat both at once on three. Mean error was 0.78876°C against 0.97931°C in the channels and 0.98318°C for holding.

GLC, HUN, MSD, MSL and SRH appeared on all dates with 11,659 measurements. At these five sites the point method scored 0.79471°C versus channel error 0.98961°C and holding 0.99779°C. The other five additional stations contributed 6,372 observations on just one launch.

Across the fixed five the middle 95% of intact-launch bootstrap differences ranged from −0.292 to −0.091°C against simulated water and −0.588 to +0.080°C against holding. The two-sided sign-reversal probabilities were 0.03125 and 0.35938 respectively.

The additional and fixed groups both fail the second-week safeguards. The lower overall point error is not proof that damping itself is better than undamped transfer. Their difference on the fixed panel ranged from −0.160 to +0.107°C across the same resampling.

## Physics

The shared trend can help estimate the temperature at a specific point without resolving the underlying channel heat deficit. The calculation makes no change to the temperature of any water parcel.

## Prediction

Comparison with raw water survives resampling on these starts. Holding remains competitive and the incremental benefit from damping is unresolved.

## Decision

Retain the expanded fixed panel and forward-test the point estimates only with timely data. No solver or scorecard replacement.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

Seven historical periods are few and can share weather, measurement offsets and conditioning choices. Exact enumeration of bootstrap draws does not establish random sampling or satisfy a confirmatory statistical design. Sign reversal assumes symmetric errors and these exploratory tests do not adjust for multiple comparisons.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_thermblocks.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:57:39.888704+00:00.
- 2026-12-30 · Retain the expanded fixed panel and forward-test the point estimates only with timely data. No solver or scorecard replacement. Recorded at 2026-12-30T16:58:51.522293+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-thermblocks-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-thermblocks-20261230.json)
