# How does Sturgeon compare with the same issued NOAA current field?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-issued-current-pair-20261231.html) · Forecast verification · 2026-12-31 · running

Freeze both original numerical fields and three instrument interpretations before the next readings arrive.

## Question

Can a uniform pressure correction improve the two northern readings while preserving the delivered Sturgeon water transport?

## Method

Take the actual San Francisco Bay 04:45 UTC December 31 public issue published at 06:37:35 UTC and the NOAA SFBOFS 03:00 UTC forecast cache already on the runner before publication. Require unchanged source file times preceding delivery, exact geometry identity, the Sturgeon issue receipt, the correct native end and identical water level at every sampled node within file precision. Use the archived native depth mean before corrections as the NOAA reference. It is a remapped version of NOAA, not the agency’s official station product. Reject missing or ambiguous files. Never substitute a later nowcast.

Lock all still-future matched hours from 09:00 UTC on December 31 through 03:00 UTC on January 2, with the entire lock complete before 08:30 UTC. Use the same node, deployment, temperature-independent profile, range and meter metadata as bay-current-layers. Include depth-mean and normalized 1 mm log sampling of both issued velocities. Only one primary candidate is permitted. Add the released velocity difference uniformly to the logarithmic NOAA velocity, leaving its depth-integrated correction unchanged. Use the same water-level anomaly at all instruments, with the trailing 24 hours supplied by the issued Bay field. Keep every prediction and input checksum private except the receipt. No observations may enter the prediction step.

Compare with actual NOAA current-meter east and north components at each exact hourly clock and default bin, on the same support, using the earlier current-meter decoding and checks. Report signed component biases and vector RMS in cm/s. Retain the three vertical deployments as depth tests separately from the lateral instrument at Martinez. At least 24 shared hours per deployment and complete coverage to the final source time are required to judge the candidate. Record missing support. Require lower default-bin RMS than the log control at both northern meters, no Oakland loss above 5 percent and show the gaps to the matched NOAA reference. This is one prospective comparison only. Do not promote from this trial.

## Measured

Forecast hours supported, actual measurement pairs, vector RMS and signed component biases at each meter.

## Results

The numerical cache held all 48 original NOAA hours. The forecast and station geometry were sealed at 07:43:15 UTC before the first measurement target. Four meters share 43 future hourly targets from 09 UTC December 31 to 03 UTC January 2. All 172 forecasts and both comparisons are covered by one digest.

The coastal cut retained 8,170 of 8,429 nodes. Every retained coordinate mapped unambiguously, every triangle existed in the source, and all four meter locations and depths matched the earlier issue. The largest finite water-level difference was 0.000021 m or smaller, consistent with field encoding.

All four synthetic meter tests passed at even and odd hours. Before measurements were due the verifier returned zero pairs at all sites. The historical NOAA benchmark does not count as a prospective outcome.

The December 31 check returned station descriptions at all four current meters but no eligible profiles. Keep those gaps open for later observations.

## Physics

The additional velocity is depth-independent and retains the issued depth mean. The source comparison uses the corresponding uncorrected depth-averaged velocity on the same mesh nodes. Both are sampled at the same height with the original station geometry.

## Prediction

All measured results are pending. A 43-hour common window cannot establish 14-day performance.

## Decision

Keep the locked comparison unchanged and score only the original hourly targets. Wait for measured coverage on all four meters.

## Limitations

A corrected, remapped field is not a fully independent simulation. All versions use NOAA for initial Bay conditions.

Only the directly supported hours can be compared. No claim beyond the NOAA window.

## Reproduction

Use the bay-current-layers Python environment and the private numerical input folders identified by the receipt. The header must match the actual publication token and receipt, index, original model output and unchanged pre-release source files. The coastal cut is recovered by coordinates and triangle identity. lock.py PRIVATE_ROOT NEW_FOLDER refuses a late or duplicate seal.

Run smoke.py LAYERS_CACHE LOCKED_FOLDER for the synthetic test. Supply PORTS deployment metadata and dated metric current measurements for the original locations in the earlier flowpack format. Run verify.py LOCKED_FOLDER METER_FOLDER NEW_RESULT. As before, an exact hour takes priority and a symmetric pair three minutes either side can estimate the same time. Never accept a single off-clock reading.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · The initial collector failed on compressed receipt metadata and then on moving a directory made read-only too early. The geometry transfer initially rejected the distinct file types. Correcting the loader and allowing the two named mesh files preserved all original bytes. A missing isolated test import was fixed. No verification readings entered the forecast.
- 2026-12-31 · Recorded early observation coverage only. Retain all forecasts as originally sealed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-issued-current-pair-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-issued-current-pair-20261231.json)
