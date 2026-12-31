# Which Sturgeon releases made the forecasts we compare with DSM2?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-issue-editions-20261231.html) · Forecast verification · 2026-12-31 · completed

All 24 Delta launches in the complete 14-day comparison used releases from 1.2.0 to 1.9.2. None came from a 2.x release. Each score and observation count stayed unchanged.

## Question

Can each version in the twice-daily Delta comparison be traced to its issued forecast without assuming that all runs used the installed version?

## Method

Use the paired observations and public times from delta-halfday-20261231, ending at December 31 00 UTC. Archive review already suggests a mix of six early versions and an earlier Montezuma Slough assignment. This is an audit of the labels only. Do not reassign gauges, remove an unfavorable issue or use new observations.

Recompute the comparison from the same archived numerical inputs. For each distinct timestamp in the union of published station groups use only the ledger’s Sturgeon variant and its exact publication receipt. Require exactly one launch and a numeric three-part release. Withhold an ambiguous release rather than borrowing the current version. Check a missing release, another variant, a malformed value and a duplicated timestamp independently. Count each publication once regardless of how many gauges were scored.

Remove the added metadata in memory and require the rest of the output to be byte-identical to the existing scorecard. Report the number of launches per version, incomplete support and where older versions limit the interpretation of accuracy. Keep the existing forecast digest and the original research outputs. No estimate of current model performance can be inferred from an older version label alone.

## Measured

Publication receipts by Sturgeon version

Coverage of exact publication times in the 14-day forecast archive

Byte agreement of all scores and station metadata

## Results

Eight starts were from 1.2.0, two from 1.3.0, one each from 1.5.0, 1.6.1 and 1.8.0, and eleven from 1.9.2. All 24 publication times matched exactly one recorded Sturgeon edition.

Nine regression checks passed. Removing the release lookup reproduced the previous paired report byte for byte, including its 67,679 measurements paired with both forecasts.

## Physics

A software label does not change the flow or salt transport being tested. Earlier channel assignments stay with the prediction that originally used them.

## Prediction

A version listed for the current viewer does not tell us which forecast was scored. Archive evidence identifies those earlier forecasts, and future forecasts must earn their own 14 days of measurements.

## Decision

Include only verified release labels alongside the scored publication times. Keep ambiguous releases unidentified and retain all original forecast errors.

## Limitations

The dates and broad version mix were already inspected. This test validates attribution, not predictive skill.

A software release label does not identify all inputs, calibrations, station locations or effects of a later change.

## Reproduction

Use the stored score inputs through December 31 at 00 UTC. Run the commands in README.md. Verify the version counts, missing records and historical digest in versions.json.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Include only verified release labels alongside the scored publication times. Keep ambiguous releases unidentified and retain all original forecast errors.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-issue-editions-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-issue-editions-20261231.json)
