# Does changing the number of dots change where a spill travels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-parcel-rng-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Pausing the clock to watch the water changed where the simulated spill went. Giving the moving dots their own random numbers kept every tested parcel in the same place across all display settings.

## Question

Does a fixed physical network release follow identical paths when only the display particle count, drift or a visual handoff changes?

## Method

Create a fixed seeded branch and a mixed pool. Replay at identical clocks with no visual markers, different counts, frozen drift, renewal and incoming ambient markers. If any physical result changes, separate the random streams and repeat using the same spill conditions.

At second 120 either leave the view alone, run 15 frozen one-minute steps with or without tidal averaging, or accept incoming markers. At second 420 compare against both no markers and a repeat with 32 markers. Include a physical arrival at the fork.

## Measured

Record channel and pool choices, exact positions, physical random state and the mass ledger. Require exact agreement across presentation settings, conservation and unchanged no-marker behavior.

Compare the subsequent physical draws using a copy of the generator. Check exact mass conservation, unchanged marker counts, and visible marker motion with a frozen clock.

## Results

With 32 dots already visible, 15 minutes of animation with the physical clock stopped changed 392 of 1,025 final parcel records at a fork. With dispersion it changed all 1,025 positions or outcomes. In a pool it changed 305 of 1,024 records.

The pool kept between 23.05% and 24.71% of the mass depending on the display. The total mass still balanced. After the correction every display choice left the same 23.63% in the pool as the run without dots.

Before the correction all 15 comparisons against no dots failed. Afterwards each had zero differences in final positions, fates and mass. All physical balances and sampled random sequences matched. The dots still moved and all 63 network regression tests passed.

## Physics

The moving dots show flow and carry no pollutant. Sharing their random draws with the spill let the display alter which channel each parcel entered or when it left a pool. Both kinds of particle now use the same water and routing laws with separate random streams.

## Prediction

No field forecast, measurement comparison or competing model was scored.

## Decision

Retain the separation in local network code. Keep the original spill seed and the controlled repeatability test.

## Limitations

These are synthetic network examples with a fixed water record, seed and physical step sequence. They identify a repeatability defect. They cannot measure a systematic field bias.

The controls compare the final record of every parcel across display choices. Across software versions the no-dot comparison uses channel and pool counts, water mass and subsequent random draws. A different time-step schedule, other solvers and a deployed browser were outside the test.

## Reproduction

Follow tools/validation/delta_parcel_rng_20261230/README.md for the earlier and corrected release tests. The included verifier checks the comparison table and can compare it with fresh test logs.

## Record history

- 2026-12-30 · Registered after reviewing a shared random generator in the network code and before executing any comparison.
- 2026-12-30 · The first release test failed all 15 checks. An expanded comparison against the same marker count also found different outcomes. Assigned a separate generator to the markers and repeated the same cases. All passed, including the broader network tests, formatting and strict Clippy.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-parcel-rng-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-parcel-rng-20261230.json)
