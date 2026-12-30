# Can a temperature gauge improve its own forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-channel-start-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Using a thermometer's own prior readings improved every start in six development runs. A less constrained alternative beat a held reading, but its earlier performance at an unobserved site was poor.

## Question

How long can a measured thermal departure survive advection and tidal reversal after issue?

## Method

Initialize the connected channel network with pre-issue measurements and track temperature through the next two weeks. Compare a local-only change with a volume-weighted one and a freely shared one.

## Measured

Check errors by lead, station and date, actual forecast input coverage and all heat adjustments.

## Results

The primary method shared prior temperature differences along active waterways while allowing a channel's volume to limit the change. Across 43,219 readings, mean station root mean square error fell from 1.052 to 0.982 °C. All six starts and all six station averages improved. Leaving one date out never reversed the gain.

On 42,602 common readings the primary scored 0.960 °C, the control 1.032 and holding the thermometer 0.920. Sharing without the volume penalty scored 0.845. Updating only instrumented channels scored 1.006.

Without the penalty, day one was worse than holding at 0.260 versus 0.245 °C. Days two to seven improved to 0.624 versus 0.776, and days eight to fourteen improved to 1.009 versus 1.055. The unpenalized change worsened Rio Vista from 0.492 to 0.498 °C, and earlier trials without the Rio Vista instrument performed considerably worse there.

## Physics

A reading contributes a mean prior departure over the last 25 hours. The amount shared depends on actual exchanges through the network. Restart heat changes are recorded independently of heat transferred through the water surface.

## Prediction

These runs used the measurement times to reconstruct initial conditions. All 3,309 input thermometer readings were retrieved after issue. Neither the held forecast nor the adjusted model has proven as-issued accuracy here.

## Decision

Advance the volume-limited initialization in research. Require a separate test of the unconstrained improvement at a new date and when gauges drop out. No automatic change to a public run.

## Limitations

These dates were explored in earlier studies. Five gauges qualified on three dates and six on the other three. The last-reading comparison is restricted to stations with a previous measurement.

## Reproduction

Reproduce the original inputs as described in delta_quality_paths_20261230/replay.md. Put delta_thermal_memory_20261230 on PYTHONPATH. For each of its six origin labels run restart.py with the working parent, reference database, new output directory and origin label. Run verify.py with the output directory and database. Verify the original control digest in each case.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Advance the volume-limited initialization in research. Require a separate test of the unconstrained improvement at a new date and when gauges drop out. No automatic change to a public run.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-channel-start-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-channel-start-20261230.json)
