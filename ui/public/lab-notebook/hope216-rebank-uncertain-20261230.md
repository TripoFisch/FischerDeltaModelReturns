# Can uncertainty in the previous water level explain the inferred drainage miss?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-uncertain-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Ten centimetres of relative starting-level error cannot explain the first April prior-loss miss. The next discrepancy is much smaller.

## Question

How large would a differential issue-level error have to be to make the fixed or earlier-loss proxy compatible with each April flooded-area range?

## Method

Retain only the previous April controls, exact projected-area activation and the same two earlier withdrawal proxies on each spatial half. Use the existing conditional count intervals before comparing scenarios. Holding each net rate fixed, recompute the initial storage needed to match the admissible range of end volumes. Invert the same mapped storage relation for the corresponding issue level. Report the nearest required change and open or closed endpoints. Check whether the two spatial halves could share one change. Do not change the earlier fitted levels.

Compare trial differential level errors of both signs at one, five and ten centimetres. These scales are sensitivity checks, not measured gauge uncertainty. Separately shift both terrain and the water reference by an equal ten centimetres. Require constant volume and consistent shifted inversion under the common datum change. Confirm endpoint directions, additive volume consistency and limiting cases analytically. Preserve the original applied proxy even when storage empties.

Repeat both April dates, buffered and simple paired labels and the earlier three-way alternative. Keep the undetermined final May case out. Require the same direction and incompatibility beyond the ten-centimetre challenge under all available sensors and both halves before calling a discrepancy robust within this test. Never infer a sensor malfunction or select a model change from target-based inversions.

## Measured

Measure admissible stage changes, smallest required storage change and the number of trials that can satisfy the two halves together. Report sensitivity and missing alternatives separately.

## Results

For the two-label ranges on 6 April, reconciling earlier-loss results by moving only initial stage requires reducing that stage by about 56 cm and 36 cm in the two halves. The corresponding initial-volume changes are about 11.94 and 8.00 million cubic metres.

Even adding the third indicator requires reductions of about 47 and 28 cm. The nearest implied volume reductions under this wider comparison are about 10.31 and 6.23 million cubic metres. No common shift fits both halves.

On 22 April the nearest compatible adjustments are about 2.1 cm higher and 0.4 cm lower. Their opposite signs defeat a common correction. Shifting terrain and stage together by 10 cm leaves the ledger volume unchanged to numerical precision.

## Physics

The March-to-April change in apparent water loss is large compared with the tested relative-level perturbations. The later, smaller discrepancy could plausibly involve unresolved starting state or observation support. A common coordinate datum change cannot explain either difference.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Seek dated water-level and withdrawal records between 21 March and 6 April. Keep the prior model settings and preserve the diagnostic uncertainty.

## Limitations

Changes in absolute datum should cancel. The differential errors tested here can represent imperfect inferred area, not a uniform shift of the elevation reference. Changing the earlier measured level would also affect a newly estimated loss rate. This test holds the proxy fixed to isolate the storage sensitivity.

These shifts are a challenge to an explanation with the existing rate held fixed. A fully recomputed earlier rate would change with the initial level too. No instrument accuracy is assumed.

## Reproduction

Use the New Hope survey, terrain and historical event inputs documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_rebank_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:26:41.140618+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:30:32.234689+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-uncertain-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-rebank-uncertain-20261230.json)
