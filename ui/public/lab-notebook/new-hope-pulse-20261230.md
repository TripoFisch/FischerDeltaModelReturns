# Can the model admit water where the 1986 levee failed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-pulse-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Putting a breach at the nearest modeled bank changed three-day storage by nearly 25 million cubic metres relative to the eastern edge. Neither position reaches the documented failure.

## Question

Can we represent the documented side of the breach on the present grid without inventing a permanent opening?

## Method

Compare conditional single-face and adjacent opening experiments with a closed boundary on the modern terrain.

## Measured

Check storage, wetted area and net transfer through the boundary at actual gauge times.

## Results

The first 71 hours from midnight on February 20, 1986 contained 65 valid BEN readings. We stopped before a seven-hour gap. After the gauge datum correction the imposed levels ranged from 3.091 to 4.670 metres. The closest modeled bank stayed dry at its intact 7.289 m crest.

Opening one computational face to its local floor at the nearest existing bank stored 68.86 million cubic metres after those 71 hours. It wetted all 3,024 cells. The eastern terrain edge stored 43.94 million and wetted 2,896. Delaying that opening by 12 hours reduced storage to 28.04 million and wetted 2,611.

Water remained nonnegative and the largest relative imbalance was below one part in a trillion. This short interval did not coincide with a usable satellite observation. Later images cannot select a breach width or start time for this test.

## Physics

The stage was prescribed at one interface. Changing the opening location changes the elevation and the route available to water. There was no source of pumping or rainfall in this isolated block.

## Prediction

The calculation tests numerical sensitivity. No observation establishes the historical volume in these first 71 hours.

## Decision

Reject automatic relocation to a nearby bank. Represent the missing ground and the time-dependent failure before using this event for hydraulic validation.

## Limitations

The assumed 99.9 m face is grid resolution. The historical width, timing and railway barrier sequence remain unknown. The BEN gauge gives a forcing scenario, not a measurement at the breach.

The original coordinate convention is preserved for this run. The separate raster check confirms the same cell and side for both choices after correction.

## Reproduction

From the repository root run boundary.py with the historical BEN hourly CSV and an output path. Check its hash and the terrain hash in results.json. The related event evidence and ground projection records identify the source series and corrected face distances.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Reject automatic relocation to a nearby bank. Represent the missing ground and the time-dependent failure before using this event for hydraulic validation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-pulse-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-pulse-20261230.json)
