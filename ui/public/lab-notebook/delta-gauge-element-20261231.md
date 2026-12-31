# Which Delta channel supplied each gauge comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-gauge-element-20261231.html) · Forecast verification · 2026-12-31 · completed

At Prisoners Point both models use the channel supported by the map. At Montezuma Slough both now use the slough side of a gate. The historical score includes earlier forecasts from the intake side.

## Question

Did the modeled channel change, did a gauge move, or did the channel numbering change?

## Method

Replay the station finder across 19 reaches on both December 31 grids. Verify displayed values against the recorded channel and compare channel order with six earlier inventories.

Trace all Delta assignments in the frozen forecast ledger and compare the 24 paired launches at each scored station. Verify the archived CDEC station pages and separate the older gauge register from the active salt restart.

## Measured

43 station pages, 4,359 shared assignments, 59 current checks per model and the 67,679 paired scorecard comparisons.

## Results

Prisoners Point uses array slot 41, which means channel 42. The sensor location is 222 m from that channel. Channel 41 in the disabled analysis is over 1.3 km away.

Both models switched Montezuma conductivity from slot 492 to 483 on the December 26 cycle at 21:15 UTC. It was published at 22:11 UTC. All 2,243 Montezuma comparisons on the earlier scorecard retain the old slot.

Holland Cut changed before the paired forecasts began. Among all 30 scored records only Montezuma differed from the latest slot. Each model reproduced its own 48 displayed Delta values.

The two grids have the same ordering for all 551 common channels. Sturgeon adds two channels at the end. All 41 comparable CDEC coordinates agreed with the configured coordinates.

## Physics

At the Roaring River gate, choosing the nearest line would sample water from the controlled intake. The registered slough channel lies about 39 m from the station.

## Prediction

This test checked which forecasts were compared. The effect of the corrected Montezuma assignment on full two-week performance still needs later observations.

## Decision

Keep both current mappings and preserve the historical scores. Before enabling the older analysis, verify sampling distances at Prisoners Point and Grizzly Bay, guard the inactive path and separate evaluation gauges from all forecast starts.

## Limitations

The ledger preserves the original slots. Earlier physical channel identities rely on the common ordering of the available inventories. A separate geometry file was unavailable for each historical start.

One set of station coordinates cannot establish whether a sensor moved in the past. Agreement between models cannot rule out a common location error.

## Reproduction

Run the five mapping regressions in the study. The README describes the full replay with the frozen publications, archived station pages and read-only store.

## Record history

- 2026-12-31 · 10:05 UTC · Registered the mapping audit. SHA-256 d5863bfba1484e22f4e546473e5636ce9a77d5e682cb2a0f0abd291e479ca8b7.
- 2026-12-31 · Keep both current mappings and preserve the historical scores. Before enabling the older analysis, verify sampling distances at Prisoners Point and Grizzly Bay, guard the inactive path and separate evaluation gauges from all forecast starts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-gauge-element-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-gauge-element-20261231.json)
