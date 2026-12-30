# Can a finer sensor resolve the low channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-protocol-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The Woodland site has enough ten-metre views to compare earlier and later winters. Some candidate dates had already been studied with Landsat.

## Question

Do narrower optical measurements identify a real wet channel where the 30 m map often showed a completely dry bypass?

## Method

Use only the open January through May Woodland development windows, 2017 to 2019 for exploration and 2020 to 2023 for later transfer. Keep all imagery from later dates closed until the methods and pose are fixed. Earlier Landsat and field findings are known. On the later new sensor, exclude exact Landsat comparison dates in the primary transfer and report temporal dependence separately. No federal API calls, credentials, protected event or operational data.

Check the Microsoft Planetary Computer public Sentinel-2 surface-reflectance catalogue at the station for complete source coverage of the local grid. Keep only compatible coordinates, processing metadata and sensor support. Use acquisition time and declared scene cloud metadata to bound the requests. Use only public event-mode California YBY stage and operator flow at the overpass. Keep imagery and observed weather out of the station calculation. Reserve any missing input as unsupported.

Select cases without looking at water labels. Require earlier and later periods, same-reach evidence and an explicit test governing the candidate. For broad flood occurrence and moderate flow report counts separately and refrain from a transfer claim if fewer than two moderate or two broad dates are available. Use the previous 10 m mapped passage with explicit hydraulic-domain and spatial uncertainty tests. Keep nominal channel position with no manual shifts to fit the targets.

## Measured

Verify source identity, grid compatibility, radiometric convention, inventory and actual support before testing a model. Retain every exclusion. Report both false wet divided by observed dry and missed wet divided by observed wet, plus water intersection over union, precision and total disagreement on common support. Preserve the original controls and dates.

A new sensor on historical dates supplies independent spatial evidence but does not evaluate an issued forecast. No correction to actual bed elevation, release or forecast acceptance is authorized by this study.

## Results

The public surface-reflectance catalogue supplied 215 entries and 182 distinct acquisition dates, including revisions on the same pass.

The registered frame is within tile 10SFH on relative orbit 113. Earlier fitting used 2017 to 2019. The later comparison excluded eight dates already used for Landsat.

## Physics

The repeat orbit and projected grid let us test the same reach on different dates with common pixel locations.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep this image cohort for the predeclared transfer test and preserve all exclusions. Do not infer a channel width from the catalogue alone.

## Limitations

The water sensor can be obscured by vegetation, shadow, wet soil or sediment. A same-day stage is a supplied measurement. Gauge footprints are uncertain where roads, embankments and unobserved water controls intervene.

An independent instrument can still sample a storm seen by earlier studies. The later dates are open development data, separate from protected forecast comparisons.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:58:10.283983+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-protocol-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-protocol-20261230.json)
