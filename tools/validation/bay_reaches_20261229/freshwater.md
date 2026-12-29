# From archived river flow to the Delta

Use [the earlier study](river.md) to generate the baseline and keep the original files. `source()` in `freeport.py` is the only reader of issued products. That table conversion uses the original KCFS units and UTC product stamps. USGS values are in m³/s. A sensor value tagged provisional may be revised. All candidate arrays stay in private storage with their hashes in the notebook.

## Point checks and forecast reuse

Download the prior revisions with `python -B earlier_file.py`, and the 14 alternate launch files with `python -B get_transfer.py`, in a separate environment with only public data. Check hashes against the two manifests. Reconnect private snapshots offline and run the following.

```sh
python -B join_flow.py
python -B phase_pairs.py
python -B join_issue.py
python -B paired_issue.py
```

The first pair checks starts 24 h after the issued reference time. Missing Freeport records are counted. Verona is a second location with its own data. Seven of its antecedent windows use short linear fills totaling 51 quarter-hours. October 5 lacks adequate prior coverage. For all fits, drop unsupported centered windows before solving. `long` means 21 prior days except for the first January start where only 7 are used. The harmonic periods approximate two daily and two half-daily motions. `flow` is a water meter scenario, scaling the oscillation by the square root of recent to predicted discharge, limited to a factor of 0.5–2.

The second pair uses a 6-hour publication allowance. The archive modification time must precede this cutoff. `issue` uses observations through the original product reference time and `live` uses observations up to the assumed later launch. Neither proves real-time data receipt. The direct NOAA horizon remaining at launch is 234 h. The field `external_or_held` is the direct product for these hours only. The last value is carried after that. Only the native slices with comparable information are relevant for external comparison. These are derived gauge reconstructions, sharing CNRFC's inputs. A point-flow error reduction cannot justify changing an external boundary that already drives tides inside a hydraulic solver.

The alternate dates overlap target periods in the earlier development set. They are launch sensitivities. The intervals use only earlier launches with their full 14 days completed before the test launch. The half-width is either the empirical 80th percentile of absolute error at a given lead day, or the 80th percentile of the per-release RMSEs on that day. The latter need not enclose 80% of individual readings. Both require direct coverage checks.

## Downstream propagation

After first running the unchanged water and base replay, run `python -Bu river_propagation.py nov19 ARM` for every key of `OPTIONS`, one independent process per arm. Run `python -B river_review.py` after all receipts exist. Forcing changes are applied to the individual Sacramento input and the net node sum at node 330 in m³/s, preserving all other contributions. Validate pre-change flux, stage-volume series, step counts and controls on the original clock and enforce tracer and water ledgers. A gate can respond to the changed water. The later-meter diagnostic has 96–99 contributing quarter hours in the last four means, and all 100 elsewhere. Report these partial windows. No DSM2 QUAL result is available for this issue.
