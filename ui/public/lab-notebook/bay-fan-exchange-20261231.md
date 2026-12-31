# Can water move across triangle edges without losing the channel current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-fan-exchange-20261231.html) · Forecast verification · 2026-12-31 · completed

Letting a correction move through connected cells helped near Martinez. The same rule worsened the ebb current at Southampton. The cross-site test failed.

## Question

At measured channel margins, does allowing water to cross internal mesh sides improve local current predictions while preserving every cell’s water balance?

## Method

Use the frozen Bay current layers archive from 20 June to 16 December 2026 with the original quality, vertical profile, sideways range, sampling times and depth reference. Keep the source and Sturgeon versions separate. Check the published linear interpolation and log-profile scores before evaluating any candidate. Mark both halves as previously examined. No meter reading may determine a velocity correction, side choice, radius or parameter.

Take the whole fan of triangles touching the three corners of the meter triangle. On each triangle, sample the verified 4 m BlueTopo bed with the previous transformed quadrature, at 16 and 32 points in each direction. Record coverage and retain the 95 percent requirement per triangle. If a triangle would dry at any vertex or fails that survey requirement, exclude it, keep only the connected component of the target and impose zero added normal transport along the resulting boundary. Keep supported areas and depth unchanged. Require at least one interior edge and, for any free vertex model, at least one interior vertex.

Compare three hypotheses using a common preferred perturbation and no station-specific parameters. First, allow exchange in opposite directions along a shared side but keep its net transport fixed. Then allow redistribution of total side transport within the fan, without changing the total into any cell. Finally test whether momentum takes time to adjust after a reversal. Use continuous quadratic streamfunctions with zero boundary trace. For the first trial fix vertex values at zero. For the second include the interior vertices. Fit the rotated gradient by least squares in the reference water-depth energy metric. The requested velocity change is proportional to the square root of surveyed depth divided by modeled depth relative to its water-volume-weighted mean over the whole fan. Apply this factor to the time-varying linear velocity and depth fields. Keep unsupported survey samples at zero perturbation. For the third alternative relax the second streamfunction toward its instantaneous value over the linearized bed-drag time H/(2 Cd |U|) using the fan mean water depth, volume-weighted speed and the roughness-integrated drag formula already used in the split experiment with 1 mm roughness. Use the sampled two-hour interval and an exponential step, starting at zero. No local depth or direction may be estimated from a gauge residual.

Check transport analytically on all edges using shared values and independently using mid-edge normal components. Require no net storage changes, no outward boundary perturbation and no jump in the normal component above 1e−9 m²/s, or cell discharge imbalance above 1e−8 m³/s. Require no change on a uniformly scaled bed. Report default-bin vector RMS error in cm/s at Martinez, Southampton, Oakland Outer and Oakland Inner, early and late, ebb, flood and reversal, alongside the same calculation for the NOAA historical source. Repeat at the pier where the instrument has lateral range. Use the earlier paired block procedure. Retain a research candidate only if it improves the Sturgeon linear control overall and in both halves at both northern gauges, does not worsen either Oakland control by over 5%, and is stable to the quadrature change. No new forecast skill claim. These patches are independent prototypes and cannot be superposed as a global field.

## Measured

Vector RMS error and paired block uncertainty at four current meters, in cm/s.

Largest normal-transport mismatch and per-cell volume balance, survey support, and sensitivity to meter location and quadrature.

## Results

The unchanged controls reproduced the prior results at all four instruments. The patches used 11 to 15 triangles at a time and all passed the water balance tests. The largest added imbalance was 2.82 × 10⁻¹³ m³/s or smaller. The 16 and 32 point quadratures gave the same direction of change.

At the Martinez range bin the Sturgeon linear control missed by 28.33 cm/s. The fixed-vertex exchange, free-vertex exchange and lagged response missed by 24.67, 25.19 and 25.16 cm/s. The first reduced error in both halves and at the pier. The same geometry on the raw NOAA historical field still did better at 23.95 cm/s.

At Southampton all three alternatives failed. The first changed overall error from 14.23 to 16.54 cm/s. Flood improved from 13.09 to 12.10, but ebb deteriorated from 15.40 to 20.38. Allowing a delayed response reduced that ebb error only to 19.13.

The fixed-vertex method changed Oakland Outer from 18.99 to 19.16 cm/s and Oakland Inner from 12.78 to 12.15. Delayed momentum improved the outer result to 18.86 and worsened the inner to 12.99. Each comparison uses the same measured pairs.

## Physics

The shared streamfunction can change velocity at an instrument while preserving continuity on every face. The opposite flood and ebb responses at Southampton suggest a depth multiplier alone misses a directional effect. The test cannot separate density, wind and upstream asymmetry.

## Prediction

This historical reconstruction improves some local currents but loses the cross-site comparison. No independent forecast has been evaluated.

## Decision

Reject all three as operating corrections. Preserve the balance and control checks. Separate the slow background current from the alternating tide, then test whether unresolved lateral shear should constrain the correction.

## Limitations

Historical depth-average reconstructions are not forecasts. The archived NOAA field has been coarsened.

The Martinez pier instrument looks sideways. Its orientation and separation from the shelf break are uncertain.

## Reproduction

Follow the earlier bay-current-layers protocol for the archive and 4 m tiles. Add this study directory, bay_current_layers_20261231, bay_exchange_20261231 and the project Python package to PYTHONPATH. Run extract.py MESH_HISTORY PRIVATE_FILE then evaluate.py LAYERS_CACHE PRIVATE_FILE NEW_JSON. The archived vectors, survey tiles and mesh must be the same.

Run pytest test_fan.py. Check the stored per-period errors, paired block intervals, survey coverage and the budgets for both source versions in scores.json.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Closed all three transport comparisons after checking the four paired controls and the pier sensitivity.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-fan-exchange-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-fan-exchange-20261231.json)
