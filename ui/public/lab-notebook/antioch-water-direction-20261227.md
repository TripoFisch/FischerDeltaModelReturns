# Does the error depend on the direction of the tide at Antioch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/antioch-water-direction-20261227.html) · Delta salinity · 2026-12-27 · completed

The model misses more salt on westward flow than on eastward flow at four sites relative to their own average. Port Chicago has the opposite pattern.

## Question

Do the conductivity errors change systematically between incoming and outgoing water, and is the same pattern present at Jersey Point or Emmaton?

## Method

Retain five-minute endpoint flows and volumes on each passive-probe channel. Use the mean flow over the previous quarter hour. Orient by the model channel convention and verify direction before calling either sign flood or ebb. Separate intervals with opposite endpoint signs. Compare free and initialized errors with the gauge readings at the end of those intervals.

## Measured

Report counts, biases and RMS errors by direction, event, site and week. Require at least 48 observations per sign, site and event and consistent sign of the difference in at least three events before interpreting an asymmetry. No independent current measurement assumed. A change in phase or local mixing would need separate work.

## Results

The model misses more salt on westward flow than on eastward flow at four sites relative to their own average. Port Chicago has the opposite pattern.

Westward minus eastward signed error in µS/cm was −416, −680, −975 and −772 at Antioch, −131, −254, −140 and −206 at Jersey Point, −171, −723, −983 and −535 at Emmaton and −702, −1250, −1040 and −1272 at Collinsville. Port Chicago had +351, +535, +662 and +153. Both directions had at least 48 comparisons in each case.

## Physics

The asymmetry is repeatable. Tidal phase, mixing and front motion could all contribute.

## Prediction

These are observed conductivity errors grouped by modeled water direction.

## Decision

Preserve direction in subsequent checks. Do not fit a common directional correction.

## Limitations

The first three replays use some later boundary information. The storm has 332 hours and gaps including the end at Port Chicago. All four use historical initial conditions. No matching two-week DSM2 conductivity series was available.

Direction uses the two endpoints over 15 minutes. Mixed intervals stay separate. No independent current record verifies reversal times.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Preserve direction in subsequent checks. Do not fit a common directional correction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/antioch-water-direction-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/antioch-water-direction-20261227.json)
