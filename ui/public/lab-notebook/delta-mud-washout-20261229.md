# Can the observed salinity after several tides be consistent with computed flushing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-washout-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Local water turns over in hours, yet 85% of day-14 water at Cygnus and 87% at Sunrise was already somewhere in the modeled network at launch.

## Question

Nearly half of water traced back from Cygnus after a day heads toward 470. The salt needed by the station might be stored elsewhere.

## Method

Separate the horizontal transport operator from each concentration boundary by forecasting the contribution of an inert, bounded tag for initial water and later entering water. Keep every hydraulic balance unchanged. Compare the duration of renewal and peak-contribution location at both stations to the earlier residuals. Examine a fresh-water bound and homogeneous controls. Do not infer a field age from a modeled tag.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. At the two marsh stations require lower mean and non-increasing median relative errors across starts, week two and day 14 separately and no >5% station-window loss over matched support. Report both map alternatives and held values. Original point and release corrections stay in scope even if their global contribution is small. No calibration on verification time.

## Results

The median first time with at most half of the local channel label is three hours at Cygnus and 3.63 hours at Sunrise. Both location alternatives agree. The network-wide original label never drops to half at Cygnus and does so on just one Sunrise date.

On the matched day-one clock only 19.8% and 17.4% of water retain the local channel label. By day 14 that falls to 1.9% and 0.3%. Channel 470 alone supplies 4,189 µS/cm of equivalent passive launch tracer at Cygnus on day one. By day 14 that falls to 182. The earlier inverse attribution identifies 522 as the largest individual initial reach by day 14 at both sensors.

At Cygnus, day-one arrivals account for about 0.1% of the volume under the passive map. The guarded forecast already trails the observed value by 4,629 µS/cm. A later exterior concentration correction alone has very little leverage on that first day.

Across six launches, relative ledger discrepancy remains below 4e-14. The full cohort and unreplenished-label checks agree within 7e-14. All 336 station-location-days have at least 80 measured times.

## Physics

Turning over the water at one station is different from renewing the full network. A branch can inherit a persistent salt error from an adjacent storage reach.

## Prediction

This is a process bound using an advective surrogate. The standard forecast uses a guarded initial adjustment and its own transport equations. A passive tracer estimate cannot establish real water age or observed salt mass.

## Decision

Test joint initial inventories along physical paths. Do not increase salinity at an exterior boundary from this calculation.

## Limitations

First-order water paths exclude unresolved mixing outside the channel graph. Entry day is the first represented arrival for each cohort and particles can cross an exit more than once. No trial changed the six archived forecasts.

Development screen on the same earlier salt starts and field evidence. Do not choose a source by looking at a scored salinity. Preserve laboratory, archive and map limitations. No changes to the live model.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-washout-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-washout-20261229.json)
