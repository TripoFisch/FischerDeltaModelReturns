# Will the same tide calculation transfer across seasons in another year?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-tributary-challenge-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A recent local tide estimate beats the previous 25-hour average on all 46 eligible 2024 starts. Extra tidal components improve overall error, with important weekly exceptions.

## Question

The Delta gauges share a watershed. Does the candidate help on earlier dates with different discharge and water operations?

## Method

Re-run the fixed 21-day four-component and longer astronomical choices with the 25-hour flow hold on launches 2024-03-01, 2024-05-01, 2024-07-01 and 2024-09-01 at 08 UTC. No actual solver forecasts for this transfer. Freeze scoring and prediction files before obtaining discharge. Preserve station identity, station moves and flag changes, and stress target clock and scale. Test the full roster even if the method failed in 2026.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

For 13 sites and four proposed dates, 46 of 52 starts have sufficient support for the simple fit. Their mean RMS discharge errors are 703.33 m³/s for holding the last reading, 495.07 for the 25-hour average and 205.41 for four tidal components. The four-component estimate wins 44 comparisons against holding and 46 against the average.

The four-component estimate predicts the correct flow direction about 92% of the time. It improves 44 of 45 supported last days over the 25-hour mean. No weekly loss exceeds 5% against that mean under the registered checks.

At 45 comparable starts the more detailed 28-day fit drops mean error from 209.08 to 170.79 m³/s. On week two it loses by more than 5% twice. The largest loss is 15.73% at 11337080 in July.

## Physics

A recent oscillation is often much more informative than a constant on a tidal river. Extra frequencies can move energy into the wrong week.

## Prediction

The basic result transfers to the earlier data. The more complex rule misses the weekly test. No hydrodynamic solver forecasts were available for this 2024 evaluation.

## Decision

Retain the basic clock as a strong point comparator. Check partial corrections from the longer record.

## Limitations

Published historical records can be revised. Historical availability at each forecast cutoff is unknown. Sites without valid training and verification records are excluded. Four starts do not sample the whole year.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-tributary-challenge-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-tributary-challenge-20261229.json)
