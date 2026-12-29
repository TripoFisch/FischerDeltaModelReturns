# A hindcast must stop at its survey time

The current channel fit filters by the lower end of a ten-year history. Its store callback can return observations from after the requested date. The historical publisher's shape wrapper calls the shared fit without passing a historical upper limit. A non-USGS same-place fallback can request the older available history as well.

## Isolated evidence

With identical synthetic discharges and older surveyed sections, the fitted area at 10 cubic metres per second was 7.096 square metres. Adding later visits with doubled area changed both original call paths to 10.036 square metres even though the historical reference was fixed. Restricting the rows before fitting restored 7.096. This tests event time. It cannot remove a later revision of a genuinely earlier reading.

After fixing the two choices and hashing all validation outputs, sv_risk.py compared an isolated January 2023 origin with either the 2017–22 prefix or the entire 2017–24 record. At each originally active directly fitted station, it evaluated both shapes at the three training flow quartiles. The median absolute area change was 1.99 percent. Cache Creek at Rumsey had the largest area shift at 50.84 percent. The largest depth change was 26.01 percent near La Grange. Source identities did not change in this bounded experiment. These are geometric differences under an intentionally contaminated input, excluded from the score comparisons.

## Two candidate remedies

The wrapper-only patch filters the rows at or before the requested historical time and uses the same origin for the ten-year lookback. The alternative passes that time to the shared fit and applies the upper bound whenever a clock is supplied there. The latter changes a broader set of calls. Both preserve the ordinary unclocked live path. These are review diffs with no deployment. Inspect the generated cutoff-wrapper.patch.txt and cutoff-fields.patch.txt alongside sv_patch.py.

Run the stock and both candidate checks on private temporary copies. The temporary metadata must identify the same 2.1.3 source. An initial attempt using unrelated installed package metadata reported a stale 1.2.0 version and failed a release assertion. Building the actual source copies offline preserved that release check. The final runs passed all 13 existing validations per build plus ten synthetic checks for each candidate. The expected checks include a measurement exactly at the cutoff, one second after, the lower history boundary, an older fallback, a neighbor and the uniform reach.

The direct validation callers in tools/validation/hefs_sacramento, river_budget and river_operations already filter survey history for their hindcast uses. Do not infer their results used later visits from the generic publisher example. Current calibration products and retrospective source revisions have their own chronology. Neither patch repairs these by itself. No live runner state or historical production stores were inspected.
