# Does the satellite pixel footprint explain the New Hope shoreline errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-partition-pixels-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Sampling the same water surface through Landsat pixel footprints reduced 6 April errors from 103 to 88. The method missed five more cells on 22 April.

## Question

Can resampling the fixed hydraulic surface onto actual Landsat pixels explain part of the 6 April mismatch?

## Method

Use only the same three open March and April Landsat dates, fixed alternating tile fits and unchanged fine common surface, volumes, terrain mask and 2.1.4 coordinates. At each 30 m Landsat pixel, test first its centre on the survey and separately a majority vote over active terrain sample centres within that pixel. Require a supported centre and at least half of terrain samples on modeled ground. Retain the ordinary whole-cell result where any clear pixel lacks both kinds of support. Report the common supported subset separately.

Compare against the same measured cell labels using the actual cloud exclusions and strict majority, plus the earlier stricter observed label stress. Separate the cloud effect by repeating the resampling with all pixels for model labels only. Never treat an obscured pixel as observed dry land.

## Measured

Reproduce all measured cell labels, masks and original errors before scoring. Record both spatial halves, unsupported cases, missed and excess marks, gains and losses on 21 March, 6 April and 22 April. Require fewer primary errors on intermediate 6 April in both directions with no pooled losses at either endpoint or under the earlier 90 percent sensitivity. Hold volume constant and make no hydraulic or map change. No forecast or protected period.

## Results

Of 2,776 usable cells on 6 April, 2,699 had full common support. Both alternatives retained the previous result in the other 77. For the supported subset alone the footprint method reduced errors from 82 to 67.

The two spatial tests improved from 49 errors to 38 and from 54 to 50. In total the footprint method fixed 21 marks and spoiled six. Excess water marks fell from 55 to 41 and missed wet cells from 48 to 47. Sampling just the pixel centre produced 96 errors.

On 21 March the footprint test reduced errors from 80 to 77. On 22 April they rose from 150 to 155. With the stricter observed water label the 6 April count rose from 180 to 184.

Removing the clear-pixel restriction on model samples alone left the 6 April footprint result at 67 errors on the common subset. The main difference came from spatial support. All three measured label arrays matched the earlier study.

## Physics

A terrain cell, a sensor footprint and a point can fall on different sides of the same shoreline. Sampling changes apparent agreement without changing any water volume.

## Prediction

Historical reconstruction only. The 6 April comparison uses a later image. No forecast score or operating result.

## Decision

Preserve the pixel sensitivity in the research record. Both alternatives missed the acceptance rules. Keep the existing benchmark and all hydraulic settings.

## Limitations

The survey sample vote approximates a 30 m image pixel. It cannot reproduce optical response, vegetation or sensor classification. The stricter stress changes the observed threshold alone. The images have been used before.

Only the previously opened event was used. The comparison covers the published 2.1.4 ground cells. It does not establish historical discharge or a whole-district water budget.

## Reproduction

Run pixels.py offline twice with the earlier event cache. The second pass must reproduce the report exactly, including its source and control hashes. Inspect fallback cells and the comparisons using all model pixels.

The replay guide documents the shared controls, sources and limitations. The first two experiments have a separate offline verification receipt.

## Record history

- 2026-12-30 · Registered after the basin and canal tests. No new resampling outcomes examined.
- 2026-12-30 · Completed and checked the historical comparisons on the research guest. No settings promoted.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-partition-pixels-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-partition-pixels-20261230.json)
