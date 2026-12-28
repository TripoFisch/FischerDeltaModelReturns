# Which channel and direction represent each comparison gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/antioch-gauge-projection-20261227.html) · Delta salinity · 2026-12-27 · completed

Emmaton projects about 270 metres upstream of its model output. Sampling near the projected position improves estimated daily error in all four replays.

## Question

Do the assigned output distances agree with the station positions at Antioch and Emmaton? Is Jersey Point the same station on the two lists?

## Method

Before comparing scores use only the verified amber24/extract.zip geometry and current region station coordinates. Project ANH, EMM, SJJ, CSE and PCT onto the archived directed centerlines. Compare the nearest three channels with the actual checks, direction and sample distance. Treat SJJ as a separate location unless it can be linked to JER by evidence. Verify native endpoint order before interpreting flow direction.

## Measured

Report the cross-channel distance, fraction along the line, directed endpoint coordinates, station distance in model metres and any channel mismatch. Only interpolate adjacent probes at the projected fraction when both gauges and channel identities match, and check the effect on each event separately. Do not optimize station choice.

## Results

Emmaton projects about 270 metres upstream of its model output. Sampling near the projected position improves estimated daily error in all four replays.

On channel 495 the projected point is 1003 metres along the reach, 127 metres off its centerline, within the nominal 147 metre half width. Interpolating between probes changes daily absolute errors from 425 to 377, 542 to 461, 608 to 547 and 466 to 454 µS/cm.

Antioch moves only about 38 metres and gets slightly worse. Port Chicago moves about 2147 metres upstream and loses badly. No matching coordinates supported the CSE and JER substitutions. SJJ alone projects onto channel 83.

## Physics

The model channel directions agree with the map. The Emmaton sensor may differ from the intentional reference output at the end of channel 495.

## Prediction

Interpolated improvements require exact sampling and a check of reference identity.

## Decision

Keep the reference and gauge distinct. Check exact sampling before considering a change.

## Limitations

The first three replays use some later boundary information. The storm has 332 hours and gaps including the end at Port Chicago. All four use historical initial conditions. No matching two-week DSM2 conductivity series was available.

An overlay does not resolve the historical deployment, depth or lateral circulation.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the reference and gauge distinct. Check exact sampling before considering a change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/antioch-gauge-projection-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/antioch-gauge-projection-20261227.json)
