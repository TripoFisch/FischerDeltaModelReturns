# Do mapped levees and visible controls bound the Woodland floodway?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-topography-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A mapped canal crosses the window but the elevation survey removes most relief at the surface.

## Question

Can independent agency structures constrain the bank calculation at Woodland without treating an arbitrary rectangle as the active ground?

## Method

Check public Yolo County flood-control metadata and the National Levee Database in the same small Woodland window. Query geometry of levee, bridge or station data only, with survey height and datum where clearly identified. Do not record operations or personal attributes. Compare with the prior USGS water and line work. Contemporary infrastructure cannot establish historical operation.

Use the earlier hydro-flattened one-metre terrain on the 66 by 100 Landsat footprint. Compare cell-centre, area and narrow-path elevations. Group into 10 m squares and use the median as primary ground. Compare connected heights from the Tule Canal line, mapped water polygons and a broader set including secondary canals. Treat confirmed levees as barriers across extra storage. The station only supplies a level. A narrow bridge opening needs supporting ground or mapped evidence.

Report mapped contact, isolated regions, effective storage and control heights. Confirm no duplicated overlap, leakage through a tested barrier or loss of supported area from grid alignment. A comparison of locations cannot establish volume.

## Measured

Public sources and terrain hashes, station locations, stage uncertainty, pixel counts, pass area and plausible height range. Require at least one continuous mapped or independently measured low channel to carry an extension into the next step. No excavated or tuned channel.

## Results

The 3.0 by 1.98 km area contains 59,400 ten-metre samples. Of those, 30,696 share an elevation of 3.89 m at centimetre precision. The canal touches 231 samples and the two levee layers together mask 849.

The connected area jumps from zero at 3.89 m to about 3.07 square kilometres at 4.0 m. At 7 m it is still about 3.10 square kilometres. No mapped bridge point supplied an opening.

## Physics

Using the lowest continuous route respects the levee mask, but a flat water surface substituted for terrain activates almost the whole floodway at once.

## Prediction

This is a structural test of plausible placement only. Water and storage at specific image times are tested separately.

## Decision

Proceed with the unchanged geometry as a control, retaining the explicit terrain warning.

## Limitations

The levee system may have changed since the survey. Observation of a map crossing cannot justify a new hydraulic opening or a historical operation.

No consistent vertical reference for the crown attributes was established. The modern map cannot establish structure operation in earlier seasons.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:48:05.095328+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-topography-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-topography-20261230.json)
