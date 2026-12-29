# Does the previous spatial optimizer improve six different river windows?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-transfer-repeat-20261229.html) · Independent river geometry · 2026-12-29 · completed

The locked path method passes the independent spatial gate, with all primary 15 m gain at Ripon.

## Question

The earlier 2020 path fitted at six river sites improved proximity to an already seen 2022 image. Will the same rule transfer to new locations selected before viewing any photographs?

## Method

Call the original local, smoothed and dynamic optimizers unchanged on each new 2020 water mask. Preserve the earlier center rule and comparison thresholds. Score exactly the same relative labels at fixed 10 m spacing in the 2022 imagery. Weight the three rivers equally and show all six windows separately. Use the prior segment construction, hydraulic station offsets, 400 m test neighborhoods, 150 m fitting buffer and 80 m image buffer. Keep the primary and two sensitivity masks without re-selection. Preserve paths and hashes before later image access.

## Measured

Compare identical registered stations and distances. Require improved 2022 support at 5, 15 and 30 m under all three indicator thresholds, lower typical and 90th percentile distances, no river with a loss above 5 percentage points at 15 m, no path crossing itself, no endpoint change and modeled length changes under 10% for each corrected route. Preserve every adverse site, off-axis record and missing comparison. Any geometric pass still needs independent field or transport evidence. Existing data are diagnostic only. The original center-seeking path is locked as the primary candidate. Apply the criteria on the mean of the three river groups, then require the same on all six equally weighted windows. Report repeated Sacramento windows separately. No alternate selection or tie exception.

## Results

At Ripon 141 of 160 labels lie within 15 m of the 2022 primary water indicator compared with 90 before. The other five windows already had every tested label within 15 m.

Across 761 fixed positions, mean window support rose from 92.71% to 98.02%. Equal-river support rose from 85.42% to 96.04%. All three thresholds and geometric checks pass in this independent sample.

## Physics

A coherent path can follow sharp meanders more closely while retaining reasonable length. A wet-looking pixel and a surveyed hydraulic section remain different observations.

## Prediction

The independent image comparison succeeds at one difficult location. It does not establish wider hydraulic skill or remove the earlier study's strict tie.

## Decision

Retain the candidate for further narrow-channel checks. Leave the public map and routing unchanged.

## Limitations

Sturgeon 2.1.3 offline research. Use previously studied 2017–24 USGS field snapshots and predefined new local 2020 and 2022 NAIP subsets via the same official California Department of Fish and Wildlife service. No new continuous flow series, 2025 or protected case. Only the new photographic windows test spatial transfer. The field record is already development evidence. Separate the image alignment, time sensitivity and actual field errors. Publish no raw photographs or individual survey histories. No production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. The derived spatial evidence comes from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and the original and new image subsets. Follow the offline instructions, then run python -B verify_transfer.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-transfer-repeat-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-transfer-repeat-20261229.json)
