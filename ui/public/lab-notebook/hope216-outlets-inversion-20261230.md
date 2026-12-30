# Does the actual satellite footprint make a better starting condition?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-inversion-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Fitting stored volume through the actual camera footprint reduced prior-rate mistakes on both dates. It did not beat the simpler fixed-scale test.

## Question

Can a single, survey-based mapping from volume to wet area improve prior-only estimates and both later April views?

## Method

Use the mapped survey, exact area support, two fixed earlier dry controls and previous broad images only. On each alternating spatial training half infer volumes from wet counts in the two earlier images on their common clear footprint. Use the midpoint of the attainable volume interval or an explicit nearest-count tie rule. Do not inspect the target for the choice of starting state. Compare the current earlier stage fits to the inversion of QA labels and, where available on both training dates, to QA and LEDAPS disagreement intervals and alternatives. When the second source is missing, retain the QA-only case and state why.

For fixed removal and for net loss computed from the two earlier inverted volumes, advance an identical closed budget with a dry floor. Also test rain-adjusted withdrawal and the dynamic pressure response using earlier measured external levels and airport rain. Keep measured later forcing clearly marked as hindcast only. Freeze terminal predictions before scoring the held half of each next scene. Include the dry May area control only for the net and fixed methods. Check whether both false wet and missed wet counts do not rise, the total error falls on each April date, and all available optical variants maintain the benefit. Compare each transfer to its original initial condition, and require beating both earlier net and fixed controls before recommending any portable change.

Record volume trajectories, crossed-fold support, exact score checks, classification disagreement and the numerical conditioning of the inverse. Report any large discrepancy between count consistency and actual location errors.

## Measured

Report whether apparent reversal or pressure response is sensitive to the measurement operator. Retain observations and operations separately.

## Results

Direct QA count inversion reduced the previous-rate errors from 4,837 to 4,115 and from 1,651 to 1,418. The original fixed-scale reference remained lower at 951 and 1,349.

Keeping the fixed scale but changing its initialization produced 963 and 1,376 errors for QA alone. Inverting the paired clear uncertainty range produced 1,243 on 22 April. It could not be scored on 6 April because the 14 March training image lacked a paired label.

Thirty fits produced 92 stored terminal states. Tied elevations needed at most one extra pixel of count allowance and all mass residuals were under 0.000001 m³. Each net or fixed variant missed 32 locations in May.

## Physics

A physically consistent overlap calculation changes the inferred initial state appreciably. Occupancy counts alone cannot guarantee the right shoreline locations.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Test whether a single issue image can provide the missing paired initialization. Keep the operational starting condition unchanged.

## Limitations

This is development evidence. Improving image counts can disguise a mismatch in terrain or drainage location. No floodplain geometry or physical parameter is changed.

Only the known previous pair sets each fit. Pressure and gross weather tests still use measured later forcing and are retrospective.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:45:48.265264+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-inversion-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-inversion-20261230.json)
