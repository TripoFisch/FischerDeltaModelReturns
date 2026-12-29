# When the tidal force slows, should the turning correction also fade?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-impulse-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Fading the circulation term near slack reduced some false alarms but did not recover the original timing and reliability.

## Question

The rotation term lowered error on all 20 surveys and recovered opposing currents. Did it put too much weight on uncertain speeds near slack?

## Method

Retain the two-clock baseline fraction s²/(s²+u²) with s the historical residual RMS of the unweighted axial mean and u its predicted value. Apply the remaining fraction to the rotating estimate, with and without the quadrature term. Also use the vector residual and mean of the same unweighted predictors to taper a rotation-invariant vector control toward the rotating answer.

## Measured

Reproduce all primary unweighted and shared slack two-clock scores before comparing. Primary reference is the shared slack forecast. To advance require lower mean paired 14-day RMS error, no worse last day and both directional missed-turn penalties, no single instrument over 5% worse, no fewer correct signed oppositions and no additional false alarms at 2 cm/s, separately in the original 14 and the later six. Show holding where available. Repeat on primary depth series only. Report changes to full vector error against the component-wise fit, sensitivity at 1 and 4 cm/s, adjacent support. Do not promote on development data.

## Results

With a return to the axial estimate at low speed, the single turning term gave 236 false alarms on the six later surveys. That improved on 256 with no taper but exceeded the 203 original false alarms. Correct calls fell from 301 to 298, still above 277.

The earlier survey group improved on every instrument using either single-term taper. The taper based on full horizontal flow had 626 correct and 521 false detections. The axial version had 618 correct and 527 false.

In the six later surveys, adding the quadrature term and varying its full-speed contribution gave 316 correct calls and 252 false alarms. Flood and ebb timing both worsened against the reference.

## Physics

Slower flow allows the direction of a small residual velocity to change abruptly. A single speed scale did not identify which of these changes belonged to real opposing currents.

## Prediction

The velocity gains remain useful, but the decision criteria were missed even after tapering.

## Decision

Reject these tapers as a remedy for the false signals.

## Limitations

Development only. Reuse the same 20 opened NOAA survey clocks in cadence, current-transfer and projected-tide. Use 28 days preceding each issue to predict 14 days. Recover both components before averaging the same supported depth bins, no invented cross-channel current at USGS or the 27 seasonal issues without equivalent input. No DSM2 match for these vectors. Hold targets out of fits, no weather beyond issue, no new survey targets. This predicts sampled currents, not a water or salt balance. Opposing layers refer to different signs along the documented flood axis. Sensor rotation, missed bins and low speeds matter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-impulse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-vector-impulse-20261229.json)
