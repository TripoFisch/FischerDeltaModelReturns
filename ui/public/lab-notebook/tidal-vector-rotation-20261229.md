# Can local flow directions by depth recover opposing currents?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-rotation-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Turning each layer to its preferred direction did not explain the missed reversals.

## Question

The charted flood direction might lie between the preferred axes of two layers.

## Method

Find the first principal direction from centered historical vectors, separately for both depth bands and as a shared direction from mean flow. Run the shared scalar predictor in both coordinates of the new frame, then rotate its predictions back. Check vector norm and a 180 degree convention change. Measure all variants on the same documented axis.

## Measured

Reproduce all primary unweighted and shared slack two-clock scores before comparing. Primary reference is the shared slack forecast. To advance require lower mean paired 14-day RMS error, no worse last day and both directional missed-turn penalties, no single instrument over 5% worse, no fewer correct signed oppositions and no additional false alarms at 2 cm/s, separately in the original 14 and the later six. Show holding where available. Report changes to full vector error against the component-wise fit, sensitivity at 1 and 4 cm/s, adjacent support, axis and bin choice where supported. Do not promote on development data.

## Results

The median angular gap between layer axes was about 1.34 degrees. The two coordinate transforms preserved vector lengths to 1e−12 m/s. Repeating the calculation with a 180-degree reversal agreed within 5e−14 m/s after rotating back.

With a different axis at each depth, only 4 of the original 14 and 2 of the later 6 lowered their along-channel error. The joint reference had 509 and 203 false alarms. Separate axes produced 517 and 220.

Using one shared principal direction improved 5 of 14 and 3 of 6. The later instruments had 218 false alarms.

## Physics

The two depth ranges can point in different directions, but horizontal rotation of a stationary frame does little to explain the changes within a tide.

## Prediction

Neither principal-axis option delivered a general gain.

## Decision

Reject a stationary direction change as a solution. Keep the actual charted axis for scoring.

## Limitations

Development only. Reuse the same 20 opened NOAA survey clocks in cadence, current-transfer and projected-tide. Use 28 days preceding each issue to predict 14 days. Recover both components before averaging the same supported depth bins, no invented cross-channel current at USGS or the 27 seasonal issues without equivalent input. No DSM2 match for these vectors. Hold targets out of fits, no weather beyond issue, no new survey targets. This predicts sampled currents, not a water or salt balance. Opposing layers refer to different signs along the documented flood axis. Sensor rotation, missed bins and low speeds matter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-rotation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-vector-rotation-20261229.json)
