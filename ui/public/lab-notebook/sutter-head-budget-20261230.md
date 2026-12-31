# Does a common tidal error explain the two sloughs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sutter-head-budget-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Even granting the model the measured common tide did not resolve Sutter. It made the Steamboat tide substantially worse.

## Question

Can an excessive incoming tide alone explain the seasonal flow swings at Sutter and Steamboat, or is their local response to head also different?

## Method

Use the clean pair and all unedited season clocks of sutter-meter-physics-20261230, with identical coverage gates. Resolve the twice-daily harmonic into a common elevation signal (mean of the two levels), a differential one and the local flow at each station. Decompose complex flow error into a stage contribution and a transfer contribution at the measured head. Use the two opposite factor orderings and their midpoint. Never apply a reconstruction to an actual forecast or fit a coefficient to the result.

As an optimistic diagnostic only, impose the observed complex common level wave on the modeled flow using the simulation's unchanged flow-to-level transfer. Also impose local level and the two-station difference separately. Compute complex error per start versus unchanged flow amplitude and phase. Report small differential denominators below 1 cm as unresolved. Test both model archives and each week. A level-only explanation requires at least a halving of excess at Sutter on all supported starts, without an increase at Steamboat.

Check linear continuity of the decomposition, exact clock, measurement sensitivity at ±1 cm of harmonic head, and direct comparison with per-site flow at the two forks. Attribute no cause in the presence of ambiguity.

## Measured

Signed complex harmonic residuals, flow amplitude and phase, attribution under both orderings and uncertainty.

## Results

Sutter vector error in the 12.42-hour discharge component changed from 10.68 to 14.40 m³/s in September, 40.67 to 30.26 in October and 52.08 to 33.45 in November. No start reached the required halving. The one-centimetre stress bounds were 1.63, 2.18 and 2.71 m³/s.

At Steamboat the same substitution raised error from 15.27 to 44.89 and 20.95 to 50.53 m³/s on the two supported dates. Both weeks lost on each date. The archived DSM2 wave also got worse there.

Using only the local level left Sutter errors of 11.64, 27.42 and 31.71 m³/s. The difference between the two inland levels was a poor proxy for the local pressure drop.

## Physics

The branch response and the incoming wave can partly cancel each other's errors. Improving the shared signal in isolation can expose a local mismatch.

## Prediction

These retrospective records are useful for diagnosing the tide. They do not demonstrate an issued forecast or an independent model victory.

## Decision

Reject a shared elevation correction. Test actual pathways, branch storage and local response instead. The observed wave is unavailable at forecast time.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

These hypothetical tide substitutions require future measurements. The two sloughs are not a straight connecting reach and their mean water level is only a shared signal proxy.

## Reproduction

Follow tools/validation/sutter_meter_coverage_20261230/README.md. Check the input digests before interpreting any new publication.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Tested common, local and differential head, two product orders, weekly stability and head uncertainty. No simulation changed.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sutter-head-budget-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sutter-head-budget-20261230.json)
