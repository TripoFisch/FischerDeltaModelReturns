# Which additional survey sites can support a 14-day velocity test?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-scope-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

All eight additional Bay instruments and six elsewhere yielded usable 14-day checks. We saved every prediction before retrieving the next two weeks of readings.

## Question

How many independent instruments have enough information to try a late-December research method on historical tides?

## Method

Use the prior inventory rules at untested stations. Record and hash available histories and metadata separately. Fit and store every forecast and diagnostic view, require a primary view before requesting later observations, and reject timing or coverage failures. Record the bytes used to score and whether any instrument failed after issue. Exclude any training case without the primary view, even if a different orientation has support.

## Measured

Require no previously scored station, a saved pre-target digest and full verification of archive checksums and numerical prediction arrays. Report selection losses, missing reference launches and shared campaign dates. Require at least two usable deployments in each group to compare.

## Results

The inventory considered 32 deployments. Six were too short, nine failed orientation or cadence checks, two had too short a usable span and one lacked metadata. No CLR22 site passed. The 14 qualifying instruments all supplied a primary history and a verification period.

San Francisco Bay supplied 26,876 profiles. Puget Sound, Casco Bay and New York Harbor supplied 20,150. Of 47,040 expected records, 14 were unavailable. Each location had a scheduled reading to use for holding. Redwood Creek lacked enough bins for the narrower view.

An independent copy of the prediction checksum list matched at 20:34:58 UTC on December 29. The first later-week receipt was at 20:35:10 UTC. We retained 110 request records with byte counts and digests. The separate 14-day evidence uses five survey campaigns.

A separate offline repeat regenerated all 970 arrays across 69 forecast files. Their digests and the prelaunch seal matched exactly. We also rechecked the original 110 downloads against their recorded byte lengths and checksums.

## Physics

The additional sites include harbor reaches, bridge crossings, entrances and tidal channels. The equipment and survey schedule limit which waterways we can study.

## Prediction

The inventory and separation of training and verification passed. Several instruments saw the same tides. There are fewer independent conditions than instruments.

## Decision

Use these 14 deployments for the previously specified comparisons. Treat later design work on these records as development.

## Limitations

Use the NOAA CO-OPS historical current survey catalogue already archived by projected-tide. Exclude all stations used in the 39-deployment comparison and every station with earlier profiles in current-transfer, projected-tide, turn-transfer and paired-survey. Select in ascending ID order. Check up to eight sufficiently long deployments each for SFB12, SFB13, PUG17, CLR22, CAB14 and NYH19, seeking four eligible per Bay campaign and two per other campaign. Apply the 43-day catalogue, 42-day data, six-minute cadence, upward-looking direction, flood-axis and 6–60 quality-bin tests in paired-survey. Use only the 28-day history before each launch and known tidal clocks. Require 80% of both the first 21 and the final seven training days for each view, and 80% of the verification period. Skip unsupported cases. Freeze predictions for all 20,160 future minutes and copy the seal digest off the compute host before requesting the two target weeks. Use the actual minute of each observation. Preserve gaps, exclusions and revised archival status. Survey dates can overlap earlier campaigns. These are new instrument locations within this comparison and retrospective launches. Operational receipt delays are unknown. No measured velocity result establishes flow across the entire channel, fishing success, a salinity forecast or a head-to-head with DSM2. Leave earlier USGS and laboratory reservations closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-scope-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-scope-20261229.json)
