# Can local spring-neap phasing improve the 25-hour estimate of non-tidal flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-carrier-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Removing the last fraction of tide from the daily mean gained one local win but no improvement in average error.

## Question

A daily average retains some part of each astronomical mode. That remainder depends on the cutoff time and on gaps.

## Method

Subtract the exact predicted residual over the available last 25 hours to estimate an untidal mean. Compare mean, robust median and four-block median. Blend only the excess over a 21-day simple model at fixed weights. Require equal constant-input forecasts and near-exact removal of a known synthetic signal. Keep the original method when the longer archive is unavailable.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

The amended quarter correction scored 215.99 and improved 43 of 45 against the four-term forecast. The existing quarter correction scored 215.97 and improved 42. Both lost one final day by over 5%.

The median and four-block estimates scored 198.57 and 193.74, with two and three full-interval losses over 5%. They use the full oscillation correction.

Constant-input invariance passed. The pure 100 m³/s sine left 0.449 m³/s RMS error in the full reconstruction, so this is approximate recovery.

## Physics

The remaining fraction of the tide in 25 hours was too small to explain the broader deficit.

## Prediction

A 0.02 m³/s change in the mean gives no evidence of a general advantage.

## Decision

Keep the original quarter estimate for subsequent comparisons.

## Limitations

These are means of site-start root mean square errors in m³/s, with one vote per eligible pair. Discharge is signed in gauge convention. Forecast clocks were reconstructed from a later USGS archive. No matched issued competitor or network replay is available on these four dates. Seven of 52 nominal starts lacked sufficient history or targets.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-carrier-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-tide-carrier-20261229.json)
