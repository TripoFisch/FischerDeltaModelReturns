# Does the sunlight a water parcel receives explain the afternoon misses?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-sunlight-path-20261227.html) · River budgets and transport · 2026-12-27 · completed

Explicit sunlight along the path reduced daytime RMS error from 0.185 to 0.176 °C. At night it increased from 0.141 to 0.172.

## Question

Can explicit day length and solar exposure explain the part of Gridley heating missed by a smooth daily cycle?

## Method

Use river_routing.heat.sunlight with the configured Gridley coordinates, clear sky and sea-level reference. Integrate nine half-hour midpoint values over the 4.5-hour travel path. In each prior seven-day window fit a constant and a nonnegative response to this mean radiation for Gridley minus the release 4.5 hours earlier. Predict the change in that difference, anchored to the last reading. Future calendar sunlight is known at issue. No future measured weather or temperature enters.

## Measured

Compare the same exact pairs, earlier same-day-clock method, daily sine wave, travel alone and holding. Report individual lead, day, night, first and second periods with their MAE and RMS. Report the response distribution and how often it reaches zero.

## Results

Explicit sunlight along the path reduced daytime RMS error from 0.185 to 0.176 °C. At night it increased from 0.141 to 0.172.

Overall 4.5-hour RMS was 0.174 against 0.164 for the prior same-clock comparison.

## Physics

Day length explains some heating. Clear-sky sunlight alone cannot track cooling overnight.

## Prediction

The first chronological group and night checks failed.

## Decision

Keep the earlier approach for research. Reject this substitution.

## Limitations

Travel time is assumed. The two chronological groups are from one historical event without verified issue-time receipts or a matched competitor.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the earlier approach for research. Reject this substitution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-sunlight-path-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-sunlight-path-20261227.json)
