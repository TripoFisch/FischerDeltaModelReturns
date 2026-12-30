# Could the observed level difference fix the transfer failure?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-headloss-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Even a 45 cm downstream difference changes too few measurements to explain the 2023 miss.

## Question

How many Woodland shoreline errors could changing downstream head at the measured road and rail corridor even affect?

## Method

Pin the earlier observations and crossing survey. Use the midpoint of the mapped East Main and railroad lines where both are available, excluding unsupported columns from head changes. Subtract 0.45 m from downstream head as a sensitivity derived from one earlier flood strip after excluding mixed return cells. Keep the station side unchanged. Impose no wall and no inferred flow resistance. Keep the same levees and canal. Recompute access through shared faces with the local level before majority voting. Check trial reachability independently by labeling connected components and verify agreement at zero change.

Test the measured-scale offset applied only above 100 cubic metres per second, and independently on all days as a stress test. Contrast a smaller 0.12 m shift, the opposite sign and a spatially uniform shift. Compare with static water and unchanged head. Report paired mistakes, gains and losses, total cells whose predictions can change, and a deliberately optimistic bound allowing only favourable changes on those cells. Do not use this unattainable bound to score a candidate.

## Measured

Report both optical rules and each winter, the forward 2023 set, high-flow and low-flow days. Keep 2019 separate because it supplied the motivating survey. Require the high-flow trial to improve on both fixed controls in 2017 and 2023 and on both measurements, with no worsening in 2019 or across higher flows. Preserve adverse changes and unsupported cells. If no possible correction at this scale could close the gap, record the limitation explicitly.

## Results

The mapped corridor is about 98 m south of the station at the corresponding projected coordinate. The two lines are both present in 290 out of 300 columns. The sensitivity leaves the other ten unchanged.

Across the four days above 100 cubic metres per second, lowering the downstream level changed 43 classifications. Nineteen changes helped and 24 hurt. Errors rose from 2,254 to 2,259 and from 2,195 to 2,226 against the spectral check.

Applying the full difference on every day lowered overall errors from 24,479 to 23,505. In 2023 only 19 pixels changed. Even keeping just the 11 beneficial changes leaves 17,057 errors versus 15,434 for static mapped water. Reversing the sign increased the total to 26,056.

## Physics

An observed head difference can be real and still have little effect on the predicted shoreline. The assumed shelf is already either exposed or submerged at most of the observed heights.

## Prediction

All alternatives share the observed station levels. The optimistic minimum uses the answer to discard mistakes and cannot serve as a skill score.

## Decision

Reject a fixed loss and keep the survey signal as motivation for an independent two-stage field check.

## Limitations

A high-stage difference need not persist at low flow. A spatial head adjustment tests local access only. It provides no bathymetry, volume, flux or hydraulic loss coefficient. The 2023 labels have already been examined in other studies, so this remains exploratory.

The comparison retains the original channel entries and barriers. It cannot bound every possible flow distribution, velocity or storage change.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_step_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:21:39.943396+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:25:27.611320+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-headloss-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-headloss-20261230.json)
