# Does less frequent input change the forecast at the very same six-minute targets?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cadence-training-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Thinning the training record gave a small average velocity benefit with more false alarms. Nearly all the gain came from the Hudson.

## Question

Can changes to the fitting record, rather than changes in what gets counted at verification, explain the difference between the two instruments?

## Method

Keep six-minute targets, 28-day history and the original seven frequencies. Compare the full training set with one out of two, three and five readings at each phase and two out of five evenly spaced to the extent possible. For the irregular 15-minute pattern use actual time in the derivative and exponential with history no older than one hour. Fit identical features to the corresponding earlier measurements and construct a forecast at six minutes. Recompute the seven frequencies from each reduced history. Test sensitivity to the acceleration feature by comparing a purely linear causal response. Keep the mean flow exactly common across the shear alternatives at each cadence.

## Measured

Check full-resolution reproduction and discharge equality. Score velocity, opposition hits and false alarms, flood and ebb timing, missed turns and day 14 on exactly the same readings. Preserve all phases, within-site changes and the aggregate. Require improvement across sites with no loss of hits or timing and no >5% regression before accepting a new cadence. A reversal of relative rankings requires repeated evidence at multiple phase offsets.

## Results

At six-minute verification, the memory estimate went from 0.14537 to 0.14500 m/s mean error when its training interval averaged 15 minutes. The corresponding clock fit stayed near 0.14548. Day 14 moved from 0.14195 to 0.14144 for memory.

Relative to full training, hits rose from 273 to a phase mean of 281.4. False calls rose from 320 to 330. At the Hudson site alone the difference was 8.6 extra hits and 10.8 more false calls. Roe Island error increased from 0.127887 to 0.127945 m/s.

The linear response trained on that schedule found 223.8 true samples and 281.8 false ones on average. Its mean velocity error was 0.14572 m/s. The original memory and tidal predictions matched the earlier forecasts to within 1e-10 m/s.

## Physics

The earlier acceleration estimate changes as the time between measurements grows. This test changes the amount and spacing of fitting data together.

## Prediction

A small aggregate improvement did not reproduce across the sites and came with a loss in specificity.

## Decision

Retain the full history at native resolution.

## Limitations

The five training shifts share most of their physical forcing. Fractional counts are averages of integer results over these shifts.

Use only the previously opened NOAA profiles with 28 days before the 2013-08-27 Bay and 2019-09-29 Hudson cutoffs and 14 days after. The three Bay sites share a date. All four target intervals have been inspected. Use the same full timestamp pairs, coverage, bins and orientation as the tide-prediction transfer test. Leave the USGS 2023 shelf closed. No true competitor has a matched two-layer record here. This diagnostic uses archival data and cannot prove when the readings were delivered.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cadence-training-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cadence-training-20261229.json)
