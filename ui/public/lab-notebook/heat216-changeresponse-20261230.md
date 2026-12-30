# Does a different thermometer response interval reverse the change in error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeresponse-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The mean improvement persisted for instantaneous and averaged water readings. The reporting interval alone does not explain the launch differences.

## Question

Are the water-temperature and daily-change comparisons stable to the observation support assumed for each verification reading?

## Method

A nominal value at a reporting time can represent an instantaneous reading or a temporal average. The recorded clock does not identify a sensor's time constant. Test a range of one-sided response kernels on the simulated water line only. Do not shift real measurements or infer improved accuracy by choosing a new clock.

## Measured

The seven development launches yield 50,189 matched temperatures and 45,941 exact changes at the earlier sites, and 17,976 and 16,566 at the ten others. The five-site subset has 11,624 and 10,782. At both observation cutoffs each interval uses this identical mask at the reported time.

## Results

Registered before comparing these estimates.

At six fresh thermometers, error in daily changes was 0.2440°C for point sampling and 0.2438°C for a one-hour trailing average. At ten it was 0.3484 and 0.3482°C. Earlier paired estimates at ten missed by 0.3533 and 0.3531°C, respectively.

At ten fresh sites, the full water-temperature error ranged from 0.6512 to 0.6519°C under all four kernels versus 0.6744 to 0.6750°C for the earlier pair. Each new mean improved its full, late and change scores over both earlier point methods and holding for both clocks and both main groups.

For fresh inputs, every ten-site central 95% change contrast against the pair still included a loss. At six sites the improvement could also disappear after leaving out one launch.

## Physics

A slowly responding or interval-reporting thermometer effectively weights more than one instant of modeled water. Integrating the same forecast over the previous quarter hour or hour has a small effect relative to these mean errors. A response kernel cannot resolve spatial representativeness or sensor drift.

## Prediction

The average ranking was insensitive to the four prescribed response assumptions on common support. This does not infer any actual instrument response time.

## Decision

Retain the original timestamps and prior pairing. Keep the trailing responses as uncertainty checks only.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

All intervals are hypothetical. Support is limited to forecast times strictly after the first hour even for the point reference. An initial clock assertion correctly stopped before scoring when pre-launch time slots were included by mistake. The final implementation verifies the forecast-only axis and refuses historical samples in every window.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changeresponse.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T19:09:40.908933+00:00.
- 2026-12-30 · Retain the original timestamps and prior pairing. Keep the trailing responses as uncertainty checks only. Recorded at 2026-12-30T19:13:43.629174+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeresponse-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changeresponse-20261230.json)
