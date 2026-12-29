# Verified station clocks and the western marsh

Use the [replay guide](replay-guide.md) for the six no-edit controls and
the gate schedule variants. Use the private Bay packages only in the
isolated numerical environment. Use a clean study directory, as the
scripts write the small JSON reports beside the scripts and large
time series under `MC`. The source fetchers require the station cards
and public URLs in the [operations guide](operations.md). The independent
verification uses [the nominal station order](../bay_reaches_20261229/station-clocks.csv)
and the companion study's supplemental November measurements.
None of these supplemental observations enter the analysis or solver.

## A label collision and an instrument check

A first attempt at scoring stopped because both the persisting gate
regime and the comparison with the last measured salinity had been called
`hold`. The independent comparison file rejected the mismatch. The
gate scenario's solver files still use `hold`. In the score JSON this
case is now `issuegate`. The `hold` label in the paired measurements is always
the last measured station value. The exact historical comparison is
checked again on every score run.

A first November 2 velocity-sensor trial stopped because the intervention
counter stayed at zero. The operating-rule parser captures the unbound
method during its historical setup. Instrumenting only the later solver
class missed that method. The corrected research wrapper checks both
the common method and the actual receiver. It touches only Sturgeon
water *after* issue. An assertion requires each requested intervention to
have occurred, and requires zero unrequested interventions. The original
failed [monitor record](nov02-rejected-monitor.json) is retained only
for provenance. Every scored sensor experiment uses the verified wrapper.

## Commands

The following retrievals use public sources without access to the private
packages. Individual records and the original terrain are stored only in
scratch. Keep the recorded digest and quality evidence when the agencies
revise those records.

```sh
python -Bu fetch_port.py
python -Bu fetch_labels.py
python -Bu fetch_exact.py
python -Bu fetch_path.py
python -Bu fetch_west.py
python -Bu fetch_beldon.py
```

Using the prior archive and control outputs with network access disabled,
reproduce both clocks and the matched hydraulic records.

```sh
python -Bu gate_clock.py gauges
python -Bu compare_labels.py
python -Bu gate_clock.py model
python -Bu recheck.py prepare
python -Bu recheck.py replay
python -Bu river_inflow.py
python -Bu path_water.py aug19 sep03 oct03 oct18 nov02 nov19
python -Bu path_score.py
python -Bu west_path.py
python -Bu gate_pier.py
```

Then run the independent variations. The two October windows have the
same held-open settings under all trigger changes. Check those exact
aliases without extending the trigger beyond its documented setting.

```sh
for c in aug19 sep03 nov02 nov19
do
    python -Bu gate_sensors.py "$c" speed head both
done
python -Bu recheck.py sensors
python -Bu sensor_receipts.py
python -Bu gate_cases.py aug19 planned plannedpac
python -Bu recheck.py planned
python -Bu november_check.py samples
python -Bu november_check.py score
python -Bu beldon_check.py audit
python -Bu beldon_check.py control
```

The November check requires the independent archive recovery's
`extended-obs.npz` in `$RESEARCH/build/bay`. It verifies every station
name, timestamp and merge value against the original table.
`beldon_check.py all` also reports the subsequently completed physical
arms on their available dates. Run it only after the desired candidate
trajectories have all been saved. These supplementary results are
reported separately from the wider acceptance tests.
