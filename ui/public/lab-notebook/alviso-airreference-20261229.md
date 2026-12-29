# How much forecast air cooling is already in the starting water temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-airreference-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Centering the response on the predicted fortnight improved all four two-week temperature comparisons. Warm exposure worsened and the gain fell below the required size at a common six-hour cadence.

## Question

Can isolating departures from the slower atmospheric state avoid the extra cooling in a first-day air reference?

## Method

The first registered weather response failed on the second 2016 issue. Both weather tests were cold overall. The second had an initially warm water residual already relaxing toward zero. Test three alternatives before examining any 2017 field values. Reuse the original masks, seven-day split, temperature cycles and weather files unchanged.

Start from mixed_relax. First use the 24 hour trailing air mean minus the 14 day forecast mean instead of the first day alone. The whole modeled path is assumed known at launch. Second subtract the mean over the past 96 hours, extending it to launch using the first forecast day mean. The shorter average uses the same start rule, and the response sees only earlier forecast leads after that initialization.

Third treat the modeled equilibrium of the water at launch as its measured residual from the periodic model. Translate forecast air changes away from day one at quarter strength. Relax the water itself toward this moving target, then allow the forcing memory to decay with a 72 hour scale as the starting condition loses relevance. Avoid imposing the local initial relaxation twice. For each of the three alternatives test 24 and 72 hour response times with fixed gain 0.25.

## Measured

Freeze the lowest pooled 2016 RMSE among methods better than mixed_relax at both launches. If none qualify retain the lowest only as a descriptive contrast. As in the heat plan require ≥5% pooled improvement, each site improving, no issue losing more than 0.10°C, stable clocks and forcing including nearest and six-hour sensitivity and smaller pooled absolute degree-hour error over complete issues. Record that the design follows two known development results.

## Results

After the first two development issues, the revised 24 hour response using a gain of 0.25 achieved 0.609°C versus 0.818°C without weather. It was fixed before any reserved field values were inspected.

Across the four 2017 comparisons its error fell from 0.848 to 0.785°C, a 7.49% reduction. Slough error fell from 0.823 to 0.756°C and feeder error from 0.873 to 0.813°C.

Days 1–3 worsened from 1.084 to 1.103°C. Week two improved from 0.840 to 0.756°C. Sum of absolute 24°C exposure errors rose from 258.5 to 264.8 degree-hours. Six-hour forcing retained only a 4.08% RMSE gain.

## Physics

The reference for atmospheric anomalies matters. This candidate uses the whole forecast path, including the later coarse-grid days, to center the air input. It does not estimate gate exchange.

## Prediction

A promising retrospective improvement failed two prespecified safeguards. Water observations after launch were excluded, but the air reforecast itself was produced later.

## Decision

Keep the forecast-mean reference experimental. Test independent seasons and forecasts available at launch, with warm exposure and cadence as required checks.

## Limitations

These are alternative assumptions for meteorological forcing of a point temperature. Use of a modeled fortnight mean is possible with a complete reforecast at launch but not a forward heat integration using earlier leads only.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the forecast-mean reference experimental. Test independent seasons and forecasts available at launch, with warm exposure and cadence as required checks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-airreference-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-airreference-20261229.json)
