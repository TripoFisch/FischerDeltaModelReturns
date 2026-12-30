# Do neighboring gauges support a clock offset at Turner Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-offset-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Turner water-level timing changed by nearly an hour relative to five neighboring gauges. Neither the current records nor the simulated water levels showed a similar change.

## Question

Does the large observed stage difference with Rough and Ready Island coincide with an abrupt station-specific timing change across the November clock transition?

## Method

Compare the same 745-minute tidal component on absolute UTC clocks. Reference each station to the median of five neighboring levels. Compare the five August to October histories with the two November histories.

Separately test the effect on paired level differences of taking readings an hour earlier or later. Test Turner alone, its neighbor alone and both together without changing the reference.

## Measured

Use exact unflagged times from the established CDEC archive with at least 75 percent paired support. Report tide timing, amplitude and centered level differences on their common hours.

## Results

Turner stage led the nearby median by 68.55 minutes before November and 10.34 minutes in November, a 58.22-minute change. The modeled lead changed from 3.81 to 4.40 minutes. Each neighboring station changed by less than eight minutes relative to the median.

Turner discharge and velocity changed by 11.60 and 11.85 minutes relative to the panel. Their timing does not support a shared one-hour change. Using the Turner level labeled one hour earlier reduced the October 18 disagreement with Rough and Ready Island from about 14.3 to 2.0 cm.

## Physics

A wrong clock at a single gauge would change its apparent lag relative to nearby sites across the clock change. A shared river timing change should affect several stations together.

## Prediction

This is a stage quality warning. It does not explain away the reported discharge discrepancy.

## Decision

Retain the original timestamps. Check the apparent stage-only offset against the meter rating before interpreting pressure differences.

## Limitations

The seven periods do not include the actual time transition. A seasonal coincidence and improved alignment cannot establish the clock setting at the sensor. Other stations are separate parts of a moving tide.

## Reproduction

Run review_gauge.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · The Turner stage alone showed a near-hour timing change relative to the other water levels.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-offset-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-offset-20261230.json)
