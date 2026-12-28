# Can six silent rivers use their existing weather forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/network-weather-routes-20261227.html) · River budgets and transport · 2026-12-27 · completed

All six rivers received the right modelled flows. The five Venice inputs also changed when a barrier closed, so the combined repair failed.

## Question

Can the Golden Horn and Venice receive exactly one routed flow without disrupting tides, salt or barriers?

## Method

Compare the released tidal input paths to the already computed runoff series through a seven-day warm-up, historical drivers and a 48-hour forecast sensitivity check using one frozen archive.

## Measured

Matched source, flow, timing, volume, file delivery, salinity, levels, available interior observations and gate behavior.

## Results

All six rivers received the right modelled flows. The five Venice inputs also changed when a barrier closed, so the combined repair failed.

Over the 48-hour extension the added water amounted to 578,345 m³ in the Golden Horn and 5,097,600 m³ in Venice. The largest change in channel salinity was 1.61 and 7.49 respectively.

An extra closure occurred at Chioggia on 20 December during warm-up. No interior Venice water-level series met the comparison requirements.

## Physics

The flows matched independent interpolation at every step. The same sea levels drove both runs. Small changes in lagoon levels crossed a control threshold.

## Prediction

Seven days of warm-up, 420 historical quarter hours and 192 future quarter hours tested delivery and sensitivity. No forecast skill was scored.

## Decision

Do not release the combined repair. Check the Golden Horn separately and trace all four Venice barriers.

## Limitations

The store was sampled later than the issued files. The snapshot cannot reconstruct the exact inputs available at a past issue.

Public gauge files were unavailable. The three boundary series use a shared radar and cannot validate lagoon levels.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Original driver records stay outside the repository.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new catchment driver results.
- 2026-12-27 · Results checked on 27 December UTC. Do not release the combined repair. Check the Golden Horn separately and trace all four Venice barriers.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/network-weather-routes-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/network-weather-routes-20261227.json)
