# Does the apparent bank improvement survive removing the measured area?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-areatransfer-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Using predicted area kept a width gain on three aligned pairs but increased error across the ten earlier surveys. The two intermediate flows were especially difficult.

## Question

Can a terrain-bounded section help estimate width using only a supplied total discharge?

## Method

Use the same fixed shoulders and controls. Supply predicted area from all three previously tested channel shapes, keeping the survey location separate from the geometry outcome. Compare direct predicted widths and terrain reconstructions.

## Measured

Report error by earlier, lower, intermediate, higher and aligned surveys. Include nominal gauge and survey offsets, angle sensitivity and failures to remain within the bracketing banks.

## Results

At the three later pairs, smooth-bed area with a shoulder-bounded cut reduced width error from 345 to 140 m. Sparse-bed error fell from 339 to 120 m. The rectangular case went from 724 to 150 m.

At the ten earlier surveys, smooth-bed error instead rose from 183 to 248 m. Sparse-bed error rose from 142 to 257 m. The rectangular estimate improved from 265 to 249 m.

For the two intermediate flows the sparse estimate went from 47 to 649 m. At the four earlier low flows each bounded cut missed by about 6 m. All of these are conditional on supplied discharge.

## Physics

A flat cross section can turn a small area difference into a large jump in width. Lateral control alone cannot reconstruct how much of the floodplain first activates.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Do not promote the bank-based width forecast. Preserve the directly observed-area result and the failed transfer test separately.

## Limitations

A provisional narrow cut represents an earlier effective width, not a surveyed channel alignment. Both the area and the bank representation influence the output.

The three aligned cases and two intermediate observations are insufficient to choose geometry. The old flood fits extrapolate into a shallow regime in which they failed stage checks.

## Reproduction

Use the offline steps in tools/validation/delta_flood_transects_20261230/README.md. The replay requires the previously checked Woodland field, terrain and map caches. Eight numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered after the shoulder test improved results on known area. No predicted-area width transfer had been evaluated.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All eight result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-areatransfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-areatransfer-20261230.json)
