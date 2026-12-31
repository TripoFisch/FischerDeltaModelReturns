# Can channel shape predict which tidal correction travels?

## Why change the question?

The separate delta-tidal-shape-20261231 test found that delaying a forecast wave helped Grant Line Canal while sharing the signal across paths helped Rio Vista. Across 23 sites a reversible storage response improved the mean but hurt Grant Line. The site contrast is a discovery, not confirmatory evidence. This test fixes station-independent rules before computing their later forecast scores.

## Information boundary and clocks

Use the same archived ledger and observation database at the 00 UTC cutoff on December 31. Test starts from December 19 through December 28, 2026 UTC inclusive. The last December 16 discovery start finished its second lead day before this test begins. The discovery study also reported whole-fortnight averages with unchanged late predictions that can share observations with the present window. This transfer check separates launch dates and early forecast hours. It is not an independent season or a blind sample of all readings.

For each physical site and quantity use the earliest published paired issue per UTC half day with a matched target, before requiring measurements in both lead days. Do not replace an incomplete issue with a later issue. Use identical publication, issue, reference, target and measurement for the two models. Keep failed clocks, missing pairs and exclusions visible. Require 48 hours elapsed from publication. Use every matched salt reading on the two supported lead days. Compare holding on its own subset with a captured starting value. No third-day or 14-day accuracy claim.

Use only information in each issued Sturgeon curve and fixed physical descriptors from the August to November cases in the earlier DWR channel inventory. Do not use the inventory's conductivity or tide results. The inventory was reconstructed later, so this checks a proposed representation of earlier channel geometry and does not show that the new procedure ran when those forecasts were public.

## Fixed descriptors

Read channel order and width and depth from the six blocks of bay_reaches_20261229/analogue-shape.csv. Require the same external IDs and order in all blocks. Cross-check the archived forecast element number against the configured channel where a unique registration is available. Ambiguous station days or disagreeing IDs retain the control. Require positive width and depth, at least two surveyed sections and full section support on every historical date. Use each qualifying channel's median width and median width to depth ratio over the six cases. Compute thresholds over the entire supported channel inventory without inspecting later errors.

Broad shallow channels allow water from several paths to arrive at different times across the section. In narrower channels a common phase shift can matter more than that lateral spread. This is a test of a relative geometric scale, not a measured mixing coefficient.

## Candidates and controls

Use the earlier 24-hour operators and the trailing second-day rule without changing constants. First-day corrections require 24 hourly forecasts, second-day corrections require a 24-hour forecast block with at least 22 points on the second day. Otherwise keep the original forecast.

1. If width divided by depth reaches the network median, use the split-path response. Otherwise delay the wave by half an hour.
2. Apply the same rule using width alone.
3. Avoid an abrupt threshold by blending the delay with the reversible storage response. The weight on storage equals the channel's empirical percentile of width divided by depth, with half weight for ties.

Retain the unaltered forecast, the three uniform responses, and the opposite phase sign as controls. Use each site's own pre-issue map. No station-specific constants. Preserve daily mean concentration on each modified forecast block.

## Decision

Require at least 16 paired starts on eight publication dates with complete hourly day-one readings and eligible day-two forecasts at both target stations. Each target must reduce day-one within-day root mean square error by at least one percent, lower total error on both lead days against both Sturgeon and DSM2 and stay ahead of the issued model when any one publication date is removed. Check both total and within-day errors independently.

Report the number of records and direct wins, median and mean site errors, the last-reading results, and which records could use the geometry. For an independent replay recommendation require at least 20 conductivity stations compared, a lower mean error across them on both days and no conductivity or salinity error increase over five percent on either day. Keep candidates that fail these tests out of operations. A success would still need a different season and a conservative implementation.
