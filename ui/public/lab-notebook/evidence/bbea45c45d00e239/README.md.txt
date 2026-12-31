# A real delivery clock for the Martinez pressure test

The measured cutoff is 31 December 2026 at noon UTC. This is a
research issue. We need an actual earlier pressure forecast and a
timely stage and pressure reading to begin. The first eligible
target is 15 UTC. The first forecast lead is the time from the
actual forecast receipt to that target. No accuracy result is
available at registration.

The weather receipt passed its first gate. All 79 pressure records
arrived from the same forecast run by 08:42:07 UTC on 31 December.
The original weather receipt digest is
`ee4f14c2d14bca9f8a9e6a3c8f31faf0a0177f1095611b8d3e8a857e66219caa`.
A weather receipt alone establishes neither station support nor a score.

Use a single original [ECMWF operational
run](https://www.ecmwf.int/en/forecasts/datasets/open-data)
from 00 UTC on 31 December, retrieved directly from the publisher.
Source © ECMWF under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [native pressure study](../delta_operational_pressure_20261231/README.md)
documents the pressure transformation, comparison schedule and guards.
Use the original catalogue, pressure messages, grid, clocks and receipt
times. Do not substitute a later run or interpolate forecast weather.

Run [issued_weather.py](issued_weather.py) with a private working
directory before noon. It captures missing messages serially. All
79 must pass no later than the cutoff. A partial transfer is
ineligible. The following commands refer to this same working directory.

1. Run [seal_issue.py](seal_issue.py) with the directory and 15 at
   12:15 UTC. The earlier seven days of observations end at exactly
   noon. Preserve any rejection. Only if unavailable, run again
   with 30 at 12:30 and then 40 at 12:40. Stop at the first successful
   seal or at 12:50. Never repeat a missed slot.
2. Keep the original private arrays. Save the matching issued.json
   with the study records and its independent SHA256 digest.
   Lock the [separate timing
   supplement](../delta_tide_future_20261231/README.md) independently.
3. After 14 January 2027 noon UTC, use [verify_native.py](verify_native.py)
   with the directory to check the first locked forecast and obtain
   the corresponding observations. It requires the original issued.json
   alongside the scripts. Compare at fixed native valid times.
   Missing support remains unavailable.

A single completed forecast would establish timely delivery only for
this cycle. It cannot by itself support a change to the operating model.
