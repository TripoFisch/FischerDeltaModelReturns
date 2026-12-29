# Separate real marsh turns from lines drawn to network junctions

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-axis-source-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Several extreme turns came from drawing the model network. The source lines and six dated aerial views separate those artifacts from real bends.

## Question

Do the apparent tight turns survive restoring the original DWR centerline and removing schematic endpoint links?

## Method

Compare the published line, the source at full precision, the attached endpoints and the simplified versions. Review dated orthophotos at the suspect locations where available.

## Measured

Endpoint displacement, wet coverage, mapped turn and pressure diagnostics. No calibration.

## Results

The historical 2026 DWR centerline and node files exactly matched their six earlier integrity checks. Running the package drawing algorithm reproduced all 14 published lines. Only 474, 477 and 515 cleared the registered comparison across all five geometric forms.

Channel 511 retains a roughly one-metre attachment at one end. Its vector proxy dropped from 3.725 to 0.300 on the original DWR line. The 2022 photograph shows a continuous broad bend. Near the gates on 512 the value fell from 5.204 to 0.962.

On 522 the original geometry lowered the diagnostic from 7.302 to 1.649. The photograph shows a long channel with a side arm. On 513, reducing 86 original points to 24 display points contributed most of the increase from 4.575 to 6.472.

On 476 the narrow right-angle elbow is visible in the aerial photograph, yet only 74% of the original axis passed the separate ten-metre terrain screen. Near 477 a straighter branch and a winding channel appear side by side. Their separate contribution is unresolved.

## Physics

Schematic junction links can dominate even a continuous measure of momentum change. Where a real branch is visible, junction physics and bending of the main current are separate effects.

## Prediction

No forecasts were scored. The experiment rejects drawing-dependent coefficients as physical measurements.

## Decision

Retain the connected display lines. Use original source coordinates to investigate surveyed interior bends and investigate the parallel reach separately. Do not change routing or resistance from the photograph alone.

## Limitations

A mapped centerline and historical photographs cannot establish the current distribution of discharge or resistance.

## Reproduction

Follow axis-source.md. The fixed model grid, terrain, and dated NAIP views have explicit identifiers and hashes. Only the original six DWR member hashes authorize the geometry comparison.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Verified the original DWR centerlines and all 14 drawing operations, then reviewed six targeted 2022 orthophotos.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-axis-source-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-axis-source-20261229.json)
