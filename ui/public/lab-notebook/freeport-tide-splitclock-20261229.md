# Can tidal constituents be resolved individually across a short record?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-splitclock-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A weak penalty looked excellent on average and still harmed three station weeks.

## Question

A fitted pair of neighboring frequencies can cancel in the training window but diverge by day 14.

## Method

Independent experiment with a 28-day centered harmonic basis. Evaluate SVD shrinkage of directions whose singular values fall below a square-root information scale, alternate ridge penalties of 1 and 25 percent of available information, and a phase-stable subset. Hold the astronomical frequencies fixed and do not pick a method after new data arrive.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

The unpenalized full fit scored 192.24, singular-vector shrinkage 192.19 and the shorter set 195.27 against 232.38. Each still had one full-period loss above 5%.

A 1% penalty reached 191.91 and improved 40 of 45. It passed the full-period screen but lost one first week, two second weeks and five final days by over 5%.

A 25% penalty raised mean error to 256.24 and produced 31 full-period losses over 5%.

## Physics

Damping unresolved combinations of nearby frequencies does not protect the recent mean or a rapidly changing river.

## Prediction

Smaller overall error conceals substantial local losses.

## Decision

Reject replacing the smaller predeclared correction with any of these full fits.

## Limitations

These are means of site-start root mean square errors in m³/s, with one vote per eligible pair. Discharge is signed in gauge convention. Forecast clocks were reconstructed from a later USGS archive. No matched issued competitor or network replay is available on these four dates. Seven of 52 nominal starts lacked sufficient history or targets.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-splitclock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-tide-splitclock-20261229.json)
