# How much water cannot leave through a passive outlet?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-gravity-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Even the lowest sampled receiver level leaves substantial water below a purely passive outlet.

## Question

On the mapped storage curve, how much of the inferred decline is below the lowest sampled receiving level even with an unlimited one-way outlet?

## Method

Use archived BEN hourly spot levels and independent fitted levels on each training half in the three historical intervals. Use the exact acquisition times and a fixed UTC minus eight clock convention. Repeat after moving the clock one hour either way. Count open intervals, gaps and the largest gap. Use no interpolation to claim coverage.

Give a hypothetical passive path its best sampled receiving level for the whole interval and zero friction. At that minimum, compute the volume above hydraulic equilibrium and the volume below it. Integrate the ideal lift work for the latter with the exact storage curve. Repeat with a local tailwater 0.30 and 0.60 metres lower, then solve for the shift needed to finish entirely by gravity. Also allow unobserved hours to have arbitrary levels with finite 300 and 780 cubic feet per second caps taken only as engineering comparison scales.

Test conservation, zero and equal levels, a synthetic constant basin area, translation invariance and bounds for arbitrary gaps. Treat a second gravity path, infiltration or evaporation as possible competing terms.

## Measured

Report minimum passive shortfall, gap sensitivity and ideal work conditional on the removal reaching that receiver. These do not estimate actual pumping.

## Results

Keeping BEN at its sampled minimum for the whole interval leaves 11.75–12.23 million m³ unexplained for 21 March to 6 April and 8.85–8.86 million m³ for 6 to 22 April.

Allowing 74 missing hours in the latter interval to empty at a comparison ceiling of 780 ft³/s with arbitrary favorable head still leaves about 2.97 million m³. With no unsampled lows, the local receiver would need to be about 0.78 m lower to finish at the last fitted water level.

If all the remaining water crossed the same receiver at its sampled minimum, even ideal lifting would average about 21 kW for the later interval. This calculation excludes friction and equipment loss.

## Physics

Gravity discharge cannot lower a well-connected basin below the receiver without another pathway. A falling tide or a lower remote waterway can change the result.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Require site-specific tailwater levels and an outlet survey before specifying a passive boundary or interpreting the work as pumping.

## Limitations

A point gauge can miss low tides. Its datum, position and sampling cannot establish local outlet conditions. Actual work could be lower if water leaves by other paths.

BEN is not the outlet. Short tidal minima between samples, unknown ground elevations and losses to the ground or atmosphere remain possible.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:35:07.015705+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-gravity-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-gravity-20261230.json)
