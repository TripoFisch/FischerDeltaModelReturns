# Can the earlier transverse tide identify where a rotating fit is trustworthy?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-signal-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Weighting the turn term by the earlier vertical contrast reduced the worst instrument loss from 5.23% to 3.18%. It still added false alarms.

## Question

The new tide term helped nine instruments but harmed a survey near Cape Henlopen. Is part of the transverse signal too noisy to use?

## Method

For each instrument, use only its prior paired measurements. From the seven-constituent fit compute transverse mean tidal variance divided by itself plus residual variance. Use that fraction and its square root as fixed alternatives for blending spin into joint. Also test rotation-invariant weighting from the minor principal component and one using the vertical velocity contrast across the two bins. Keep the predictions continuous.

## Measured

Reuse the primary 14-day metric, directional checks, last day and first five days on each of four cohorts. Require no cohort loss, no site loss above 5% and fewer false alarms without fewer correctly oriented hits relative to joint. No fit to a target site’s future, no site exceptions, no deployment.

## Results

Across 30 now-open instruments the contrast weighting lowered error at 29 relative to the shared slack reference. Mean axial errors in the original 14 and next six fell from 10.076 and 7.384 to 9.776 and 7.271 cm/s. The most recent Bay and external groups fell from 8.755 and 9.564 to 8.633 and 9.332 cm/s.

The largest loss was 3.83% with transverse variance weighting and 1.77% with weighting by the minor principal direction. Both improved all four group means.

The contrast option made 224 false calls at the latest Bay instruments and 282 elsewhere compared with 221 and 278. Outside the Bay the last day worsened from 10.371 to 10.422 cm/s. The minor direction recovered 73 rather than 74 opposing Bay readings.

## Physics

A regular tide in the contrast of two layers may help distinguish an organized rotation from a variable sideways current. The inputs are historical, but the choice to study them followed inspection of the same windows.

## Prediction

The largest average velocity loss was contained. None of the four rules passed the combined safeguards.

## Decision

Keep the contrast measure for independent checking. Do not classify the gains as a new sealed test.

## Limitations

Reopen all 30 primary NOAA records for development only. Keep the previously sealed comparisons as the test record. No USGS, flume or DSM2 comparison here. Forecasts use history from before launch only. Reject retrospective fixes for release.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-signal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/turn-transfer-signal-20261229.json)
