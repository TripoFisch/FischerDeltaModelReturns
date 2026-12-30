# Do date and processing changes move the apparent water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-radiometry-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Cloud and version checks exclude genuine information gaps. Clock alternatives preserved flow classes but changed estimated discharge.

## Question

Which Sentinel-2 products can support physical reflectance and the same measurement time?

## Method

Check the public level 2A product metadata on one archived acquisition of each processing revision, and again on every selected product before using its image. Require a quantification factor of 10,000. Accept the documented common additive adjustment only when green, near infrared and shortwave infrared all have it. Earlier baselines below version four can use multiplicative scaling. Set aside later examples without explicit offsets. Show the exact effect of a common adjustment on the sign of a green-to-infrared contrast.

Determine the tile sensing time from granule metadata. Compare the catalogue start time and the fixed UTC minus eight versus seasonal Pacific clocks. Keep the chosen stage matched to the tile only, including the recorded rejection of unbracketed input. Check station units, blank flags and interpolation bounds. Do not draw an inference from a switched discharge group when the two clocks agree on stage.

Read only a small cloud-optimized window around the established study grid. Check spectral resolution, scene alignment, CRS, no-data handling and the effect of the 10 m grid phase. Preserve the 20 m water-class and shortwave-infrared labels as coarse labels, even if copied to smaller analysis cells. Do not interpolate reflectance across a boundary without identifying it.

## Measured

Report source coverage, omitted revisions, clock sensitivity and any inconsistent scale or adjustment. Invalidate any selected record whose individual spectral convention differs from its processing-version example. Record source digests and clear support.

## Results

Five documented processing examples passed 14,400 contrast checks each. The ambiguous 04.00 example was excluded. Later checked products use a common offset of minus 1,000 before division by 10,000.

Among the 31 selected dates the recorded tile times ranged from 4.566 seconds before to 877.428 seconds after the catalogue start. Choosing the catalogue clock moved the interpolated level by at most 6.72 mm.

Seasonal time in place of fixed Pacific standard time moved stage by up to 3.66 cm and computed flow by 27.69 cubic metres per second. None of the 31 flow classes changed.

## Physics

A common offset cancels in a comparison of two spectral bands. It can still change which samples meet physical reflectance limits. Local sensor time matters on a steep hydrograph.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep tile time, the fixed station clock and the ambiguity exclusions. Preserve both clock alternatives for review.

## Limitations

A product convention cannot establish true water content. The reported time is for a granule, not the exact scan time of each pixel. Paired optical labels share atmospheric corrections.

One processing example per version is a control on calibration convention. It does not detect every local atmospheric or cloud error.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:02:36.743192+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-radiometry-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-radiometry-20261230.json)
