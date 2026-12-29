# Can prior flow and acceleration distinguish a timing error from an amplitude error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-currents-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Three days of recent flow and acceleration predicted subsequent gauge discharge much better in all 24 replays.

## Question

The seven-day warm water trajectory offers prior model and local measurements on the same clock. Can those identify a repeatable phase difference?

## Method

Over the seven-day prelaunch trajectory estimate the relative phase and amplitude from measured flow anomalies versus model flow and its time derivative normalized to 12.4206012 hours. Compare amplitude only, the two-component response, and separate responses for positive and negative model flow. Test a 72-hour calibration and a held 24-hour check from the preceding six days. Protect integrated delivery in the point forecasts. Bound coefficients only with physical sign tests, avoid gauge tuning.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

The 72-hour method gave 117.80 m³/s against 265.82. All 24 full periods, all 48 station weeks and all 24 final days improved. Final-day error fell from 258.46 to 116.46. Whole-run direction agreement rose from 94.11% to 96.44%.

The seven-day method gave 114.78, compared with 210.82 for amplitude alone. Separate positive and negative responses gave 113.04. The prelaunch check gave 115.68. The first week still had isolated losses of 6.71%, 5.1% and 8.4% for these three alternatives with phase. The 72-hour fit had none.

Seven-day results in m³/s were 59.50 to 47.6 at Bacon Island, 138.08 to 71.3 at Middle River, 225.56 to 60.5 at Threemile Slough and 640.15 to 279.7 at Rio Vista.

## Physics

A time derivative allows an oscillatory signal to move earlier or later as well as changing its range. A gauge-to-model phase discrepancy can arise from location, tide travel, clock handling or hydraulic forcing.

## Prediction

The shorter calibration passed the nominal point checks on four stations. It has not established better forecasts at other times or better network dynamics.

## Decision

Advance the 72-hour point response to clock, outage and temporal tests. Do not feed the adjusted meter prediction back as a water boundary.

## Limitations

Conditional boundary inputs are already known in these replays. This is a point estimate, with no new independent weather forecast or matched agency challenger.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-currents-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-currents-20261229.json)
