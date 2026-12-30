# Does the level change persist away from bridge surfaces?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-separation-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

After excluding all three crossings, one flight still sees about 45 cm of separation. The other lacks enough clean measurements.

## Question

Can the two western survey strips see a change across the whole Main Street and rail corridor after excluding returns that may have come from transport structures?

## Method

Treat the independently mapped East Main Street and Sierra railway together. Omit the entire interval between them, extend the exclusion 40 m outward on both sides, and omit 40 m either side of Interstate 5. Keep only cells with at least two water returns and no ground or ignored ground. Also test requiring three returns, a within-cell range no greater than 0.10 m, and no non-water returns. Keep only projected columns with samples within 200 m of each edge on both sides, and repeat within 300 m. Test simultaneous 250 m upward and downward shifts of the corridor on the already-cleaned samples.

Independently list all direct USGS survey visits used for the width checks. Estimate mean velocity only from the reported component flow and measured area, and its kinetic head for an ideal conversion using gravity 9.81 m per second squared. Require channel location, date and section support before connecting these values with observed conditions at either structure. Check whether the direct survey dates or a station-supported image coincides with the laser acquisition.

## Measured

Require a median drop over 0.12 m on both strips, at least 20 paired ten-metre columns per strip across both support screens and weaker changes away from the combined corridor before considering a resolved step. Do not infer a loss coefficient, the timing of a flood or a new hydraulic pathway.

## Results

Excluding the road and rail corridor, 40 m margins and the interstate leaves 26 common columns on the first flight and two on the second within 200 m. Median differences are 0.450 and 0.400 m respectively.

The stricter test requires three consistent water returns, no other return classes and at most 10 cm spread. It retains nine and zero columns. The first-strip median stays 0.450 m. At the 300 m check it is 0.460 m across eleven columns.

The 14 field visits contain 20 measured section components, including named road overflow and a bridge. Velocities from flow divided by area range from 0.054 to 1.707 m/s. The largest corresponding velocity head is 0.148 m. No field transect or registered Landsat overpass coincides with the flight date.

## Physics

A height difference survives conservative exclusions on one strip. The noncoincident velocity scales cannot explain it uniquely or determine a loss coefficient.

## Prediction

The strictest second-strip test has no valid comparison. This is evidence to target another survey, not evidence for a calibrated forecast.

## Decision

Retain separate upstream and downstream level observations as the next priority. Do not add a barrier or assign one stage to the entire area based on this event.

## Limitations

This is a post-inspection test of sensitivity to surface contamination. Sections measured at other times provide velocity scale only. Overlapping laser strips share the same event and data processing.

Velocity head is a dimensional comparison using the mean component speed and gravity. Energy loss needs simultaneous upstream and downstream sections, geometry and flow.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:16:52.076181+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-separation-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-separation-20261230.json)
