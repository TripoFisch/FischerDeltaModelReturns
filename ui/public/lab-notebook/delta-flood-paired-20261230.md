# Do simultaneous channels restore the missing flood test?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-paired-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Restoring the overflow sections exposed a tradeoff. The tested activation rule improved width but lost accuracy in flood area and velocity.

## Question

How do the frozen geometry candidates perform when both measured sections are preserved rather than scoring only the narrow single sections?

## Method

Use the predeclared checked combination and earlier geometry formulas. Keep the seven split dates visible. Compare matching offsets, combined quality, native channel fit, measured interpolation and shoulder controls.

## Measured

Compare component flow against the visit total, composite velocity and parallel area, onset classification and loss of support due to quality and offsets.

## Results

Seven section pairs met the flow check. Combined with 58 narrow readings, they supplied 65 cases. The smooth transition classified all correctly and gave 54.04 m width error versus 172.95 m for the refitted current formula.

For flood pairs alone width error fell from 1,284 to 395 m. Area error rose from 318 to 405 m² and velocity error from 0.291 to 0.418 m/s. The three matching-offset pairs also lost in area and speed.

## Physics

Flood activation and hydraulic conveyance require separate validation. Correct classification did not imply a correct area.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Keep the checked pairs as a research diagnostic and withhold the smooth width rule.

## Limitations

Four of the seven pairs had differing measurement positions. Combined speed comes from discharge divided by summed areas and is not a separate current meter measurement.

## Reproduction

Follow README.md in tools/validation/delta_flood_onset_20261230. Fetch the channel and visit records, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all nine result files.

## Record history

- 2026-12-30 · Registered after inspecting the public component metadata. All earlier single-section tests had zero overbank examples. No combined performance was examined.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 91 ambiguity, 650 geometry and 70 split checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-paired-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-paired-20261230.json)
