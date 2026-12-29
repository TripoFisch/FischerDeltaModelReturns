# When does a single gauge add less than its own uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-bracket-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Giving less weight to an indistinct tide proved useful across timing, scale and reporting-delay stresses.

## Question

A large apparent improvement at one gauge can be an artifact of a final outlier, a tidal timing slip or a change in calibration.

## Method

Replay the earlier inputs under a missing final day, blank final reading, isolated 30% pulse and a coherent 3% scale. Score gains against persistence under the same perturbation and against the undisturbed reference. Keep an unflagged-only evaluation and timestamp sensitivity. Compare flagged and valid observations without diagnosing instrument health by model error.

## Measured

Require at least 90% of the prior week and at least 80% of the scoring window on the nominal 15-minute grid. Keep gaps. Test last reading and prior 25 hours on identical samples. Include date and gauge exclusions, strict unflagged targets, gains of ±3%, ±15 minute clock and leave-one-out sensitivity. Show full duration, first five days, second week and day 14. Require lower average and typical station errors in both seasons and years and no >5% weekly or whole-period harm for a general recommendation. Each method must be sealed before verification. Keep all failures and report absent records.

## Results

The signal-fraction calculation beat holding in 111 of 142 cases on the original readings. Requiring unflagged targets gave the same result. The ±15-minute offsets and both scale stresses preserved the count.

Omitting the final measurement gave 113 wins with three losses beyond 5%. A full 24-hour embargo gave 122 of 143 with one such loss. Each comparison also changed what was available for holding.

After a single +30% pulse the method beat the disturbed hold in 138 of 142, but its own error rose from 341.66 to 478.4 µS/cm. The higher win count should not be mistaken for improved accuracy.

## Physics

Changes to a single report, persistent scale and reporting time emulate different problems. These experiments diagnose sensitivity rather than confirming a sensor malfunction.

## Prediction

Raw station values and counts were retained under every screen.

## Decision

Retain these stress checks and require independent prior agreement for further testing.

## Limitations

Four earlier issue dates. These are station-only runs using public observation histories, without an issued DSM2 forecast or transport reconstruction on these dates.

CDEC event sensor 100, all 43 codes from the November supplement. Four earlier 14-day starts on 1 April and 1 September 2017 and 2022 at 08 UTC. No reuse of 2025, protected trials or production data. Use 29 preceding days. Timings are Pacific standard time as encoded by this CDEC source. Include a 24-hour data embargo as a separate forecast. Observations are retrievals from a later archive. No guarantee these grades or values were issued in real time. This is a point estimate. No DSM2 or live solver pairing is asserted.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-bracket-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-water-bracket-20261229.json)
