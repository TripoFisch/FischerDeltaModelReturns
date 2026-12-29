# Can several dissimilar rivers identify a common tide distortion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-lowrank-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The other gauges supplied useful information, but a local nonlinear fit was still better.

## Question

Motion shared by distinct branches can be visible where one measurement is too noisy. Combining stations can also erase valid timing and amplitudes.

## Method

Project each local nonlinear coefficient vector onto one or two common directions derived solely from other eligible sites at the same historical cutoff. Normalize by local tidal variation. Contrast exchange across the network with a local fit and a sign reversal. Use the untouched reference when fewer than four other sites qualify.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

One shared direction scored 205.50 m³/s, improved 38 of 45 and passed the timing, delay and gain tests. Two scored 204.47 and improved 41. The local correction scored 201.34 and improved 42.

The worst relative loss across the challenges was 3.19% in one direction and 3.33% in two. Full-amplitude variants reduced average error to 188.09 and 185.68 but breached the last-day protection at two nominal starts each.

The reversed local signal worsened 32 full-period records by over 5%, confirming the importance of the sign.

## Physics

Common directions were calculated from other gauges only. The amplitude still comes from the local prelaunch fit. This is not a substitute at an ungauged location.

## Prediction

Shared directions retained some gains at a small cost to the average. They did not surpass the simpler site-only fit.

## Decision

Retain the local correction as the primary research method. Do not pool stations by default.

## Limitations

The reference already uses one quarter of the longer tide adjustment. Each extra correction is a second distinct addition to that same estimate. These four dates are now development records. Gauge estimates do not move modeled water. No paired DSM2 or external issued series is available here.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-lowrank-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-lowrank-20261229.json)
