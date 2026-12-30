# Can an older overlap recover unequal or two-week delays in satellite coverage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/openet-coverage-edge-20261230.html) · Watershed observations · 2026-12-30 · completed

A week of overlap and two successively earlier cutoffs recovered delayed daily observations in simulations while preserving outage alerts and stored values.

## Question

Does asking for the last full week help when a single date has disappeared? Can a second, older cutoff recover a date range rejected at both recent ends?

## Method

Compare the one-day overlap and a one-week overlap. Keep the same six polygons, service contract, stored-measurement protections, request count limit and cutoff. A separate alternative tries day 14 after two consecutive failed ends before going back to the recent cutoff.

Replay the previous five scripted cases unchanged. Add a 13-day moving delay, 13 days of moving empty support and a true 404 outage. Examine the next valid dates through 97 hours, count failures, and check for any rewritten dates.

## Measured

Select a repair only if complete common-week support and true failure reporting are preserved, the budget is kept and an unsupported test case recovers without a false daily reading. Require the last 31-day coverage of the first candidate to be preserved. Report lagged availability and extra requested date volume as costs.

## Results

With a single day of overlap the uneven coverage case had one failed request and the late gap case had five. Using a week of overlap reduced both counts to zero without rewriting any held dates.

When the simulated service rejected any query ending after its latest day, 13 days behind, both prior trials failed all 18 requests over 97 hours. A second earlier cutoff recovered all six responses after 12 failures. Shared coverage advanced from December 16 through December 19. An empty list in place of HTTP 404 gave the same result.

A genuine 97-hour outage still failed all 18 calls. The prior records did not change. The 31-day replay still used 96 requests and reached January 25. With no earlier holes each query requested up to six more dates than the first trial.

All 81 focused adapter, collector and regression tests passed locally.

## Physics

The one-week footprint stays fixed. Increasing the range requested may recover support but cannot supply an unobserved date.

## Prediction

No model forecast will be selected or evaluated. Leave issued forecasts, solver settings and protected dates untouched.

## Decision

Keep the one-week overlap locally. After HTTP 404 or no usable records, move the next scheduled end back seven days, then fourteen on a repeat failure. Return to the recent cutoff after that. Record every failure and do not advance the observation date without new readings.

## Limitations

Only scripted responses can be compared without a configured credential. Existing field records and protected periods remain untouched.

The isolated runner had no configured OpenET credential. No authenticated request was made. The controlled tests assess the collector only and do not establish that live delivery has resumed.

## Reproduction

Follow the attached plan against the private branch based on 1194c3aae756e811de8766539a78a645bff24d0e.

From the project root, run the two scripted replays and tests listed in the evidence notes. Use a separate store and one serialized runner per variant.

## Record history

- 2026-12-30 · Registered two alternatives after the first overlap trial left one unsupported sample in a simulated delay.
- 2026-12-30 · Kept both changes for the local collector after testing true outages and two kinds of coverage delay.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/openet-coverage-edge-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/openet-coverage-edge-20261230.json)
