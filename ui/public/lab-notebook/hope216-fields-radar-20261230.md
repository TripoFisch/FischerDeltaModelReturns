# Did active radar see a water-like contrast across the fixed February boundary?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-radar-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Four nearby radar passes gave inconsistent signs on the opposing fields. None fell within a day of the optical edge.

## Question

Can a separate instrument distinguish standing water from an optical vegetation or dark-soil artifact when stage is below the mapped shelf?

## Method

Work only in the already open 2023 Woodland January through May window. Use the earlier public Sentinel-1 terrain-corrected inventory and clean California station history. Check every track with paired polarization. Select the closest pass on either side by orbit before seeing backscatter, at most seven days and within 0.12 m of the February optical level. Require coverage of the original projection and compatible pixel size. Report a stricter 24-hour result explicitly and do not count this as the previous radar validation.

Use same-track earlier or later controls within this open season, one flooded case above 5.5 m and one low case below 3.0 m where possible. Select by timing alone. Compare vertical co- and cross-polarized returned power in 10 to 100 m strips north and south. Reject missing cells. Use robust median paired difference in decibels. Test 5 m shifts and parallel lines translated by 40 to 500 m. Require a contrast below minus 3 decibels on the optically wet side in both polarizations, in at least two passes with a paired opposite bank, consistent at 30 and 100 m. Check whether controls already have the same difference.

## Measured

Require clean bracketing levels within 30 minutes, at least 80 percent paired support at 30 and 100 m, two distinct acquisition days and at least one on either side. Report failures and no-support tracks. Keep near time and near level distinct.

## Results

Radar passed 52.9 to 102.9 hours from the reference image. Four passes on 11, 16 and 18 February fell within 0.12 m of the reference gauge level. Eight more supplied high and low controls on the same tracks.

At 30 m the two radar responses on track 42 were 1.82 and 0.91 dB lower on the optically wet side. On track 137 they were 2.71 and 3.14 dB higher. No pair of passes gave the registered three-decibel decrease under both tests at both distances.

## Physics

The extra sensor does not establish an uninterrupted pool of open water. Vegetation, viewing direction and elapsed time can change these radar returns.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the optical result separate from observed water depth. Retain the earlier one-day radar requirement.

## Limitations

Radar over a flooded crop can return more or less power than dry canopy. Temporal differences undermine direct sensor validation. This separate diagnostic does not relax the original 24-hour transfer threshold.

The nearest pass misses the optical date by more than two days. An apparent conflict could represent real change between acquisitions.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:39:50.978429+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-radar-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-radar-20261230.json)
