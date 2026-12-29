# Move turning and overbank flow calculations between two physical facilities

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-meander-flow-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The result depends on whether water reaches the floodplain. Turning and cross-channel exchange cut the UK overbank error from 46.53% to 2.67%, but worsened in-channel error from 9.81% to 31.98%. No formula traveled well across all stages.

## Question

Can a bend-loss and exchange calculation explain how discharge falls as the same channel twists more tightly?

## Method

Carry a friction estimate measured in separate straight runs into five meandering series. Compare channel length, distributed bends, projected momentum exchange and an upper sheet taking a straighter route.

## Measured

Forty-two fixed-bed flow observations and three matched contrasts at different U.S. sinuosities.

## Results

The single reach averaged 9.61% error on the two British series and 20.13% in the U.S. The U.S. average fell to 9.77% with distributed turn losses and 8.04% when combined with projected exchange. The same combination averaged 17.32% on both British series, with a large loss before bankfull.

The U.S. broad improvement concealed weak discrimination. Turning plus exchange predicted only 49%, 44% and 49% of the measured fall in discharge between the least and most sinuous paths at the three matched depths. The registered floor was 50% for every depth.

A straight path ignoring the extra distance averaged 36.03% error across five series. The reference single-path treatment had a 74% discontinuity at the onset of overbank flow in the worst geometry. Separating upper water into a sheet gave downward steps as depth increased. Both behaviors fail the numerical check.

Changing roughness to 0.012 worsened the combined calculation to 22.25% in the UK and 13.06% in the U.S. No alternative beat both controls at both facilities for the full sensitivity set. The original and adjusted UK depths gave similar conclusions.

## Physics

Added resistance can approximate exchange once banks are covered, yet a fixed loss per turn penalizes ordinary channel flow too much in these tests. A wet perimeter that changes abruptly at bankfull can also create artificial reversals in a rating curve.

## Prediction

The tests use observed depths to predict discharge. Their errors do not measure a forecast. These are steady equations using the same angular proxy and independent straight-flume resistance, with no native or Bay replay here.

## Decision

Do not transfer any of the nine formulas unchanged. Test mechanisms that make bank crossing and loss of directional momentum depend on water depth while retaining continuity at the first inundation.

## Limitations

Discharges were visible during table verification. Neither empirical resistance nor stage error is independently certified in the U.S. flume. These formulas are steady reductions.

## Reproduction

Run python -Bu meander_flow.py with the reduced geometry and observation file. meander-flow.json contains the numerical probes and sensitivity averages. meander-scores.csv contains each run for all scenarios.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Finished nine alternatives across all 42 measurements and ten settings. No stage-independent alternative passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-meander-flow-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-meander-flow-20261229.json)
