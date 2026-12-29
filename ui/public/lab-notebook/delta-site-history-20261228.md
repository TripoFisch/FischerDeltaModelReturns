# Should a local gauge earn the right to override a transport result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-site-history-20261228.html) · Delta salinity · 2026-12-28 · completed

Previous local failures did not reliably predict future ones.

## Question

A single attenuation shared across locations helped many sites but damaged others. Different mixtures of flow and tide suggest different responses.

## Method

Use only prior fully elapsed station-starts to estimate the station-specific coefficient on modeled change from issue hold as in delta-forecast-components. Compare the clipped mean slope with an alternative using the largest clipped slope of all prior starts, requiring agreement to reduce any gain. Require at least two eligible prior starts. Separately predict a local gauge when every prior forecast lost to holding, using the more conservative slope. Leave others at the original prediction. No manual selection or reading from future starts.

## Measured

Apply delta-forecast-components. Report largest gain and loss. Require at least 97 wins and zero new errors over the 5% ceiling. No claim about sites excluded from training and no change to transport.

## Results

The individual, unanimous and previous-loss rules won 107, 108 and 103 out of 231 against holding. Mean relative errors declined 1.11%, 3.18% and 0.70%.

The worst increases across time windows reached 646% at Doughty Cut and 551% at Rough and Ready Island. None changed the matched QUAL predictions.

## Physics

The available history was too short to identify a stable station response.

## Prediction

The timing of a real change can differ from a station's earlier pattern.

## Decision

Reject the three history-based point adjustments.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the three history-based point adjustments.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-site-history-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-site-history-20261228.json)
