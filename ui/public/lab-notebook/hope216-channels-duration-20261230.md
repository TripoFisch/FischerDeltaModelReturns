# Did measured water rise onto the shelf between the satellite passes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-duration-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The large February and May 2023 misses followed recent high water, but some earlier missed surfaces had no measured overbank opportunity in four weeks.

## Question

Can missing visible water sit on ground recently overtopped by the river, or did a separate source have to act?

## Method

Collect public YBY stage only in the already open January to May 2017 to 2023 development periods. For each of the same 26 overpasses inspect up to 28 preceding days inclusive. Truncate January at January 1 and identify truncation. Require clean readings with a maximum three-hour gap and at least 95 percent full hourly support. Discard later readings. Keep the exact published instantaneous bracket as a separate check.

Use the prior 3.89 m shelf as fixed threshold, with 0.12 m and 0.50 m perturbations. Record peak level, duration and time since last exceedance. Evaluate 7, 14 and 28 day peak-only ceilings on water missed by the nominal contact method. Separate earlier and later dates and indicate cases where the river could not have directly supplied high water within each window.

## Measured

Use the same footprint, two independent infrared labels and unsupported-date counts. Synthetic checks cover timing gaps, receding water, time limits and duplicate observations. Preserve source checksums without raw data.

## Results

The state archive supplied 51,885 clean stage readings in 23 bounded requests. At 28 days, 11 earlier and 10 later dates passed both time coverage and gap limits. Unsupported windows were omitted from this calculation.

Of 18,496 later near infrared misses with complete weekly observations, 10,496 followed a week without readings above the 3.89 m shelf. Lengthening the window to 14 days left just 594 such misses on the same supported sample.

The last level above 3.89 m was 310.8 hours before the 13 February 2023 image and 289.8 hours before 24 May 2023. In contrast 15 May 2018 followed 28 days with a maximum of only 3.12 m and had 1,440 misses.

## Physics

Floodplain storage could retain water after a peak has passed the gauge. The gauge history alone cannot establish whether a particular surface filled or drained through a connected channel.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Test bounded storage separately from current river level. Require independent drainage evidence rather than assuming every low-stage field to be a flood remnant.

## Limitations

Past stage is an availability test. The measured shelf may have been hydroflattened and backwater or rainfall could bypass the gauge. Full support is essential to exclude earlier floods.

The 3.89 m reference is a feature of the elevation grid. Real entry sills may differ. The alternative infrared band shares timing and atmosphere with the primary indicator. Short unobserved peaks cannot be excluded.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:24:17.585175+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-duration-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-duration-20261230.json)
