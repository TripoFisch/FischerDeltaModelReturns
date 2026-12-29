# Would a shallower Tom Paine improve water levels or worsen drawdown?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-storage-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Making the surveyed head shallower often improved modeled salt and lowered water too far. Matching the original drag reversed that tradeoff. All four archived water ledgers failed the strict local guard.

## Question

What part of the observed response could be explained by the measured loss of low-stage storage versus the extra hydraulic resistance?

## Method

Build three local scenarios from accepted DWR sounding lines and an independent unchanged-friction control. Keep the total starting salt inventory and count the water displaced.

## Measured

Section capacity, resistance, pump commands, three water-level errors, conductivity, held geographic and numerical checks.

## Results

At a surface elevation of 2 ft the previous channel held about 25,708 m³. The direct, four-trough and thirteen-section sensitivities held 24,425, 20,280 and 17,205 m³. At the original roughness of 0.15, integrated drag increased by factors of 2.09, 18.07 and 7.46. Matching drag at this level required 0.05494 for the widest set of changes. This is a diagnostic value only.

The local October 3 ledger accumulated 1.334, 1.346, 1.284 and 1.239 parts per million in absolute step residuals. The unaltered replay and independent same-control run both gave 1.301. Whole-network continuity passed. None of the geometry cases passed the predeclared local 1 ppm cutoff, so the study stopped before August and November. The precision study checks these residuals separately.

For diagnosis only, Tom Paine raw stage error went from 2.480 ft to 2.485, 2.513 and 2.518 under the three shallowing cases and to 2.456 under fixed drag. TPI ranged from 0.774 to 0.783 ft and TPS from 0.460 to 0.462.

The corresponding conductivity errors were 210.63, 207.00, 202.51, 196.24 and 215.31 µS/cm. On all 41 addressed stations, the widest change at original roughness reduced mean error from 432.07 to 431.55. The matched-drag arm raised it to 432.20. All retained 19 wins in 40 comparisons with holding. These are failed-ledger results. They do not qualify for model selection or a DSM2 claim.

## Physics

At the registered surface, shallowing altered resistance as well as storage. Matching integrated drag changed the direction of the error tradeoff. Partial bank support and an unresolved local ledger prevent attributing the apparent gain to improved geometry.

## Prediction

Only conditional and numerically disqualified pilot errors were inspected. No candidate reached the three-date trial.

## Decision

Stop the four alternatives under the original guard. Audit hydraulic storage and flow precision independently before considering a new test.

## Limitations

The simplified bed transforms are sensitivity controls. The supporting survey is incomplete at higher stages. Only measured bank and demand evidence can qualify a physical change.

## Reproduction

Run tp_storage_shapes.py with the frozen survey and geometry files. On October 3 run tp_safeguard.py tp_storage oct03 ARM separately for bdirect, btrough, bwide and bfriction.

Run tp_precision.py diagnose oct03 bdirect btrough bwide bfriction for pressure and conductivity diagnostics on the failed archives. These scores are excluded from selection.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Before changing any dynamics, the clock assertion found that November 19 uses a 172 h prelaunch period and a 332 h verification period. Read the original extra 48 five-minute inputs and verify the other 6,000 samples exactly. The other five starts have 168 h prelaunch and 336 h verification. No timestamp shift.
- 2026-12-29 · Kept every local ledger failure, including the baseline, and recorded the separate failure diagnostics.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-storage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tom-paine-storage-20261229.json)
