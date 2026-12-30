# Does the same hydraulic law close the earlier balance and improve the next view?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-closure-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Matching the earlier loss with the actual solver improved the pressure trial. The result still exchanges missed water for excessive water on the later picture.

## Question

Is the pressure test losing because its calibration assumed a linear decline that its own basin cannot reproduce?

## Method

Repeat the frozen primary airport and Daymet cases with the identical mapped storage and measured receiver. Solve monotone pressure and supply scales by bracketing the actual simulated final volume on the previous interval. Fit only a single unknown to each interval. Explicitly retain infeasible examples at the physical edge and report the residual. Keep the previous net, fixed net and rain-adjusted controls. Evaluate a second alternative where the available gross removal for inward-flow laws is the larger prior engineering comparison scale instead of the smaller one. Do not infer that either capacity was installed.

Require nonnegative mass, no second water debit and a historical volume residual below one cubic metre for a successful fit. Freeze predictions before image comparison. Record failed brackets, coefficient saturation, mass residual, changes under a half step and mismatch on the opposite training half. Compare the primary gateway against the previous static fit, previous mean and fixed reference. Require both April scenes to improve against both controls without worse excess or missed water. Check every available alternative optical screen and both halves. Retain all failures.

## Measured

Report which calibration errors matter, which geometry errors remain, what pressure dependence can transfer and whether the change closes the volume budget on fitting intervals.

## Results

Fifty-two of 64 cases closed on the earlier volume within 0.001 m³. Twelve small-sink fits reached the physical limit. Halving the step changed the transferred stage by less than 0.6 mm across this set.

With airport rain the quadratic response improved from 1,235 to 1,170 wrong locations on 6 April and 1,374 to 1,316 on 22 April. The fixed reference had 951 and 1,349. On the second date false wet increased from 684 to 1,017 even as overall error declined.

A larger sink with linear return missed 1,078 and 1,367. A similarly large sink with raised spill return missed 9,964 and 5,786. No candidate passed both directions and dates.

## Physics

Matching the previous terminal volume removes a calibration inconsistency. It does not identify the next supply or guarantee the right shoreline.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Retain the reusable bracket and mass checks for diagnostic work only. Reject a default change.

## Limitations

A perfect earlier fit does not identify an outlet. Pressure and leakage are alternative experiments with measured later river and weather inputs. Time integration changes need not isolate a physically meaningful action.

The two removal scales are fixed diagnostic alternatives. Unknown pumping, offsets and intervening inflow can produce the same terminal condition.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:42:48.703623+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-closure-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-closure-20261230.json)
