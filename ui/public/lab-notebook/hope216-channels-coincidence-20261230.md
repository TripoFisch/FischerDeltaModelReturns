# Can any surveyed channel be seen at nearly the same time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-coincidence-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

No coincident channel survey was clear enough at its registered location to validate a width against the imagery.

## Question

Can the observed field width and mapped channel width be tested at a matched stage and acquisition time?

## Method

Use the previously opened Woodland 2017 to 2023 main-channel field measurements and all 31 preselected optical attempts. Do not use optical labels for pairing. Require a positive single-channel observation within 100 m of the station, one visit per reference, no unknown distance or inferred flow direction and the reported field height within 0.10 m of tile-time level on the same datum. Require an acquisition within 24 hours. Keep a second analysis out to 72 hours with the same stage tolerance. Exclude field components crossing a parallel flow and preserve quality classes.

Trace surveyed offsets from the official station projected onto the verified forward canal line. Measure the nearest nominal section normal, nominal width intersecting the matching mapped canal polygon, and the length of that segment observable under each optical label. Use 1 m sample spacing to calculate coverage through 10 m cells, without treating repeats as independent observations. A line is eligible only when at least 80 percent is in clear view. Compare a shift ten metres along the line both ways as position uncertainty.

If precise station projection cannot be traced across the whole line, or fewer than two distinct supported survey and image pairs survive, retain only a support bound. Never imply hydraulic exchange from imaged channel area.

## Measured

Record exact gaps, stage discrepancies, unmatched reasons and support for fair-or-better measurements separately. The sensitivity cannot replace a missed primary pair.

## Results

One positive fair-quality section 91.44 m downstream matched the 14 April 2023 image 1.95 hours later. Levels differed by 2.13 cm. The field width was 53.04 m. The nominal mapped segment was 48.07 m.

Only 13.75 m of measured width was clear on the nominal line, sampled through seven ten-metre cells. Even the 72-hour comparison supplied zero supported nominal lines.

Moving the section 10 m along the line increased clear coverage to 43.21 m in one direction. The opposite move left just 10.80 m. Neither move was used to replace the registered position.

## Physics

A narrow channel can move between clear and obscured optical samples with a one-pixel shift. That sensitivity prevents a firm conclusion from the width difference.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the failed coincidence screen. Prioritize georeferenced field section endpoints and a clear image near the same stage before changing bank or channel geometry.

## Limitations

The vertical datum is conditional. The plane and orientation of a moving-boat or bridge measurement are not necessarily the normal to a mapped line. The sensor may see sediment or vegetation rather than a reflective water surface.

The field-crew trajectory and cross-section normal are not known exactly. Multiple one-metre samples inside a cell share its classification.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:16:45.320982+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-coincidence-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-coincidence-20261230.json)
