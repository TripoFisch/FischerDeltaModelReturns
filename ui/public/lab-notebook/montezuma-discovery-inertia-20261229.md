# Can the moving water in two marina entrances explain a stronger tide inside?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-inertia-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Adding inertia to the entrances and interior cut water-level error by 6.1% with the same tide at both mouths. A plausible ten-minute delay at the unmeasured western mouth erased the advantage over the existing model.

## Question

When measured water level is imposed near one entrance, can an unfitted momentum term recover the internal tide?

## Method

Drive the original storage curve with measured DBI. Compare pressure-only openings to momentum-carrying approaches, bound timing and area assumptions and check DBD independently.

## Measured

Conservation, step convergence, tide level, phase and amplitude at the interior and robustness to an unknown western entrance level.

## Results

Across six 2026 windows, the observed principal tide grew 2.4% from the entrance to the interior and arrived 20.9 minutes later. Simply copying the outside gauge missed by 0.1683 ft after removal of the mean. The existing pressure relation missed by 0.1114 ft. A fully open pair increased error to 0.1418 ft.

Redistributing the same total conductance between two mouths and retaining their momentum brought error to 0.1079 ft. Including a share of interior momentum reduced it to 0.1046 ft. All six windows improved. Mean absolute error fell from 0.0915 to 0.0809 ft. Two larger moving areas also improved. The principal tide grew 3.5% but lagged by only 9.8 minutes.

With the same assumed ten-minute western delay in each model, the momentum proposal missed by 0.07321 ft versus 0.07255 ft for the existing openings. Against a static model with the same conductance distribution it still improved on all six dates. There is no measurement justifying that delay.

The first two root solvers stalled near equal heads. Measuring the unknown relative to a nearby inlet resolved the issue. All 810 conditional variants passed their numerical checks. The worst relative water imbalance was below 1.2 parts in ten billion. Repeated flat stages passed 135 additional solves.

## Physics

The measured increase in tidal amplitude is consistent with finite inertia in the approaches. It does not determine the two flows or the exterior pressure difference. The distributed calculation still transmits the tide too early.

## Prediction

Measured exterior levels drive these calculations after issue. They isolate the inlet response without establishing a forecast gain.

## Decision

Keep the existing settings. Measure or independently constrain the western tide before using the inferred improvement. Retain all three root-solver tests for follow-up.

## Limitations

Measured future inlet water makes this a conditional physics check. No entrance discharge was measured. A straight-line interior path is only a geometric surrogate.

## Reproduction

Prepare the DBI and DBD station caches as in the paired gauge audit. In the private research guest run python -Bu discovery_tank.py build then python -Bu discovery_tank.py run and python -Bu discovery_tank_test.py.

The test checks both earlier source digests and the repeated-level control. Only the centered solve is used for the registered score table.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Closed after all six dates, inlet sensitivities and repeated-level tests. Unmeasured timing blocks promotion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-inertia-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-discovery-inertia-20261229.json)
