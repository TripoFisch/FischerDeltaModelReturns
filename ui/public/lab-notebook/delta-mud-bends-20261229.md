# Does channel turning still matter if the salt inventory starts in the right place?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-bends-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The seven-channel turn calculation helps many sites and hurts Hunter Cut. The last-day holding comparison also slips.

## Question

The distributed bends around the western channels improved average error while losing one last-day comparison to holding. Can they transport a prelaunch salt correction more faithfully?

## Method

Use the independently frozen lengths, bends and resistance table in the Montezuma study on seven explicitly supported channels. Rebuild the whole water solution with no other changes. Compare each corrected and uncorrected run, including original hydraulic identity, saved paired controls and updated pond inventory. Reproduce both bending control and ordinary water. Screen all dates and stations.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds. Treat a simplified opening or gap-filled elevation as diagnostic only. Require positive map support for a port and check for duplicate water. Advance a pilot to the other five dates if either local conductivity or the flow timing improves without a 5% regional loss. Require no reduction in the day-14 held count and paired Western station checks separately. Preserve numerical controls. No automatic release.

## Results

Six unmodified replays reproduce their control. All six full bend replays match the earlier independently computed stage and salt series. Mean station conductivity error moves from 433.93 to 427.61 µS/cm. Errors improve at 155 of 233 comparisons. The mean of the relative changes is −0.59%, the median just −0.01%.

The five better aligned sites win 12 of 15 against DSM2 QUAL, averaging 605.20 against 616.17. The wider set wins 16 of 21 averaging 851.43 against 859.41. Wins over the held reading stay at 96 of 231, but day 14 falls from 113 to 112 of 220.

The larger November observation panel records a loss of 8.81% at Hunter Cut on days 3 to 5. At Chadbourne Slough near Sunrise Duck Club the last day on November 2 also fails the 5% limit. A lower verification reading increases the Hunter Cut loss to 11.11%.

## Physics

A change in hydraulic resistance affects salt inventories and currents across several reaches. Not every inferred turn is present in the mapped channel.

## Prediction

Lower average error hides local regressions and loss of one late win. The salt veto remains binding.

## Decision

Reject the full resistance change. Preserve the hydraulic and station-level controls.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The original turn representation includes synthetic junction connectors and vertex reduction. It cannot establish the physical dissipation at an individual bend.

This is a development transfer following the Montezuma experiment. Use the same six archived starts, frozen calibration information and earlier prelaunch observation corrections. Preserve protected dates and experimental provenance.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-bends-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-bends-20261229.json)
