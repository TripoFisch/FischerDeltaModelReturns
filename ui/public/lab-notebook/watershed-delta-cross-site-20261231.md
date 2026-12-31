# Can nearby stations help at Delta locations without a recent local record?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-cross-site-20261231.html) · Delta forecast verification · 2026-12-31 · running

Both numerical branches provide 1,344 quarter-hour predictions at 40 mapped Delta points. Seventeen stations absent from the frozen store were recovered. Accuracy against later measurements remains pending.

## Question

Can the archived Sturgeon currents and a different station’s prior discrepancy improve conductance at other Delta locations? Do these estimates and the two existing models beat holding a reading at those same locations?

## Method

Use the 43 named historical CDEC sites in the archived study with the 35 input stations, three explicitly reserved stations and five Delta check points. Confirm the 00:15 UTC Sturgeon and DSM2 branches carry the same named channels and junction orientation through 14 January 2027 06 UTC. Check published station metadata against each mapped channel. Retain a site for local comparisons only if its named point is no more than 500 m from its mapped waterway in both geometries. Record distance to the assigned station along each line, and flag distances over 500 m from the declared position separately. Never move a sensor to a better-scoring channel.

Use the pre-existing private store snapshot for the 25 sites already represented. The other 18 are the primary separate group and supply no data to the directed or nearest-site methods. Request only the missing event sensor 100 historical rows and station metadata from DWR. Require valid station identity, units, plausible conductance, timestamps, actual receipt by lock, no suspect flags or ambiguous duplicates. Keep actual acquisition times visible. Never backdate a later retrieval to the 00:15 UTC numerical source. This is a separate nominal 06 UTC forecast supplement. Leave the independent 06:20 publication test and all prior locks untouched.

Use exact 15-minute clocks for 336 hours after 06 UTC. Compare the original model channel means with their observed points. For the external correction, supply the average observed minus Sturgeon discrepancy at the donor over 25 complete hours before the 00:15 UTC numerical source. Average within clock hours, require at least 18 hourly pairs, then average those hours equally. The donor set excludes the reserved eight and all 18 missing sites. Never use any target’s own station or channel in this transfer. Keep the original Sturgeon’s own initialization, labeling any known input sites.

Route a donor to a target along connected channels. For each direction use the positive common through-flow at both ends divided by area, averaged across the full preceding 25 hours. Include dry or reversing intervals as zero forward speed. Use channel length and mapped point distances to set travel time. Choose the fastest eligible donor admitting a connected path within 25 hours. Compare with the nearest geographic donor over the same eligible network targets. Use both offsets separately on the target prediction, preserving its temporal variation. Withhold unsupported or implausible estimates, with no substitutions. Local diagnostic applies the station’s own offset separately.

Freeze all vectors, missing records, mapping and dependency hashes before 06 UTC. Keep the first accepted observed vintage and log revisions. Compare each location against unchanged Sturgeon, the archived DSM2-fed field, the last eligible reading available in that station’s pre-lock source and its earlier 25-hour mean. These are paired channel estimates whose inputs may differ. A model must never be declared better at unseen sites merely for producing more predictions.

Report station-level coverage, RMS, signed bias and median absolute error, and matched comparisons by day and by four lead ranges. Use a complete 336-hour elapsed horizon, at least 80 percent of expected hourly groups, and both complete forecasts at identical observation instants. Keep the 18 absent, eight reserved and 17 remaining stations separate. Require at least five eligible primary stations in different channels, a majority of primary wins against unchanged Sturgeon and geography, and lower median station error without a majority loss against persistence or DSM2. Percentage differences within five percent are ties. This is one exploratory issue and cannot suffice for deployment.

## Measured

Coordinates, channel assignment, source acquisition, donor eligibility and travel support, frozen forecast coverage and matched sensor errors per model, lead and location.

## Results

Registered after reviewing archived station contracts, field clocks and the site list in the frozen snapshot. Eighteen of the 43 named channels lacked a series in that snapshot. No target observation had occurred.

The original detached store supplied 25 sites. The DWR event feed supplied 17 more, including both sides of the Clifton Court approach. BDL has no event conductance sensor 100. PPT and CSE lie 1,332 and 585 m from their assigned waterways and were excluded. PCT and GZL are near the channel but far along it from the assigned positions.

Both original branches have 1,344 targets at all 40 eligible points. In the 17 newly observed locations, a 25-hour directed path reached eight. Four of these choose the same donor as geographic proximity. Some additive variants yield invalid concentrations and lose support. This limits the registered comparison.

Initial capture finished at 05:14:19 UTC and the issue was sealed at 05:17:40 UTC. Newly acquired observations cannot be credited to the earlier numerical issue. The first eligible target at 06:15 UTC had not occurred. Six fixtures and an exact rerun passed, with no scores on the initial ledger.

Delta sites with at least one match increased from 15 to 38 of 40. All 22 sites with a separate transfer test had at least one match. That group overlaps the first. No complete station window was available.

## Physics

Tidal flows can bring water from different directions over the day. Correlated source errors can follow a connected route even through reversing channels. A nearby meter across land or behind a different waterway can be misleading. The test compares directed hydrological travel with physical distance alone. A lag inferred from average through-flow represents possible connectivity and is not a parcel trajectory.

## Prediction

The directed route should reduce errors at separate targets more often than proximity alone. A local measurement can be useful diagnostically but must not count as an independent correction. The initialized Sturgeon and original DSM2 branch remain separate controls.

## Decision

Keep the 06 UTC issue sealed, preserve all exclusions and evaluate the first eligible future reports. The apparent new coverage justifies testing a separate acquisition change. It does not justify any solver correction.

## Limitations

CDEC positions and assigned channel distances can differ. Waterway averages differ from sensor readings. Acquisition by the new lock does not certify receipt by the previous source issue. Operational forcing and warmup differ between branches. Earlier measurements can have revisions.

## Reproduction

Use the frozen regional cycle and read-only prior store, with distinct append-only snapshots for missing CDEC stations. The 06:20 publication trial uses its own measurements and receipts.

## Record history

- 2026-12-31 · Registered the three cohorts, donor rules and clocks before acquiring previously missing CDEC observations and before the first eligible future target.
- 2026-12-31 · Locked paired reference and model fields independently from the public-cycle ledger and the earlier pump trial. The scorer recorded no verification readings before the first target.
- 2026-12-31 · Recorded early observation coverage only. Retain all forecasts as originally sealed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-cross-site-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-cross-site-20261231.json)
