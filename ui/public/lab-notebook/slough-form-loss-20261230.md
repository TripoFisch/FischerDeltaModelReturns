# Can asymmetric expansion losses slow false tidal reversals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/slough-form-loss-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Mapped expansion losses cut the two sloughs' combined flow error 1.20% but left the wrong directions untouched. The Sacramento branch worsened 1.88%.

## Question

Can a portable law for water moving into wider sections suppress the false Sutter reversals without harming nearby gauges or the Turner group?

## Method

Use only reaches passing the preceding bank support study at all three spatial scales. Compare the unchanged 553-channel tidal graph with added local momentum loss K times signed squared discharge over twice gravity times squared mean area. Use separate coefficients in the two directions and no fitted multiplier. Re-evaluate the perturbation at the signed corrected flow through a passive implicit step. Solve all reaches as a coupled pressure system. Retain original boundary heads and continuity. Flag failure of conservation, nonpositive work, excessive level corrections over 0.1 m or solver convergence as unsafe. Compare the one-width trial to half and double spacing.

Two distinct alternatives use the identical supported channels. First represent series inertia from inverse area under uniform depth with widths rescaled to preserve reach volume. Second represent average quadratic drag over the variable widths instead of the square of mean velocity, holding hydraulic radius fixed. They are alternatives, not cumulative. Include a zero control and one-width reversed bank direction sensitivity. Treat all trials as risk screens for unresolved geometry that could already be represented in the original resistance.

Use the original three start clocks and exact common CDEC pairs at the two sloughs, the five supported northern flow sites and their simultaneous branch sum with the same gates as the transfer study, plus the Turner and neighbor observations on those starts. Require no more than 1% loss on any supported station/quantity, fewer strong Sutter conflicts with no increase in Steamboat, improved combined fork flow and stage, and consistent sign with both spacing controls for a research lead. Check each week and each date before any decision. No production change.

## Measured

RMSE of flow and relative stage on common quarters, signs, continuity and momentum, correction magnitude, dissipated power and spatial-resolution sensitivity.

## Results

On 6,598 simultaneous flow and level comparisons at the two sites, the one-width method reduced combined flow RMSE from 31.975 to 31.591 m³/s and relative level error from 9.407 to 9.378 cm. Strong directional conflicts stayed at 545 in Sutter and 54 at Steamboat.

Sutter improved from 37.052 to 36.412 m³/s, but swapping the direction coefficients gave 36.303. Steamboat rose from 22.471 to 22.667. Sacramento above the Delta Cross Channel rose from 35.100 to 35.761, losing in every week. The simultaneous three-branch sum improved from 44.037 to 43.149.

Variable inertia improved Steamboat but added three strong Sutter conflicts. Variable resistance removed four Sutter conflicts and two Steamboat conflicts. It raised Steamboat error to 23.361 and Sacramento error to 36.542 m³/s. Both exceed the one-percent loss limit.

The largest level correction among all trials was 1.60 cm. Continuity residuals stayed below 2.4 × 10⁻¹⁴ m³/s and head residuals below 1.1 × 10⁻¹⁴ m. The Turner-area checks showed little change.

## Physics

The two sloughs share water. Additional drag can improve the total yet shift water to the wrong branch. An expansion loss could also count resistance already represented by the existing roughness twice.

## Prediction

These are development tests with historical conditions. There is no new forecast or head-to-head model result.

## Decision

Reject all three mechanisms as replacements. Check whether preserving existing mean resistance and allowing transient exchange can avoid shifting the error to neighboring channels.

## Limitations

Effective geometry uses replay summaries, historical inputs and bank lines without full bed surveys. A pressure correction is not an operational forecast.

## Reproduction

Use the calculation and comparison commands in tools/validation/slough_planform_20261230/README.md.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated all three starts with seven settings and matched both aggregate outputs. All 31 regression checks passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/slough-form-loss-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/slough-form-loss-20261230.json)
