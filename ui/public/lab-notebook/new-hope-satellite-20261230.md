# Does New Hope look dry from space on the same dates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-satellite-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Clouds and unusable pixels left only 11 New Hope cells with adequate satellite coverage across the initial three dates.

## Question

Does real satellite evidence support a broad absence of floodplain water in the November replay, or are some patches submerged?

## Method

Check tile 10SFH over New Hope and West of Snodgrass. Request the two lowest scene-wide cloud-cover Sentinel-2 L2A acquisitions on distinct dates in each of two partitions, 12 November 08 UTC to 19 November 12 UTC 2026 and the interval immediately after through 3 December 08 UTC. Record missing scenes. If none are available use the eight prior shoreline scenes only as separate seasonal context.

## Measured

Intersect each real ground cell footprint with 20 m scene-classification pixel centres. Count classes 4 and 5 as clear land and 6 as water. Discard other classes. Require at least half a cell footprint with usable labels to score the majority, with a second count for at least 90 percent water. Report local water labels, cloudy omissions and seasonal context separately.

## Results

Only 14 November was available before issue. The two selected later dates were 19 November and 1 December. All 11 usable New Hope cells were on 14 November and none had a majority water label.

West of Snodgrass had no usable cells among 225 cell dates.

## Physics

Scene-wide cloud estimates cannot guarantee a clear view of a particular floodplain.

## Prediction

No independent forecast skill comparison. No scorecard change.

## Decision

Withhold field validation and test the remaining acquisitions without changing the acceptance rule.

## Limitations

The November 2026 issue is a retrospective diagnostic only. No protected periods or production data are used. Fixed terrain and synthetic forcing cannot demonstrate flood prediction skill.

An unseen cell is unknown. A clear 20 m label cannot measure water depth or distinguish floodwater from irrigation.

## Reproduction

Run satellite.py with one cache argument. Check scene IDs, clear support and labels separately by block.

The replay guide lists commands, inputs and source restrictions.

## Record history

- 2026-12-30 · Registered the question and checks before evaluating this candidate.
- 2026-12-30 · Completed the private controls and preserved the evidence and limitations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-satellite-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-satellite-20261230.json)
