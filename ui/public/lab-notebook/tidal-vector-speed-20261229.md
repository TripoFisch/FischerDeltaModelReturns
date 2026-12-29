# Does slack refer to the whole horizontal speed or to flow along the channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-speed-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Measuring slack by total horizontal speed improved 19 of 20 axial velocity errors. It also introduced more false reversals.

## Question

The along-channel component can pass zero while the current turns through the cross-channel direction.

## Method

Use both stress components and the direction-independent dot products of the two complex tidal carriers. Use the predicted total mean speed and RMS vector residual for both slow-weighted fits and their taper. Compare using only axial slack on the same design. Require covariance under a 37 degree change of coordinates within one micrometre per second.

## Measured

Reproduce all primary unweighted and shared slack two-clock scores before comparing. Primary reference is the shared slack forecast. To advance require lower mean paired 14-day RMS error, no worse last day and both directional missed-turn penalties, no single instrument over 5% worse, no fewer correct signed oppositions and no additional false alarms at 2 cm/s, separately in the original 14 and the later six. Show holding where available. Report changes to full vector error against the component-wise fit, sensitivity at 1 and 4 cm/s, adjacent support, axis and bin choice where supported. Do not promote on development data.

## Results

The full vector fit lowered 14-day along-channel error from 10.076 to 9.800 cm/s and 7.384 to 7.294 cm/s. It returned 621 and 283 correctly oriented opposing flows, compared with 582 and 277 for the former calculation.

Defining slack independently along the axes gave 9.803 and 7.300 cm/s. It produced 515 and 214 false alarms against 520 and 228 using total speed. Both exceeded the original 509 and 203.

The vector solution respected a 37-degree coordinate change. The largest rotation discrepancy including both circulation tests was below 2e−13 m/s.

## Physics

The vector fit treats a turn across the channel differently from a near stop and removes dependence on the chosen horizontal axes.

## Prediction

Both speed measures reduced the mean error. The scalar cutoff did slightly better on false alarms, and neither met the decision rule.

## Decision

Keep the rotation-invariant option as an experimental reference. Do not change the operating model.

## Limitations

Development only. Reuse the same 20 opened NOAA survey clocks in cadence, current-transfer and projected-tide. Use 28 days preceding each issue to predict 14 days. Recover both components before averaging the same supported depth bins, no invented cross-channel current at USGS or the 27 seasonal issues without equivalent input. No DSM2 match for these vectors. Hold targets out of fits, no weather beyond issue, no new survey targets. This predicts sampled currents, not a water or salt balance. Opposing layers refer to different signs along the documented flood axis. Sensor rotation, missed bins and low speeds matter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-speed-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-vector-speed-20261229.json)
