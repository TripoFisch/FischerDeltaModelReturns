# Can imaging radar check the flood when clouds hide the surface?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-radar-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The original radar archive lacked enough independent paired dates on a common track.

## Question

Are there independent active microwave observations of the same modeled reaches and overpasses at comparable stage?

## Method

Use the earlier Sentinel-1 RTC catalogue and previously acquired approved station brackets only for the open 2017, 2019 and 2023 development periods. No requests for a new gauge or date. Preserve any prior overpass already used. Before reading radar labels, match the selected new Sentinel-2 times to radar by absolute separation of at most 24 hours and observed stage difference at most 0.10 m. Report possible pairs out to 48 hours separately with the same level tolerance.

Require identical direction of pass and relative orbit for transfer. Compare counts by track and flow group. Only acquire new public image windows if at least two earlier similar-stage pairs and two unused later pairs on one track are present. Reject acquisition if the matched source dates or frequency do not support this. Do not seek missing data from a provider previously returning a quota response.

## Measured

Retain acquisition times, differences, missing station flags, already used inputs and reasons. If qualified, register a separately specified radar method before opening any eligible radar pixels.

## Results

Within one day and the registered stage tolerance, track 35 offered one earlier and two later matches. Track 42 offered none earlier and one later. Neither supplied two in each group.

A two-day tolerance produced four earlier and two later matches for track 35. That change would relax the registered timing requirement.

## Physics

Equal station readings on separate days need not represent the same flooded compartments. Orbit and incidence differences may also change the interpretation of backscatter.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Do not score or acquire a replacement radar series from this comparison. Preserve the timing failure and require an independently registered pair set.

## Limitations

Radar can respond to roughness, winds, emergent vegetation or shadow. A pair within a day is not simultaneous evidence. Some potentially useful cases may be absent from the approved station archive.

The search uses the existing radar receipts. It does not establish the absence of additional public radar observations elsewhere.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:14:22.004020+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-radar-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-radar-20261230.json)
