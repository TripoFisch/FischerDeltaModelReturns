# Where does the shared flow miss originate between Freeport and the Delta Cross Channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-balance-20261231.html) · Forecast scoring · 2026-12-31 · completed

The largest shared miss at Sutter and Steamboat came with far too much modeled water at Freeport during the second week of the November 19 replay. Most of that excess continued down the main river. No single explanation dominated on every start and timescale.

## Question

Can the November error shared by Sutter and Steamboat be traced to upstream supply, flow continuing down the main river or the intervening water account?

## Method

Track inlet and outlet rates, external sources, floodplain contacts and water volume across two consecutive Sacramento River sections. Check both the repeated historical archive and Sturgeon's operated gate topology. Confirm the original flow at every included observation point before inspecting errors.

Compare Sturgeon, the matched DSM2 archive, an earlier paired development case and the linked wetland case on all six open starts. Check the two slough rates on the same timestamps as Freeport and the main stem above the Delta Cross Channel. Repeat requiring water levels at both sloughs.

Separate the signed error in the sum of both branch rates into incoming flow error, the negative of continuing flow error and the remaining apparent balance. Test raw rates, completed 25-hour means and two tide fits. Keep the weekly and leave-one-start-out comparisons.

## Measured

Signed flow contributions and RMS error in m³/s, coverage of each river section, absolute volume and node residuals relative to gross flow, and individual projections onto the combined error.

## Results

All 24 accounts passed. At most 0.00694% of gross transported water was unaccounted for using stored volumes and 0.00080% using the reconstructed sections. No water crossed the extra West of Snodgrass floodplain contact in these cases.

Four launches supplied enough upstream coverage. The two later qualifying dates contributed 2,539 common quarter hours. Errors in the sum of the two slough flows were 72.54 m³/s for Sturgeon, 72.56 for matched DSM2, 66.92 for the paired development case and 68.14 for the linked case at Reclamation coordinates.

On October 3, the linked case's mean combined error was −5.42 m³/s. On November 19, it was +54.06. The latter comprised +145.89 at Freeport, −74.65 from the extra flow continuing down the main stem and −17.18 from the apparent balance term.

On the first week of that November replay, Freeport averaged 10.61 m³/s too low. During the second week it averaged 292.32 too high, with the two sloughs together 113.84 too high. The 25-hour averages and tide fits did not identify the same source on every supported date.

The independent downstream section had sufficient measurements on August 19 and October 18. Neither October 3 nor November 19 had enough simultaneous measurements to close both observational sections.

## Physics

A large upstream error can be partly canceled by what continues down the river beyond the forks. The station balance includes lateral flow, tidal storage, uncertain instrument support and timing. It cannot be treated as a direct measurement of an individual diversion.

## Prediction

A shift of flow between the sloughs alone cannot remove the excess in their sum. The November second week points to a larger supply problem. Its magnitude cannot be generalized to the October launch or every tidal constituent.

## Decision

Keep the current solver and audit the upstream forcing separately from the gate. No source correction or flow split is justified by these six launches.

## Limitations

Only two later launches supported the four-station budget. Forecast dates and clocks were already examined in earlier diagnostics. Historical boundaries and operations make these development cases.

The operated-network diagnostic first stopped at the static gate lookup. After checking the actual device and the extra bank contact, an independent dry-contact replay reproduced all six original Sturgeon receipts exactly.

## Reproduction

Use audit_river.py, grade_river.py and verify_river.py in the order described in reproduction.md. Preserve the original six projected histories and the matching archive.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the current solver and audit the upstream forcing separately from the gate. No source correction or flow split is justified by these six launches.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-balance-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-balance-20261231.json)
