# Can local weighting improve reversals without sacrificing the rest of a tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-slack-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Returning to the original estimate as flow accelerated helped both field data sets. Using only the astronomical estimate near slack left a timing problem on ebb.

## Question

The dual clock forecast improved current speeds across seasons but missed most opposing layers. Fitting for slack alone had the reverse weakness.

## Method

Combine the dual-clock estimate with the earlier error- and shear-weighted astronomical alternatives. Let the extra estimate enter as s²/(s²+u²), using forecast dual-clock mean u and the corresponding error or shear scale s estimated only from the previous record. Compare changing the average speed alone, changing the split alone and changing both. Use the error scale and both layers as primary.

## Measured

Reproduce the prior dual-clock current error, hits and false calls, original seven-frequency estimate, earlier agreement method and all available holding controls on identical timestamps. Require a lower average two-layer velocity RMS error across issues, lower day-14 error, no issue regression above 5%, no loss of correctly oriented detections, no increase in false opposing calls or missed-turn penalties for flood or ebb against the dual-clock result in both samples. Compare opposing directions at 2 cm/s in both layers and charge missed observed turns 90 minutes. Reconstruct the layer mean to 1e−12 m/s. Keep losses. No promotions on reused dates.

## Results

Using earlier error as the speed scale reduced average 14-day error from 10.42 to 10.21 cm/s at NOAA stations and 9.96 to 9.78 at USGS. It improved 12 of 14 and 22 of 27 issues. No issue lost over 5%.

Correct opposing detections rose from 510 to 530 and 265 to 279. False calls fell from 529 to 517 and 404 to 335. Ebb penalties worsened from 14.30 to 14.61 and 15.95 to 16.49 minutes. NOAA final-day error increased from 9.71 to 9.80 cm/s.

Changing the mean alone left 486 and 236 correct detections. Changing only the difference between layers gave 562 and 317, with 621 and 449 false calls. Using the earlier shear as speed scale still lost on final-day NOAA error.

## Physics

Mean speed determines how much vertical contrast is needed for opposing flow. Weighting just one quantity changes detection and false alarms in different directions.

## Prediction

The single-clock adjustment is useful near slack, but the timing and final-day checks failed.

## Decision

Use both tide estimates when fitting slack water and return to the unweighted estimate outside that range.

## Limitations

The blend is a forecast of measured layer velocities. It does not advance a conserved volume of runoff or salt.

Use the same 14 primary NOAA and 27 USGS issues from the previous two-clock tests. Each has 28 days of earlier measurements and 14 forecast days. Use the original coverage rules and time offsets including the USGS held-out months and overlapping history exclusions. No observed target velocity enters any forecast. All these records are development data. Observation timing may differ from actual availability. No simultaneous third-party two-layer forecast is available on this support.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-slack-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/projected-tide-slack-20261229.json)
