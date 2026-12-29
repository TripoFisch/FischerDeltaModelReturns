# Where does turning water lose momentum along a winding tidal channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bend-shape-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Both gentler turns and a sharp-corner threshold improved water timing and flow on all six dates. Neither reached the earlier all-turn result, and both lost a day-14 comparison against holding the last reading.

## Question

Should consecutive turns share the cost of changing direction, or should only the sharpest segments contribute extra drag?

## Method

Apply two alternative physical closures on the same mapped sloughs. Hold the cross-sections, boundary measurements, operating rules, restart and verification support constant. Require the result to hold when the centerline sampling origin changes.

## Measured

Error in the relative tide, National Steel discharge, all-channel conductivity and individual stations and time bands. Use the previous DSM2, last-reading and river-flow safeguards.

## Results

The unmodified timing error was 22.33 min and National Steel flow error 78.52 m³/s. Spreading the turns gave 21.16 min and 73.03 m³/s. Charging only sharp turns gave 21.90 min and 75.36 m³/s. The earlier full bend case reached 21.02 min and 72.15 m³/s.

Across 233 station starts, mean conductivity RMSE fell from 433.93 to 428.57 µS/cm for spread and 430.87 for sharp. The earlier full bend gave 427.61. Averaging four sampling origins gave 428.70 and 431.27. The wide improvement did not depend on the initial cut location.

Across the 21 matched DSM2 QUAL pairs, spread won 16 and sharp won 15, up from 14. Mean errors were 851.76 and 852.16 µS/cm versus 853.08 before and 859.41 for DSM2. The two offset averages won 16 and 14.

Every arm dropped from 113 to 112 wins against holding the last reading on day 14. The two spread variants also dropped from 96 to 95 of 231 over the whole window. Sharp raised the largest early error at Tom Paine Slough by 6.53%. The four-offset spread raised early error at Roaring River by 7.27%. Regional hydraulic checks passed.

## Physics

Resistance in the twisting slough affects the tide reaching National Steel. Excluding gentle bends or smoothing their effect weakened this response. That does not settle the magnitude of the physical bend loss.

## Prediction

These matched historical replays improved the average hydraulic and conductivity scores. All four failed a registered local or persistence safeguard.

## Decision

Reject these variants for transfer. Retain the original full-turn control solely for separate registered combinations.

## Limitations

The width and curvature represent a simplified centerline. An empirical bend proxy cannot resolve flow separation, bank erosion or the complete cross-section. Historical failure dates are known.

## Reproduction

Follow joint-guide.md. Calculate turning_costs.py and freeze the case inputs. Run combination_cases.py with spread, sharp, spatial and steep on every date. Run combination_scores.py turning.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all six trajectories for each of four turn calculations. All missed a salinity safeguard.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bend-shape-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-bend-shape-20261229.json)
