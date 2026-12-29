# Is actual angular acceleration more useful than a quarter-cycle proxy?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-acceleration-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The changing tide’s actual fitted acceleration improved all 20 average velocity errors with one turning term. A second term helped detect opposing flows and increased false alarms.

## Question

A mixed tide contains several frequencies. An equal quarter cycle for all of them represents different times.

## Method

Replace the quadrature in the turning area and its rotated direction by negative time derivative of the fitted velocity divided by the M2 angular frequency. Use centered one-minute differences on the deterministic fitted carriers, including adjacent clock times beyond both endpoints. Keep both forms of the turning correction. Verify that no measured velocity enters the derivative.

## Measured

Reproduce all primary unweighted and shared slack two-clock scores before comparing. Primary reference is the shared slack forecast. To advance require lower mean paired 14-day RMS error, no worse last day and both directional missed-turn penalties, no single instrument over 5% worse, no fewer correct signed oppositions and no additional false alarms at 2 cm/s, separately in the original 14 and the later six. Show holding where available. Repeat on primary depth series only. Report changes to full vector error against the component-wise fit, sensitivity at 1 and 4 cm/s, adjacent support. Do not promote on development data.

## Results

With the first term, average error was 9.680 and 7.257 cm/s compared with 10.076 and 7.384 in the two sets. The last day was 9.398 and 6.569 cm/s. The forecast needed only the fitted tide on neighboring clock minutes.

Two turning terms gave 9.572 and 7.235 cm/s. In the six later surveys the calculation recovered 342 signed opposing currents instead of 277, but false alarms increased from 203 to 262.

The later flood timing penalty fell from 10.82 to 10.48 minutes while the ebb timing penalty rose from 9.76 to 10.32 minutes. The first term alone also missed the ebb timing test.

## Physics

Taking the time derivative lets each tidal component contribute according to its frequency. The result is a fitted time variation at the instrument. Spatial changes in flow are still missing.

## Prediction

The single term was consistent on velocity and the second gained more detections. Neither recovered the required reliability.

## Decision

Retain the acceleration calculation for an unseen-instrument test with separate scoring for velocity, reversal and false calls.

## Limitations

Development only. Reuse the same 20 opened NOAA survey clocks in cadence, current-transfer and projected-tide. Use 28 days preceding each issue to predict 14 days. Recover both components before averaging the same supported depth bins, no invented cross-channel current at USGS or the 27 seasonal issues without equivalent input. No DSM2 match for these vectors. Hold targets out of fits, no weather beyond issue, no new survey targets. This predicts sampled currents, not a water or salt balance. Opposing layers refer to different signs along the documented flood axis. Sensor rotation, missed bins and low speeds matter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-acceleration-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-vector-acceleration-20261229.json)
