# Which part of the tide causes the Turner Cut current error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-constituents-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The twice-daily tide accounts for most of the Turner discharge discrepancy. Neither a single delay nor a single storage time explains all the measured frequencies.

## Question

Is the early current a general clock shift or does it differ across daily, twice-daily and faster oscillations?

## Method

Project matched currents onto fixed daily, twice-daily and higher frequency components. Check the contribution of the twice-daily group both before and after the faster terms.

Use the primary lunar tide to infer a time constant and the corresponding attenuation. Check whether this response or a uniform delay explains the other components.

## Measured

Use seven open histories and independent velocity and flow comparisons, with four neighboring station controls. Reject a mechanism when two or more components miss the declared timing or amplitude tolerance in most periods.

## Results

The unique twice-daily contribution represented 60 to 67 percent of squared Turner flow error across the seven periods. Both simple responses failed the broader checks.

In October the principal lunar discharge amplitude was 56.29 cubic metres per second measured against 77.39 simulated. The measured tide was 82.7 minutes later. A 99.4-minute storage time matched that amplitude within 5.4 percent but missed the two daily components by 28 to 34 minutes.

## Physics

A clock offset shifts all frequencies by the same number of minutes. A single dissipative storage response attenuates faster oscillations more and has a frequency-dependent delay.

## Prediction

The exercise diagnoses differences in archived tides. It does not provide a timing correction.

## Decision

Retain both failures. Test physical branch storage and routing against more than one tidal frequency.

## Limitations

About two weeks of data limit separation of nearby frequencies. A fitted response at one frequency cannot establish a physical storage volume.

## Reproduction

Run review_velocity.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · Both a rigid timing shift and single storage response failed across frequencies.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-constituents-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-constituents-20261230.json)
