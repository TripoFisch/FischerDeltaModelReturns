# Can original laser returns recover real ground under the survey plateau?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-pointcloud-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Original laser measurements reveal almost no repeated bare-earth support on the flattened shelf in this sample.

## Question

Do the public pre-grid laser returns contain measured ground at different elevations where the published Woodland surface is fixed at 3.89 m?

## Method

Inspect the previous registered USGS Woodland one-metre project metadata and point-cloud catalogue. Prefer a public indexed service or small source tiles from the same flight. Check exact projections, vertical units, survey dates and source classification. Do not download a full project. Limit to open metadata and a sparse sample under 40 MB of source transfers. Do not query water measurements or new dates.

Count only documented bare-earth returns on the plateau. Keep water, bridge, ignored ground and non-ground returns separate. Require direct horizontal coverage and multiple returns per cell before interpreting a height. Compare against unflattened neighbouring survey ground as a vertical and registration control. If absent, preserve this negative finding without inferring a bed.

An independent earlier land survey on the same ground can be considered only with explicit datum and scale evidence. Do not classify vegetation or hydrographic surfaces as bathymetry. Do not infer wetting from laser return absence.

## Measured

Report per-class spatial coverage, multiple-hit support and residuals on the plateau versus control ground. Require broad independent returns across at least half the active plateau and control median absolute height error below 0.20 m before considering a separate geometry test.

## Results

Catalogue byte counts did not match the live source. The restricted fallback used three western tiles, with the original and fallback transfer ceilings totaling 38,874,980 bytes. Both horizontal and vertical references were verified in the source headers.

Only 129 of 30,696 registered plateau cells had two or more ground returns in these tiles. The median discrepancy was 3.54 m. On adjacent non-flat ground the 255 supported cells gave 0.605 m median absolute difference, beyond the 0.20 m control.

Water-class returns covered 5,956 plateau cells, with repeats on 5,381. They are unsuitable for estimating bare earth.

## Physics

The classification and the published surface conflict on this sparse flood-affected sample. Elevation differences do not establish channel depth.

## Prediction

No water prediction is made. The tested ground source failed the required coverage and neighbouring control.

## Decision

Reject ground replacement. Keep the unaltered terrain and check when the flight observed water.

## Limitations

Laser returns from the same flight are a source check rather than an independent elevation survey. No assumption that routine lidar measured bottom through water.

The denominator is the full proposed correction area, including inaccessible cells outside the restricted tiles. The returns and elevation product belong to the same project.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:03:13.230856+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-pointcloud-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-pointcloud-20261230.json)
