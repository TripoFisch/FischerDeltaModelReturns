# Does the sideways current change the stress when the along-channel tide is turning?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-drag-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Accounting for sideways speed in the drag magnitude alone made little difference. Allowing the two stress components to contribute together improved velocity error on 18 of 20 instruments.

## Question

Two layers can have the same along-channel speed and face different drag if one still has cross-channel flow.

## Method

Recover both components from speed and angle. Keep the two tide drivers, their harmonics and the original slow-water blend. Replace each signed axial quadratic term with the component times the length of the horizontal vector, separately for the speed and its quarter-cycle component. Compare independent component fits and a common basis with both components of the stress.

## Measured

Reproduce all primary unweighted and shared slack two-clock scores before comparing. Primary reference is the shared slack forecast. To advance require lower mean paired 14-day RMS error, no worse last day and both directional missed-turn penalties, no single instrument over 5% worse, no fewer correct signed oppositions and no additional false alarms at 2 cm/s, separately in the original 14 and the later six. Show holding where available. Report changes to full vector error against the component-wise fit, sensitivity at 1 and 4 cm/s, adjacent support, axis and bin choice where supported. Do not promote on development data.

## Results

On the original 14 instruments, along-channel error was 10.076 cm/s with the previous slack estimate and 10.078 with the new drag magnitude. In the six later surveys, the respective errors were 7.384 and 7.383 cm/s.

Using both stress components reduced the same errors to 9.803 and 7.302 cm/s. Correctly oriented opposing currents increased from 582 to 621 and from 277 to 285. False calls rose from 509 to 514 and 203 to 215.

The two-component error also fell in each set. The ebb timing penalty in the later surveys increased from 9.76 to 9.90 minutes.

## Physics

A direction-dependent momentum response is plausible. These estimates use historical relationships between two components at an instrument. They cannot distinguish a bend from a local recirculation by themselves.

## Prediction

There was a consistent error improvement with both components, accompanied by extra false alarms and worse timing in one cohort.

## Decision

Keep both components as a comparison for separate tests. Reject replacing the current forecast with the altered drag magnitude alone.

## Limitations

Development only. Reuse the same 20 opened NOAA survey clocks in cadence, current-transfer and projected-tide. Use 28 days preceding each issue to predict 14 days. Recover both components before averaging the same supported depth bins, no invented cross-channel current at USGS or the 27 seasonal issues without equivalent input. No DSM2 match for these vectors. Hold targets out of fits, no weather beyond issue, no new survey targets. This predicts sampled currents, not a water or salt balance. Opposing layers refer to different signs along the documented flood axis. Sensor rotation, missed bins and low speeds matter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-drag-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-vector-drag-20261229.json)
