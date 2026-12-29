# What could the Bay instruments supply before a fourteen-day launch?

Can a single prelaunch data path supply current profiles, density gradients and geometry without learning from the next fortnight?

## Design

For each campaign use 00 UTC on day 15 as a hard cutoff. Select the longest group of at least five consecutive 0.30 m acoustic bins with at least 90% availability over wet training rows. Require speeds below 6 m/s and ranges below 85% of pressure height. Freeze the median pressure, bin range, angular convention and source clocks before decoding or using verification velocities. Keep missing campaigns visible.

Rebuild USGS data privately from the previous receipts. Use released fixed PST for current profiles, UTC-qualified conductivity, approved unflagged 00095 and the two designated lower sites for each horizontal gradient. Use Bay Point 4 ft and 30 ft; at Toland the upper height is unknown. Never score a vertical difference at Van Sickle. No postissue pressure, availability or heights may set any forecast parameter.

Split input and target files physically. Compare their envelope hashes and date extrema. Score current and salt on their own unchanged valid rows and retain each day. Require at least 80% per training and verification fortnight for reported group results and flag deficient coverage separately.

## Evidence and decision

Publish file and issue receipts, last prelaunch readings and ages, per-gauge support, unavailable leads and any selection change from retrospective support. Assert the model sees only training dictionaries and a generated clock.

## Calendar and protection

Source 6309a0b3d07a467502d90a16276b7fcfcb024f0d. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Up to two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests or deployment. Forecast issue 00 UTC on day 15 with inputs ending strictly earlier. These replays use revised historic archives and cannot establish as-issued availability. Each historical season has appeared in earlier diagnostic work.

## Limits

Agency records are quality-controlled archives. The first fortnight is assumed available at the event cutoff. No historical publication latency or archive version guarantee exists. Fixed provider along-channel conventions may reflect later processing.
