# Can the deep channel and shallow banks carry momentum differently through a bend?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-impedance-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

Keeping momentum on the outside of each bend improved Steamboat by 1.0% and the Sacramento below Georgiana by 0.6%. Sutter worsened slightly and still reversed against observed currents.

## Question

Does lateral momentum routing across surveyed bends reduce false flow reversals while keeping the steady hydraulic resistance fixed?

## Method

At each of 20 surveyed sections we split flow into shallow and deep paths. We tested full redistribution between sections, fixed paths along each side, and carrying momentum along the outer bank when the bend reverses. We held the resistance to steady flow fixed and solved the pressure change in the surrounding 553-channel network.

We compared the September 3, October 3 and November 2 replays against matched water levels and discharge at Sutter and Steamboat and checked five other gauge locations. Sensor current and discharge together identified strong direction conflicts. Each accepted window required at least 1,008 of the 1,344 quarter hours and samples in both weeks.

## Measured

Root mean square discharge error in m³/s, stage error relative to the period mean in metres, signed raw bias, current-confirmed direction contradictions and mass, momentum and energy balances.

## Results

Sutter discharge error across 3,934 pairs was 37.052 m³/s against 33.249 for DSM2. The mixed, fixed-bank and outer-bank paths gave 37.063, 37.084 and 37.082. The original 545 strong direction conflicts became 545, 546 and 545. Relative stage error was smaller than DSM2, 8.64 against 9.98 cm for the base.

At Steamboat, outer-bank paths reduced error from 22.471 to 22.238 across 2,664 supported pairs. DSM2 scored 29.101. September and October each improved. Only 350 November pairs passed the sensor checks. At Sacramento below Georgiana the fixed-bank path reduced error from 48.327 to 47.989 and the outer path to 48.033 on 3,954 pairs. At Georgiana Slough, all three methods lost slightly.

The equal-third control preserved the trajectory. The largest node residual was below 2.3 trillionths of a cubic metre per second and the largest relative path energy imbalance was below 7 parts in a quadrillion. Two synthetic steady and reversing checks passed.

## Physics

Changing lateral momentum alone can alter the timing in long twisting sections with little change to stage. It cannot account for Sutter’s much larger amplitude discrepancy under fixed steady resistance.

## Prediction

These are development replays using representative modeled widths, flows and depths across each run. They measure sensitivity to a physical mechanism and do not establish forward forecast improvement.

## Decision

Reject a change at Sutter. Test the same mechanisms in surveyed channels elsewhere in the Delta with the original controls.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

The study uses linearized changes to a model with representative coefficients computed from its complete simulated trajectory. It has no new issuance record. The prior snapshots carry the unmodified Sturgeon and DSM2 controls.

Freeport and the Delta Cross Channel had insufficient measurements for a pooled comparison. Steamboat in November also had sparse data. The three channels with bank subdivisions share a static terrain survey, assessed only where navigable water has sufficient support. No protected dates were opened.

## Reproduction

Use the pinned open water caches in W and X from delta_shear_transfer_20261230 and its Python paths. Add fork_impedance_20261231, sutter_meter_coverage_20261230 and the repository Python package. Run test_impedance.py, then project.py with the original fork projection folder and a fresh destination. Run measure.py with the destination and original meter folder.

See receipt.json for input, projection and output digests. The starts and pooled tables report measurements, support and exclusions. The stage offset is removed over each whole start. Decision tests are in decision.json.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject a change at Sutter. Test the same mechanisms in surveyed channels elsewhere in the Delta with the original controls.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-impedance-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-impedance-20261231.json)
