# Can the flow itself set the slower branch’s travel time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-waves-20261229.html) · Feather River seasonal transfer · 2026-12-29 · completed

A flow-dependent upstream wave helped in one active winter. Applying the same law throughout the river lost too many changes.

## Question

Does a variable low-flow delay bounded by historical hydraulic surveys outperform a constant travel spread?

## Method

With no fitted coefficients, carry only historical changes using a positive kinematic-wave travel calculation for the extra low-flow distance. Freeze the lead window, restrict the stage-area law to measured survey support and keep a fallback counter. Contrast the same spread with a triangular pulse, plus a travel-speed correction on both paths. Test linearity, duplicate mass and truncation using synthetic rectangular pulses before opening winter observations.

## Measured

Repeat the original common-panel 1–6 hour comparison against holding and three-hour travel with lower RMSE and MAE than each. Require 80% of possible observations, at least 20 change pairs in three distinct weeks, no more misses or false calls than the three-hour control, and no reversal under deleting one full week. Report the zero false calls from holding and retain the earlier no-promotion constraints. For the new clock and cutoff tests, a tie, unsupported case or adverse season cannot justify a general win. Check 12 hours and day 14 separately.

## Results

On the 2024 winter wave panel, RMSE was 6.659 for the distributed rule and 6.628 m³/s for a variable upstream travel time. Moving both delays raised it to 7.719 and reduced detected changes from 239 to 161.

Synthetic pulse volumes closed. But 19,240 of 22,480 overlapping low-flow intervals needed the fallback. Neither earlier winter contained a full 16-hour low-flow history completely inside the measured survey range.

## Physics

The lower reach's surveyed discharge-area relation does not constrain the usual flows of the smaller upper path.

## Prediction

The forecast comparison is partly a test of the fallback. The mechanism lacks independent geometric support at low flow.

## Decision

Reject the two-reach shortcut and require actual low-flow geometry for the variable-delay claim.

## Limitations

Use bounded public CDEC records on Jan 4 through day 63 after Jan 4 in each of 2022, 2023 and 2024. All dates precede the March clock change. Leave the first week for history. Also test the 63 days from May 12, 2022 separately because earlier summer GRL and THA training saw parts of that interval. The 2018–20 summers lack published TFB and TAB hourly records. Use fixed standard JSON observation time and both 1 and 2 hours withheld. Add a civil-time sensitivity in summer only. Data delivery times are unknown. Use neither 2025 nor externally reserved dates. No production changes.

These are reconstructed launches, with no claim that every gauge sample arrived by the stated cutoff. Weekly resampling cannot separate all storm and overlapping-lead dependence. No direct competitor product was included in this experiment.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the exact offline rerun. The 24 California archives, earlier Gridley inputs and protected plan hashes are listed in the receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-waves-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-winter-waves-20261229.json)
