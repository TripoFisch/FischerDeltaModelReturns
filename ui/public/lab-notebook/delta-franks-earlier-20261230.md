# Does the preceding model run improve Holland Cut without recycling a tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-earlier-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A preceding run aligns closely in volume. On the two eligible starts, using its complete earlier history reduced Holland error by 70 percent but made Rio Vista much worse.

## Question

Does an earlier model trajectory ending at the new warmup's exact start improve initialization on the later supported dates?

## Method

Test only November 2 and November 19, using the October 18 and November 2 archives respectively for the earlier part. Require exact continuous five-minute support, matching geometry and strictly pre-issue states.

Transfer total mass by cell and pool including all bed. Compare the full preceding interval with a 149-hour matched length where possible. Score only on the two November dates and show separate control errors.

## Measured

Use all eligible quarter-hour proxy observations at the five sites on November 2 and November 19. Reproduce paired pressure and direction checks and use the existing error guards. Compare to earlier models and keeping the last Holland reading.

Require lower absolute, root mean square and centered squared errors at Holland on each date. Require both five-site averages to fall for each week and overall, and both averages to fall at the other four sites combined. Veto any station-period loss above one percent.

## Results

The two eligible earlier intervals lasted 15 and 17 days. The absolute changes in water volume across all compartments summed to 79,357 and 67,487 cubic metres at their joins. No verified October 3 sediment input was available to precede October 18.

Across 12,383 November pairs the Holland root mean square error fell from 3.438 to 1.021 estimated mg/L with full earlier histories and to 1.245 with just the earlier 149 hours.

Full histories reduced five-site error from 6.380 to 6.215 and raised the other four from 7.115 to 7.513. Rio Vista mean absolute error rose 82.7 percent on November 2. For the short intervals the corresponding five and four site errors were 6.171 and 7.402.

## Physics

The join uses the same five-minute instant on both trajectories. This closely aligns water volumes while preserving suspended inventory and bed material. The prior run held the three inlet concentrations constant after its own issue.

## Prediction

Both earlier trajectories improved the Holland average yet lost to the last reading on both dates. Neither passed the other-station checks.

## Decision

Do not use older archives directly as the operating start. Test updated measurements at the source boundaries before attributing this loss to the hydraulic route.

## Limitations

The predecessor is an archived simulation with its own forcing assumptions, not observed flow or a verified forecast. The overlapping clocks do not guarantee common water volumes at their join. No predecessor with verified suspended inputs is assumed for October 18.

## Reproduction

Use the matching derived archives and instructions in this study.

## Record history

- 2026-12-30 · Registered predecessor coverage, transfer and breadth checks before computing new model results.
- 2026-12-30 · Initial geometry guards rejected ragged channel data and attached basins. Verified nested arrays and complete basin definitions before proceeding with the four successful archive joins.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-earlier-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-franks-earlier-20261230.json)
