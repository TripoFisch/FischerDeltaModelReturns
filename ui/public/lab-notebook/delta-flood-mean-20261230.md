# Do we count the previous flow twice at a tidal opening?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-mean-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Two alternative timing rules helped at five-minute steps but caused large discharge spikes at one minute. Shortening the ordinary step improved agreement with a finer run.

## Question

Can we use the predicted mean flow once and recover the timing of a shorter river step?

## Method

Compare a short-step reference at twelve common times against the ordinary rule, a fully implicit solve and an opening equation centered in time.

## Measured

Absolute storage and sampled peak errors, rise and fall, largest flow, convergence and water balance.

## Results

For 26 pulse configurations the ordinary calculation missed the short-step reference by 140.40 m³ at five-minute intervals, 33.97 m³ with one-minute steps and 11.76 m³ with 15 second steps.

At five minutes the fully implicit river lowered the difference to 107.45 m³. Matching the predicted mean at midstep lowered it to 119.34 m³. At one minute the sampled peak errors rose from 41.21 to 70.25 and 59.29 m³ respectively.

Both alternatives conserved water in all tests but produced peak absolute end flows up to 8.41 and 24.17 times the ordinary value. The worst case was an explicit grid in deep water with a prescribed outside level.

## Physics

Conservation alone misses oscillations. The alternative equations change how much of the earlier opening flow persists through a rising or falling water level.

## Prediction

This is evidence about numerical resolution. It cannot tell us which trajectory a real floodplain followed.

## Decision

Reject both timing alternatives. Keep the existing rule while testing shorter steps during fast changes.

## Limitations

The numerical reference uses the same solver at finer resolution. No field measurements or reserved dates.

## Reproduction

Run the paired checks described in the guide. The optional rebuild compiles the actual network modules with the same synthetic driver in isolated folders.

## Record history

- 2026-12-30 · Registered before evaluating the coupled trials.
- 2026-12-30 · Reject both timing alternatives. Keep the existing rule while testing shorter steps during fast changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-mean-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-mean-20261230.json)
