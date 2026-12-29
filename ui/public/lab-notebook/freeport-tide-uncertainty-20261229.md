# What is the error range of a local tide forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-uncertainty-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

An intended 80% interval covered about 79% on average, falling to 69% in one water year.

## Question

Identifying the dominant cycle may hide uncertainty about the daily mean and exact reversal times.

## Method

Estimate lead-specific error quantiles from earlier reconstructions with the same station, local 25-hour and astronomical controls. Leave an entire water year out. For the earlier-year causal historical check train only on prior issue windows, excluding overlapping starts. Require at least three earlier starts and separate pulse, low velocity and strong reversal periods for descriptive checks. Show interval widths, observation counts, 80% coverage and interval score for each day. No Gaussian calibration from future data.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

The strictly earlier, asymmetric quarter-model limits covered about 79% across 2,323 station-days and 222,354 readings. Average interval width was 549 m³/s and average interval score 837 m³/s.

Day one had 79% coverage and 512 m³/s width. Day 14 had 78% coverage and 674 m³/s width. Water-year means ranged from about 69 to 89 percent.

## Physics

Earlier errors allow strongly asymmetric fluctuations. A few prior launches do not represent the full discharge range.

## Prediction

The pooled coverage overstates reliability in water year 2023. The low-range sensitivity uses measured flow excursion, not local velocity.

## Decision

Keep a range by lead and site. Withhold a general claim that four in five readings will be inside it.

## Limitations

Flow in cubic metres per second. Only the separate station prediction is tested. The forecast labels here do not imply that earlier readings were publicly available at launch.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-tide-uncertainty-20261229.json)
