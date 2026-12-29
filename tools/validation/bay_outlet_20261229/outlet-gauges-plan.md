# How closely do the two Delta outflow accounts track a four-gauge sum?

Flow at Freeport alone was a poor substitute. The DTO estimate also disagreed with revised Dayflow. Compare both on matched days to a separately filtered sum of four USGS acoustic discharge records.

## Design

Use Sacramento River at Rio Vista 11455420, Threemile Slough near Rio Vista 11337080, San Joaquin River at Jersey Point 11337190 and Dutch Slough below Jersey Island Road 11313433. Add all four with the signs reported by USGS, following the four-station calculation documented in the February 2022 State Water Board report. Confirm verified identifiers, units, UTC quarter-hour alignment, status and matching data hashes. Retain signed reverse flows. Primary input is every approved finite discharge, excluding conflicting duplicates and recording all flags. Repeat excluding any qualifier. Actual Godin-filtered agency releases may differ. No inference of provider mistakes from individual comparisons.

Reconstruct a low-pass exchange estimate with complete 15-minute data using successive equal 24, 24 and 25 hour averages. Apply the exact centred equivalent convolution, preserving the half-sample shift and averaging the resulting quarter-hour estimates per day. Repeat on fixed standard and civil Pacific days. Require all four gauges at every input instant, no interpolation. Also compare an unfiltered daily mean on the same complete dates. Record gaps and how much time after a reporting day the centred estimate requires. Treat the centred filter as an evaluation target only. Check preservation of constants, an impulse and suppression of solar and lunar periods before the field comparison.

Compare both the historical Dayflow and CDEC DTO values on aligned reporting days. Include previous and next DTO labels as sensitivity only with common support. No retiming by fit. Score signed and absolute mean difference, RMS, sign disagreement, relative mean absolute difference, paired wins and loss sizes. Preserve low and high quartiles of the filtered exchange. Compare seven-day and fourteen-day complete rolling averages and nonoverlapping subsets. Keep signed, all-day results and count unavailable panels. Use no revised transfer as a real-time forecast.

## Evidence and decision

No averaging-series interchange unless both clocks and both qualifier policies independently supply at least 60 complete daily pairs, with under ten percent discrepancy relative to mean absolute measured exchange and no wrong directions overall and in both flow quartiles. Report any lower-support cases as exploratory. Preserve the three-calendar accounting failure independently.

## Calendar and protection

Independent diagnostic on pre-existing data only. Use 1 January 2024 through 16 September 2024 UTC exclusively and only the six authorized 2024 receipts for each specific site 11455420, 11337080, 11337190 and 11313433 in the existing reach archive. The CDEC DTO and Dayflow files have already been acquired for the preceding water-account studies. No additional meter requests. No 2022, 2023, 2025, C97 or other held-out observations from the reach archive. Load no other discharge files and preserve the donors. Run only on the designated compute guest. Previously studied periods are retrospective development data. No deployed or public scorecard change.

## Limits

Each meter infers section discharge from measured velocity and a rating. The sum includes tidal storage and effects omitted by the water accounts. Derived values are a four-gauge proxy and cannot independently validate their own contributing meters. No claim of official NDO reproduction or exact uncertainty.
