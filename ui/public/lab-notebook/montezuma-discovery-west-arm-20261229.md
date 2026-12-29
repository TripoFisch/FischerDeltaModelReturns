# Does a separate moving western arm recover the residential tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-west-arm-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The mapped path to the DBD sensor permits separate storage, but none of 44 two-body calculations withstood the pressure and geometry checks.

## Question

With no fictitious interior crossing, can water moving along the measured canal path account for the delayed tide at DBD?

## Method

Apply the same external histories to the original reservoir and to a separate west response, resolving the upstream and blind ends independently. Preserve exact storage shares and signs.

## Measured

Compartment water and work, numerical convergence, station RMSE, amplitude and phase under uncertainty.

## Results

The principal map allocation put 66.4% of storage on the western side. Counting unresolved display area reduced that fraction to 52.6%. The midpoint of the mapped route put 37.2% of western storage in the front basin. Each calculation preserved the original stage and area relation in aggregate.

All 79 layouts and controls passed the numerical checks, including all 44 two-body layouts. The largest two-body time-refinement change was 0.824 mm RMS, the largest relative water imbalance was less than 4 × 10⁻¹¹ and all basins retained water.

The reference interior error was 0.08393 ft. Western storage alone gave 0.08531 ft, or 0.08080 ft with entrance inertia. A midpoint split with matched moving areas and an internal loss gave 0.08952 ft. Multiplying both moving areas by 1.5 reduced this to 0.07857 ft, but the gain reversed when the western pressure gradient doubled or when the west signal led by five or ten minutes.

Only ten two-body layouts reduced primary error, all under the larger western allocation. One lowered it to 0.07492 ft with wins on six dates, yet increased the typical lunar amplitude error from 0.0285 to 0.0295 ft. It also lost under both west-leading tide tests. None passed the full primary test.

## Physics

The route map constrains the distances and relative storage locations. It does not measure the depth of the moving water, the hydraulic resistance or the actual western tide. Changing either storage allocation or exterior pressure can reverse a gain.

## Prediction

These are controlled reconstructions with measured eastern tide. They do not test forecasting against persistence or another forecast system.

## Decision

Reject adoption of any separate western storage fit. Retain the spatial controls for testing physical uncertainty in the full network. A stage or flow measurement at the western inlet would directly constrain the missing input.

## Limitations

Exterior forcing is partly measured after issue and partly estimated. Cross-levee and pumping exchange is unknown. This is a conditional water-level test.

## Reproduction

Use discovery-route.md and the source digests to verify the waterways. Run discovery_arm.py build offline. Then run discovery_arm.py oct03, discovery_arm_review.py oct03, discovery_arm.py aug19 nov02 sep03 oct18 nov19 and finally discovery_arm_review.py without an issue filter. The archive, primary and sensitivity cases use identical DBI and DBD windows.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all 44 two-body layouts and the corresponding controls. Preserved pressure reversals, phase and amplitude failures.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-west-arm-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-discovery-west-arm-20261229.json)
