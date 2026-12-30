# Would registering the earlier shore to the terrain improve the next photo?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-registration-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The preferred camera shift changed across prior views and did not transfer reliably to the next one.

## Question

Does an independently estimated horizontal shift explain repeat mismatches between Landsat and the mapped topography?

## Method

Retain all open dates of the 1986 case and the two historical withdrawal proxies. At the issue date use the independently estimated earlier mapped level and original alternating training cells. Among the five earlier footprint views, choose the center or a half-pixel offset west, east, south or north by least mean squared water-fraction error using the issue image only. Require at least 100 clear training samples on previously dry ground. Keep ties at center when possible, retain ties in order otherwise. Compare the opposite displacement at the target, and a separate rule accepting an offset only when the issue and preceding views agree. Never fit a shift to the target.

The controls are the unmodified nine-sample view and symmetric occupied fraction across all five offsets. Score both moves on the complementary target half using the same projected land, water and group support. Preserve physical level and volume and disclose any change in total visible area due to camera alignment. Test an unshifted original synthetic example, exact shift recovery, time order, support failure and symmetric integration.

Require lower binary and fractional errors than the original on both April targets at both rates, no increase in either error type or margin harm, no loss on May, and consistency of the selected direction across earlier observations before attributing an offset. Positions alone cannot establish geodetic error.

## Measured

Report selected offsets, earlier direction support, fit improvements, target errors and cover changes. Keep worst-case opposite direction as a sensitivity. No new image dates or timing claims.

## Results

Both spatial halves favored the west offset on 14 March and north on 21 March. On 6 April one still favored north and the other selected the unshifted image. By 22 April both chose the unshifted view.

Carrying the last direction raised the fixed-loss error from 959 to 991 on 6 April and from 1,350 to 1,375 on 22 April. The same direction helped the previous-loss comparison on 6 April by 50 samples but cost 27 on 22 April.

The opposite offset was worse on both April dates with fixed loss. Requiring two consecutive directions to match retained the first result but did not repair the second.

## Physics

A change in visible water level and a change in the apparent horizontal edge can imitate one another. There was no stable displacement to carry across dates.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Reject deterministic image shifts. Preserve the fixed coordinates and compare geometric overlap under explicit camera uncertainty.

## Limitations

Changing flood geometry, different satellite instruments, changing scenes and survey age can imitate a static offset. The spatial test does not supply hydraulic observations or another flood year.

The procedure estimates a viewing displacement, not an absolute survey correction. Some earlier covered areas necessarily differ under shifted samples even at identical hydraulic volume.

## Reproduction

Use the New Hope survey, terrain and historical event inputs documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_rebank_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:17:07.522525+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:30:32.234689+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-registration-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-rebank-registration-20261230.json)
