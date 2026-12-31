# Does yesterday’s inlet error predict water at Banks over the next fourteen days?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-banks-gate-holdout-20261231.html) · Canal transport · 2026-12-31 · running

The new Banks conductance trial was sealed before 06 UTC. All 336 hourly estimates are fixed for both sensor locations and all five controls are specified.

## Question

Does the separate DWR CLC inlet station help estimate conductance at Banks beyond holding the latest Banks reading, holding the inlet mean or using the two uncorrected Delta predictions?

## Method

Test only electrical conductance. The six exploratory historical starts support the simple direct offset for this quantity. They did not support a combined heat and salt change. Preserve both historical decisions. No use of target-period measurements. Keep all previously sealed model vectors, scripts and source snapshots unchanged.

Freeze the incoming data before 31 December 2026 06 UTC. Pair the last 25 hourly CDEC CLC conductance readings strictly before the 00:15 UTC Delta source time with the archived Sturgeon mean of channels 82, 217 and 232 at junction 72. Require 18 or more exact, valid pairs. Check concentration units, flags, station position and actual recorded times. This is a 06 UTC forecast with a known later CLC acquisition than the numerical source issue.

Add the same pre-issue mean difference to unaltered Sturgeon channel forecasts at Banks after checking that the pump departures are later than the source calibration cutoff. Verify 336 targets and both primary and adjacent locations. Freeze the adjusted series and mean inlet control before any target. Reject unsupported values. If data requirements fail, withhold the trial. No replacement forecast may be issued.

Reuse the original four-station trial’s first accepted HBP observations and revisions. Compare against the channel branch, historical DSM2-fed branch, uncorrected pool, latest eligible HBP persistence and constant CLC mean. Restrict comparisons to identical hours, reporting eligible cases, RMSE, mean bias and absolute median. Require 80 percent coverage, a full 336 hours elapsed, lower RMS and absolute bias and a majority of qualifying daily wins against every control at both locations. A single date cannot establish a general model gain.

## Measured

All 336 target predictions and source checks, followed as observations arrive by comparison against five existing or independent controls for each admissible Banks segment.

## Results

Registered after the six historical exploratory replays and before acquiring the December CLC readings or observing the first eligible HBP target.

All 25 pre-issue CLC readings passed the station and hour checks. Their mean was 545.76 µS/cm. The inferred correction was −49.04 µS/cm. The initial capture finished at 05:01:35 UTC and the predictions were sealed at 05:01:45 UTC. Rebuilding matched every saved value. The first eligible observation is at 07 UTC.

Verification on the empty real ledger returned no score. Synthetic 0, 1, 268, 269 and 336 reading tests and a deliberately impossible earlier vintage checked the coverage and timing guards.

Both channel positions now match six hourly observations at HBP. These are the same six readings, so they provide a location check at one gauge.

## Physics

Estimates taken near the path supplying a pumping plant can detect salt supply errors before that water reaches the intake canal. Daily averaging reduces the effect of a sensor sampled at one point of a tidal cycle. The trial retains the model’s time dependence and adds one initial source discrepancy. It does not insert salt into the watershed or alter the flow solution.

## Prediction

A one-cycle mean inlet discrepancy added to predicted canal conductance should reduce errors against the original controls at both admissible HBP locations. A failure against holding the inlet mean would suggest the added dynamics need work.

## Decision

Keep the original trials and this new supplement separate and unchanged. Evaluate against exact observed hours as they arrive. Do not infer a forecast gain until there is enough independent evidence.

## Limitations

A point sensor at CLC may not represent the mixed water entering the forebay. A direct correction estimates conductance at a single facility. It does not produce mass-balanced replacement fields. No extension to other routes or quantities is justified by this design.

## Reproduction

Use only the original archived issue, pre-issue CLC capture and the otherwise unchanged private pump readings.

Follow tools/validation/canal_banks_holdout_20261231/README.md for exact source receipts, commands and limits.

## Record history

- 2026-12-31 · Registered a separate supplemental holdout. The original four-station trial remains sealed and unchanged.
- 2026-12-31 · Sealed both private model branches before the first eligible target. The operational schedule and original station ledger remain intact.
- 2026-12-31 · Recorded early observation coverage only. Retain all forecasts as originally sealed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-banks-gate-holdout-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-banks-gate-holdout-20261231.json)
