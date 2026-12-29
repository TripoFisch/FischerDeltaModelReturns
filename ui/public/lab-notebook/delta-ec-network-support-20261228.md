# How far can a gauge describe water on connected reaches?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-network-support-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Between 17 and 32 channels met the measurement requirements and 16 to 29 supplied a nonzero discrepancy.

## Question

The previous restart used a small subset of gauges. How many other input stations have a persistent disagreement over one tide after accounting for the existing initialization?

## Method

Audit the allowed input sites only. Work on the 25 hour model channel means and matched historical conductivity using the original coverage, plausibility and 3% or 5 µS/cm dead band. Subtract any existing channel-mean correction. Diagnose stability separately across the two halves of the tide. Use no excluded site during initialization. Build a graph only from tidal and river connections represented by the original channel incidence. Record disconnected sites and duplicate support.

## Measured

A larger error or multiple observations on the same channel cannot by themselves justify a change. Check that the unchanged case reproduces the original and screen over all starts.

## Results

The 35 allowed instruments provide 34 distinct reach identities. The full history, value and plausibility requirements kept 25, 32, 31, 32, 32 and 17 channels in date order.

After accounting for the existing restart, 13 to 26 channels had a common signal through both half tides. The null repeated all original forecasts exactly.

## Physics

Each degree of freedom is a reach, with two instruments on the same channel combined. The eight excluded station records enter scoring alone.

## Prediction

Coverage is uneven and does not establish transfer from an instrument to adjacent water.

## Decision

Keep the eligibility and repeated-tide diagnostics.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the eligibility and repeated-tide diagnostics.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-network-support-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-network-support-20261228.json)
