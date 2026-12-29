# Is the large November error at Cordelia a single faulty reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-western-sensor-20261229.html) · Suisun Marsh · 2026-12-29 · completed

An unflagged 7.29 ft drop at Cygnus followed a two-day shift that did not appear at either nearby station. The Bradmoor water-level advantage survived every sensitivity check.

## Question

Do nearby water levels share this departure, and could a missed or faulty instrument be driving the blind result?

## Method

Check quarter-hour jumps, plateaux, independent locations, common reporting channels and three fixed perturbations after unsealing the primary results.

## Measured

Stage, co-reported conductivity, longest constant interval, daily anomalies and direction of the hydraulic comparison.

## Results

At 15:45 UTC on 12 November Cygnus reported 12.22 ft. At 16:00 it reported 4.93 ft. Sunrise fell by 0.10 ft and Collinsville by 0.11 ft. Cygnus conductance went from 14,493 to 14,639 µS/cm. Both channels carried blank flags.

The median Cygnus minus Collinsville difference was +7.20 ft in the preceding day and +0.04 ft in the following day. The difference to Sunrise moved from +6.45 to −0.63 ft. No other site period had a one-foot step. On 13 November Cygnus also briefly jumped 1.36 ft and returned in 15 minutes. No site held constant for two hours.

Removing the worst reading from each period gave 0.54346 ft with storage vs 0.56385 ft for historical HYDRO. Removing the same control-defined timestamp from every model also preserved the result. Median centering and capping departures at one foot gave 0.36984 vs 0.39048 ft. Dropping both stations for the entire 2 November start gave 0.36399 vs 0.38446 ft. Every remaining pair favored coarse storage in all checks, including the alternate locations.

## Physics

A sustained local reference shift is plausible. No maintenance log has confirmed one. The isolated jump on the following day cannot explain the much longer discrepancy.

## Prediction

A single-reading filter would miss the main problem. The stage advantage in the original test is independent of this station period under the specified checks.

## Decision

Retain the published masks and flag the time interval for field review. Do not offset the gauge or infer a correction to the conductivity channel.

## Limitations

A suspect reading alone cannot distinguish field hardware from a real local change. The same data support the original blind assessment.

## Reproduction

Run western_sensor.py after the sealed western check. The script verifies all original stage scores and checks adjacent differences above one foot, returns within an hour, 24-hour medians and flat records. Use signed differences in feet.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · After the blind check we isolated three large steps at one station and confirmed that the hydraulic advantage persisted without the affected start.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-western-sensor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-western-sensor-20261229.json)
