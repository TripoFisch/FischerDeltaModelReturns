# Can we tell slack water from a closed gate at forecast time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-edge-20261231.html) · Forecast scoring · 2026-12-31 · completed

At the November launch, nine consecutive low flow samples ended a previously strong current. The current inference rule would have shut the gate at exactly the archived time. All the available sample phases agreed, but these readings were retrieved later. The real issue-time decision remains unknown.

## Question

Did a short low-current run or a missing report end an otherwise credible open period at the last available hour?

## Method

Open only the immutable November package and examine the 72 hours ending at each permitted start. Check CDEC discharge, identifiers, retrieval times, sampling cadence, missing reports and configuration. Separate issue-time availability from later data stamped before issue.

At each final clock and earlier cutoffs replay the existing gate classifier. Compare two alternatives using only measurements dated through that cutoff. One keeps an established open period through a possible slack. The other also looks for a similar low current nearly one lunar day earlier.

Test the archived cadence and each exact hour phase separately. Compare prior decisions with logged operations under civil and standard clocks. Retain false openings, false closures, missed readings and abstentions. Check abrupt closure, tidal reversal and sparse telemetry on synthetic data.

## Measured

Delivery by issue time, sample spacing and gaps, strong-flow age, wrong openings and closures at sampled clocks, abstention and sensitivity to the hourly phase.

## Results

None of the six starts had a verified timely receipt in this snapshot. Earlier starts contained 70 to 73 hourly reports. November 19 contained 289 quarter-hour samples, all retrieved roughly 153 to 177 hours after issue. No as-of forecast skill can be calculated.

On the later-downloaded November series, the last strong current was 135 minutes before launch. Nine weak samples followed without a gap. The existing rule first returned closed at 10:00 UTC, two hours before launch. Whole-hour sampling produced the same change time. The other hourly phases also ended closed, with changes 15 to 45 minutes later.

The operator history showed open at all six launches. At the 356 earlier stable civil-time cutoffs on the stored cadence, the existing rule falsely closed 77 times. The grace alternative removed those false closures but falsely opened eight times and abstained twice. The tidal alternative falsely opened twice and abstained 44 times.

On the comparable whole-hour series, the existing rule falsely closed 37 times on 236 stable cutoffs. The grace alternative still falsely opened eight times. On synthetic data it delayed recognition of a sudden real closure.

## Physics

A gate carrying a reversing tide can show weak current during slack. A rule that uses a later strong reading to connect earlier strong flows cannot do that at the end of its record. A missing report, a genuine closure and an incomplete tidal cycle deserve different treatment.

## Prediction

The November transition can be reproduced without a missing sample. That is consistent with a live-edge error. It does not prove these particular readings drove the original archive. The September sampling-time replay also closed despite an open archived setting.

## Decision

Keep the recorded gate and the operational classifier unchanged. Preserve timely raw receipts and compare the live status with a direct gate position before adopting a correction.

## Limitations

All measurement values here are from later retrievals. The stored timestamp may refer to a revision. Its absence at issue does not prove that no earlier reading existed.

Earlier cutoffs share observations. Only 22 stable civil-time cutoffs were logged closed. The comparison does not validate a replacement gate controller.

## Reproduction

Use live_edge.py with the archived database as in reproduction.md. Repeat the cutoff, phase and synthetic checks. Never supply rows fetched later to a genuine issue-time decision.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the recorded gate and the operational classifier unchanged. Preserve timely raw receipts and compare the live status with a direct gate position before adopting a correction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-edge-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cross-channel-edge-20261231.json)
