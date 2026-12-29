# What could the Bay instruments supply before a fourteen-day launch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-cutoff-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Six of nine station launches support current testing and four support independent scoring of the salt difference.

## Question

Can a single prelaunch data path supply current profiles, density gradients and geometry without learning from the next fortnight?

## Method

For each campaign use 00 UTC on day 15 as a hard cutoff. Select the longest group of at least five consecutive 0.30 m acoustic bins with at least 90% availability over wet training rows. Require speeds below 6 m/s and ranges below 85% of pressure height. Freeze the median pressure, bin range, angular convention and source clocks before decoding or using verification velocities. Keep missing campaigns visible.

Rebuild USGS data privately from the previous receipts. Use released fixed PST for current profiles, UTC-qualified conductivity, approved unflagged 00095 and the two designated lower sites for each horizontal gradient. Use Bay Point 4 ft and 30 ft; at Toland the upper height is unknown. Never score a vertical difference at Van Sickle. No postissue pressure, availability or heights may set any forecast parameter.

Split input and target files physically. Compare their envelope hashes and date extrema. Score current and salt on their own unchanged valid rows and retain each day. Require at least 80% per training and verification fortnight for reported group results and flag deficient coverage separately.

## Measured

Publish file and issue receipts, last prelaunch readings and ages, per-gauge support, unavailable leads and any selection change from retrospective support. Assert the model sees only training dictionaries and a generated clock.

## Results

Seven campaigns supplied usable prelaunch geometry. Van Sickle in August 2021 and Toland in August 2022 had no usable prior current observations. Median pressure heights at Bay Point ranged from 11.24 to 11.50 m.

Only 320 of 1,344 earlier current pairs were present at Toland in August 2021. Its January 2022 conductivity pair was last seen 17,085 minutes before launch. These respective quantities are excluded from the pooled estimates. Van Sickle lacks an identified upper probe.

The first and second halves have distinct file receipts. The last permitted event is 23:45 UTC on day 14. Target geometry is frozen from training and target data may only further mask verification rows.

## Physics

The sampled acoustic column omits surface and bed water. Its half means describe point velocities. Sensor elevations are best known at Bay Point.

## Prediction

The cutoff establishes support. Actual release latency, later gauge revisions and horizontal differences between installations remain unknown.

## Decision

Keep separate per-target masks and display every absent campaign. Use Bay Point to check fully supported vertical salt transfer.

## Limitations

Agency records are quality-controlled archives. The first fortnight is assumed available at the event cutoff. No historical publication latency or archive version guarantee exists. Fixed provider along-channel conventions may reflect later processing.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep separate per-target masks and display every absent campaign. Use Bay Point to check fully supported vertical salt transfer.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-cutoff-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-layers-cutoff-20261229.json)
