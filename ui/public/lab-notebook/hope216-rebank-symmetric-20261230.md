# Can the same half-pixel uncertainty comparison preserve the projected water area?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-symmetric-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Averaging over uncertain camera locations improved some fixed-loss results but did not transfer across both rates.

## Question

Does applying the existing symmetric camera rule to exact area overlap outperform both ideas on their own?

## Method

Use only the 1985 dry images and previously opened 1986 New Hope event. Freeze the new primary as half the exact area fraction plus one eighth of the fraction under each of the four 15 m cardinal displacements. Keep the original 30 m camera and alternating held target halves. Compare the earlier nine-point and symmetric, exact unshifted overlap, and the fixed single-owner symmetric sampling. No fitting of phase or weight.

Two distinct alternatives are symmetric displacement along the two axes independently, with one quarter probability at each half-pixel displacement and one half at center on each axis, and a smaller radial uncertainty of 7.5 m with the original weights. Compute the exact overlap on a shared quarter-pixel mesh. Sum by aligned blocks to obtain all camera placements. Check the sum of a projected scene before and after each displacement including boundaries, the unshifted answer against the earlier polygon operator, and the integrated result against direct independent polygon tests on synthetic inclined cells. Reject silent wrapping or any edge truncation.

Keep the old registration and unrelated water and release decisions untouched. For a useful physical candidate require projected area preserved within one ten-thousandth of a 30 m pixel in each pose. For an observation improvement require no increase in either error type on every date and both proxies, and lower squared and binary totals on both April dates than the earlier symmetric control and unshifted area. Also repeat the alternate April labels and adversarial disagreement tests before a general claim.

## Measured

Record all cell area deviations, coverage and direction of optical errors, with same-source controls and uncertainty. The proxies are shared with earlier experiments.

## Results

Subdividing the projected area into 7.5 m cells and adding those areas back reproduced the unshifted fraction within 4.5 times ten to the minus sixteen. The largest integrated area error across the tested combinations was below 0.000000004 square metres.

The original four-displacement weighting on exact overlaps yielded 940 and 1,329 fixed-loss mistakes versus 945 and 1,344 under the earlier symmetric rule. In the prior-loss runs the first date worsened from 4,840 to 4,843 and the second improved from 1,660 to 1,645.

When both axes vary independently the fixed-loss counts fell to 908 and 1,315 but the first prior-loss count rose to 4,852. Halving the offset did not pass. No candidate cleared the label-disagreement gate.

## Physics

Spatial averaging can reduce squared error at a blurred edge even when the particular water decision is wrong. The comparison checks uncertainty in support while preserving projected area before scoring.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep these normalized views as diagnostic controls. Do not tune a camera response to the available flood.

## Limitations

Rigid offsets are an uncertainty scenario rather than calibrated instrument response. Additional averaging can lower squared error by hiding a misplaced wet edge. No source or observing defaults change.

These displacements cover several hypothetical alignments of the same pictures. They do not supply additional events or measured instrument response.

## Reproduction

Use the New Hope survey, terrain and historical event inputs documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_rebank_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:23:08.647886+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:30:32.234689+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-symmetric-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-rebank-symmetric-20261230.json)
