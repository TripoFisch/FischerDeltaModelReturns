# Will the same gauge transfer survive badly timed and missing reports?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-faults-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Loss of the fastest quarter of the readings was more damaging than random outages.

## Question

The observed tide amplitude relative to the local sampling and dropout pattern may matter more than the absolute river width.

## Method

Repeat the identical transfer on fixed signal stress modes from response_fit.py for all seven stations including low and high quartile dropout, deterministic gaps, loss of the last 12 hours, random dropout, both 15 min offsets and a 24 h embargo. Keep qualification and observation gaps visible. Retain the raw fallback when the fit fails. If the previous 72 hours have no data, holding is unavailable.

## Measured

Keep the four development gauges separate. Test the other seven registered USGS locations using case timestamps, seven prior days of simulated water and the same 2026 analog archive. No changes in sign, no dropping distant stations from the main result, no fitting on the scored fortnight. Require at least 80% same readings in each window. Show whole, both weeks and last day, gains relative to raw water, 72-hour model and holding, counts of missed and false turns, behavior under outages, ±3% and ±15 minutes. Aim for lower mean and median error without any >5% single-site weekly or whole-window regression or increased event counts. Report physical and point diagnostics separately. Keep the 12 earlier transfer controls distinct.

## Results

In the transfer set, recurring gaps produced 85.99 against 173.49 for the earlier fallback. Dropping random readings gave 84.99. Removing peak speeds gave 98.54 with four full-duration losses above 5% against unadjusted flow.

A 24-hour reporting delay gave 80.20, with 35 improvements over the older estimate at 95.10. One full record still lost more than 5% against raw water.

The 15-minute late-verification stress produced 17 weekly or full-period losses over 5% and a maximum loss of 49.8%. A shift only in training in the earlier direction gave five, with worst deterioration of 37.8%. These are repeated challenges of the same stations.

## Physics

A peak-biased outage distorts gain and phase differently from a random outage. No adjusted reading was fabricated.

## Prediction

The average gain persisted but timing was still a major hazard.

## Decision

Retain failed cases for testing clock metadata and timing uncertainty. Keep operations unchanged.

## Limitations

A transfer site was excluded from the first four-site hydraulic readout study. Some of its records appeared in earlier station-only work. Results are means of paired site-start RMSE in m³/s. The recorded discharge sign is unchanged. A gain at a point does not move water in the model. No equivalent issued DSM2 hydrograph was used.

The transfer concerns hydraulic readout stability at other sites. Incoming observations from these stations were already used for station-only experiments. Original water, geometry and clocks were generated with historical inputs. There is no claim of a held-out issue date, external forecast comparison, or production activation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-faults-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-faults-20261229.json)
