# Can a finite bank store narrow the low-stage miss without adding false wet fields?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-pocket-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A finite drainage law improved later fractional water scores on two dates but failed the earlier winters. Uniform retention produced too much water.

## Question

If a flat mapped shelf actually contains low impounded strips, how much can a finite storage law predict after the gauge falls?

## Method

Represent unresolved shallow sills by a uniform distribution of depths from zero to 0.12 m, with a 0.50 m stress case. Both are prior sensitivity scales, never inferred bed depths. Fill to overtopping depth on ascent. Track storage after the gauge drops below the 3.89 m shelf for all 26 scenes with complete 28 day input. Start empty. Keep all contact wet cells, the canal corridor and incomplete periods unchanged.

Apply three loss mechanisms to the same maximum volume. Compare instantaneous, linear and square-root net drainage along with a closed storage limit. Use only the earlier 7, 14 and 28 day horizons as explicit response times. Track supplied and lost water, enforce dry and capacity limits and verify exact volume closure on synthetic peaks, repeated stage and all field series. Only apply the visibility change to dry cells on the flat shelf outside the canal when the river is below the shelf. Do not withdraw any live model water.

## Measured

Report paired false wet and missed wet, fractional score, unchanged dates and dates dominating the gain. Repeat using both labels. The study is diagnostic even if all comparisons favor a slower drawdown.

## Results

Ten later dates had a supported 28-day history, of which five were below the shelf. With 0.12 m pockets, fully retaining prior water raised the later reach error from 35,223 to 68,264. False wet increased from 16,709 to 58,999 while missed wet decreased from 18,514 to 9,265.

Square-root drainage over 14 days reduced later mean squared error from 0.09630 to 0.09328. Only two dates contributed. Binary false wet and missed counts remained unchanged. With 0.50 m pockets the fractional gain became smaller.

In the earlier winters the same 0.12 m and 14 day assumption raised mean squared error from 0.03907 to 0.14577 and binary errors from 12,975 to 63,327. No response time showed a reliable improvement across periods.

The synthetic checks covered two depths, eight drainage alternatives, repeated peaks and reversed time. Every field replay checked positive capacity and water balance separately from the optical score.

## Physics

A short residual tail of stored water could improve the apparent extent on a particular date. A single unresolved shelf cannot route that water to the right fields or decide which outlets are open.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Reject a uniform storage addition. Preserve the volume checks and require mapped sub-basins, outlet directions and independent local stage observations before changing a hydraulic store.

## Limitations

A subpixel depth distribution is a sensitivity analysis for an unresolved shelf. The measured head is prescribed and downstream controls and pumping are unknown. These previously viewed data offer no new independent test.

The capacity, sill spread and emptying times are hypothetical limits. The first repeated-peak test failed a floating-point equality. The revised check skips zero-time loss and tests equality to 1e-13. These results do not measure actual pumping or water withdrawals.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:25:43.882589+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-pocket-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-pocket-20261230.json)
