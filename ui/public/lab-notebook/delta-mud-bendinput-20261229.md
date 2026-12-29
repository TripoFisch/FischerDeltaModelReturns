# Does the broader inverse work on bent channels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-bendinput-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Reducing the starting salt bias adds more wins against DSM2 but leaves the same failing marsh site.

## Question

Changing pressure loss changes source direction and age. Applying the existing initialization could restore or remove a marginal last-day win.

## Method

Hold the inversion operator fixed. Test the unit and half-penalty inversions and time-averaged update on the same new water. Repeat the initial checks, all operational stations, extra Western gauges, held reading, earlier QUAL support, late records and site-level verification stress. Reject dependence on any one comparison.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds. Treat a simplified opening or gap-filled elevation as diagnostic only. Require positive map support for a port and check for duplicate water. Advance a pilot to the other five dates if either local conductivity or the flow timing improves without a 5% regional loss. Require no reduction in the day-14 held count and paired Western station checks separately. Preserve numerical controls. No automatic release.

## Results

With the time-averaged update the regional error is 426.77 µS/cm, down from 427.61 for bends alone and 433.93 originally. Of the 233 comparable starts, 202 improve. Week-two mean paired error falls 0.86%.

At the five better aligned DSM2 QUAL sites 13 of 15 win at 604.42 against 616.17 µS/cm. The first five days also win 13 of 15 at 588.24 against 606.86. On the wider panel 16 of 21 win at 850.95 against 859.41 for the full common period.

The higher-gain update yields 426.05 and moves wins over holding from 96 to 98 of 231. Neither restores the missing day-14 win. The maximum loss on the extended November screen is 8.28% to 8.57% across the three inversions.

## Physics

An earlier field estimate is helpful downstream. Moving the initial salt signal does not resolve changes in exchange caused by a new hydraulic resistance.

## Prediction

The paired DSM2 improvement is encouraging on three common dates, with clear short-window failures.

## Decision

Withhold these combinations. Test independent geometry and exchange before adding more influence from the gauges.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The original turn representation includes synthetic junction connectors and vertex reduction. It cannot establish the physical dissipation at an individual bend.

This is a development transfer following the Montezuma experiment. Use the same six archived starts, frozen calibration information and earlier prelaunch observation corrections. Preserve protected dates and experimental provenance.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-bendinput-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-bendinput-20261229.json)
