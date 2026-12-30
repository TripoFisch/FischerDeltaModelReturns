# Would the gain in water temperature survive losing any one weather cell?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeregion-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

All three single-cell losses retained the average water improvements. The seven starts still allow worse daily-change accuracy.

## Question

Does the regionally averaged forecast retain its improvement in temperature and in 24-hour changes if air from one of three cells drops out?

## Method

A late or faulty weather cell can change both the atmospheric flux and the density of thermal information available to downstream water. Leave out each air trajectory in turn, hold all other fields constant and recompute channel and thermometer responses.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

For fresh inputs, omitting the western, southern or northern trajectory gave six-site temperature errors of 0.4874, 0.4911 and 0.4889°C and ten-site errors of 0.6489, 0.6548 and 0.6511°C. The complete three-cell driver gave 0.4877 and 0.6510°C. The earlier paired forecast gave 0.5066 and 0.6740°C.

The largest ten-site error of 24-hour changes under any one omission was 0.3489°C with fresh readings and 0.3482°C with four-hour delay. Both remain below the earlier pair and the single-weather rates. Both groups improved full, later-week and 24-hour changes against the two initial controls at both cutoffs in every case.

Across all 21 thermal runs the largest relative heat residual was below 0.000000004. The central 95% interval of the matched daily-change contrast still included losses for every omission. A single missing launch or site could erase the six-site advantage.

## Physics

The two remaining cells still carry the regional heating and cooling signal into the heat exchange, thermal donor histories and receiving reach. This applies only to the air trajectory. The weekly dew cycle remains constrained by the resulting temperature.

## Prediction

The average gains did not depend on one available air cell. There is too little evidence of start-to-start stability to authorize reduced-coverage forecasts.

## Decision

Keep this as a sensitivity test. Preserve the requirement for three distinct cells. Do not choose a geographic subset based on these observations.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

All omissions were constructed from the fully observed archive. Real forecast feed loss can affect more than one variable or one cell at a time.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changeregion.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T19:05:22.003195+00:00.
- 2026-12-30 · Keep this as a sensitivity test. Preserve the requirement for three distinct cells. Do not choose a geographic subset based on these observations. Recorded at 2026-12-30T19:10:52.019570+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeregion-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changeregion-20261230.json)
