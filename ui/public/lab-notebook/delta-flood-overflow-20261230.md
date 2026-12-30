# How much of a flood crosses the overflow path?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-overflow-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A shared water level explained the measured division between the bridge and overflow better than a fixed capacity or a straight-line split.

## Question

Can a common water level account for the measured division between the bridge and overflow at Woodland?

## Method

Withhold one water year and predict each component at the measured total flow. Fit level offsets and conductances using the other winters only.

## Measured

Report branch flow errors, missed overflows, inferred thresholds, matched-position and quality sensitivity and exact volume-rate closure.

## Results

At the seven paired observations, measured overflow carried 14% to 67% of total discharge. Holding out entire water years, median-capacity and direct linear controls missed overflow by 44.50 and 30.36 m³/s respectively.

The main and open channel law reduced overflow error to 22.78 m³/s and average share error to 2.44 percentage points. The crest alternative gave 23.75 m³/s. A linear main branch with a nonlinear overflow gave 22.43 m³/s.

Holding out all three Good or Fair pairs together gave 17.55 m³/s error for the main and open model against 23.14 direct and 37.28 for capacity. None of the nonlinear laws assigned overflow at the 62 single-section visits.

## Physics

The inferred opening lies between recorded single- and paired-section heights. Shared pressure is plausible but the opening elevation and cross-section shape remain uncertain.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Carry the parallel relation forward to stage testing. No measured crest or operational gate assumption is inferred.

## Limitations

The local stage offset may change with survey conditions. Only seven split observations were available. No independent observation confirms zero overflow on a single-section day.

## Reproduction

Follow README.md in tools/validation/delta_flood_onset_20261230. Fetch the channel and visit records, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all nine result files.

## Record history

- 2026-12-30 · Registered after observing the paired components, including near-constant main discharge and rising overflow. No hydraulic split model had been fitted.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 91 ambiguity, 650 geometry and 70 split checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-overflow-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-overflow-20261230.json)
