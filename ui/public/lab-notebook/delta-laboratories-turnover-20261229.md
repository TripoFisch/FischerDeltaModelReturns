# Can the same gravity-current equations used in the tank predict the depth of the French river contact?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-turnover-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The lock-release equations captured some overturn at Lyon but missed the October field profile.

## Question

In October most of the contrast becomes vertical in less than a kilometre. The rolled front from the lock-release experiments may reproduce this process.

## Method

High-risk trial. Reuse the Boussinesq vertical-plane code without calibration. Set the initial split by the measured upstream discharge ratio, with the denser inflow on its actual bank according to published relative density. Run time equal to x/U at each measured section, use mean survey depth and width, no imposed transverse velocity. Use a depth-averaged parabolic turbulence scale of 0.4 H u*/6 with u* = 0.05 U, equal scalar diffusivity, 24 cells vertically and a horizontal increment twice as long as the vertical. Keep the same source convention and all 20 bins. Check the diagnostic at 12 and 48 vertical cells and square cells. Contrast mean, bank asymmetry, bottom minus surface and 3-tier RMS.

## Measured

Use the surveyed hydraulic inputs and code checks from the Lyon comparison. The 20 bins are discharge coordinates. Treat plane geometry and travel as a rectangular approximation. Enforce scalar inventory and range, positive time, closed walls, tier averages and grid tests. Use direct observed EC at 25 °C. Report station-by-station RMS and depth and mean separately. Compare to the original complete-mixing and passive controls at the same bins. No field-derived fit. A failure at one survey prevents a universal transfer.

## Results

At 24 levels, mean section RMS was 28.96, 40.14 and 123.45 µS/cm across March, May and October. Complete mixing gave 42.17, 89.37 and 110.71. Horizontal-only transport gave 30.43, 65.15 and 248.25.

October changed from 124.06 at 12 levels to 123.33 at 48. Square cells gave 123.30 at 24 levels. The remaining error is much larger than this grid sensitivity.

## Physics

A gravity current addresses a real vertical signal, but a single undamped transit is too restrictive.

## Prediction

The test relies on mean approach data and travel speed. The autumn loss against a uniform section remains.

## Decision

Retain the vertical slice as a control. Seek an independently constrained transport time and mixing rate.

## Limitations

Registered after inspecting the three French campaign contrasts. These are exploratory laboratory-to-field tests. The section-average flow and temperature contrast can change during passage. Survey-average density assumes the upstream water persists. The authors report potential calibration uncertainty around five percent. Never pool the three days as independent Delta stations.

Registered after inspecting the three French campaign contrasts. These are exploratory laboratory-to-field tests. The section-average flow and temperature contrast can change during passage. Survey-average density assumes the upstream water persists. The authors report potential calibration uncertainty around five percent. Never pool the three days as independent Delta stations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-turnover-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-laboratories-turnover-20261229.json)
