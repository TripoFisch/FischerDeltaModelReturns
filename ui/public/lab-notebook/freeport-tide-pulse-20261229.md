# Can we identify inappropriate extrapolation during a pulse before launch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-pulse-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A recent rise in the river was unreliable evidence that it would keep rising.

## Question

Stationary astronomical tides and a rapid change in through-flow can be confused with one another.

## Method

Look for change in a trailing 25-hour detided mean against its own median change and the prelaunch residual tide. Use a continuous ratio to shorten the memory of the mean or of the unresolved frequencies. Separately test an exponential relaxation of one recent daily change and a one-sided shift. Bound the correction using only the preceding seven days. Require a counterexample on a pulse reversal and a true shutoff.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

Bounded drift and a weighted pulse reached 196.83 and 195.50 m³/s. Their worst full-window errors rose 477.73% and 268.96% relative to the simple clock.

Damping the uncertain tide reached 193.56 without a full-duration veto, but one first week, one second week and five last days exceeded 5% harm.

An abrupt stop left about 604 m³/s RMS error in the simple forecast. On the synthetic pulse reversal the weighted extrapolation missed by 182.91 m³/s.

## Physics

A gauge before a shutoff cannot observe the later release decision. A hard cap on drift still permits large relative mistakes in a quiet interval.

## Prediction

The apparent average gain failed the weekly check and the constructed counterexample.

## Decision

Reject extrapolation. A release or upstream transit signal needs separate evidence.

## Limitations

These are means of site-start root mean square errors in m³/s, with one vote per eligible pair. Discharge is signed in gauge convention. Forecast clocks were reconstructed from a later USGS archive. No matched issued competitor or network replay is available on these four dates. Seven of 52 nominal starts lacked sufficient history or targets.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-pulse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-tide-pulse-20261229.json)
