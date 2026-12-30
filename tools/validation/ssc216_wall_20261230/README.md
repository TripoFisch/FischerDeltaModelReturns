# Effective bottom resistance from measured currents

The [current test](protocol.md) and [sediment transfer test](bed.md) are separate. The first checks how the lower half of an observed water column moves when the sampled mean tide is known. The second carries the corresponding resistance into new full-network sediment replays without using measured currents as future model input.

## Velocity

We use the exact acoustic support of the [earlier current study](../ssc216_watercolumn_20261230/README.md). Re-reading its frozen files must reproduce all its counts and displacements. The three sensor stations are upstream of Benicia. Only six station-months of acoustic data have enough coverage. The time series covers selected acoustic bins rather than a complete measured cross-section.

The harmonic fit estimates both tidal components simultaneously with an intercept and keeps missing rows missing. A positive phase is an earlier lower current relative to the sampled mean. A sign difference at one harmonic does not establish the timing of actual reversals. For each qualified record the first fortnight sets the root mean square current scale and the second fortnight checks the response. A complex-amplitude error combines phase and amplitude. The table of mean errors weights each site-month once. The same observed lower values contribute to the reference mean, which makes this a test of vertical structure conditional on that mean.

For constant vertical viscosity, impose zero shear at the surface and allow the velocity right above the unresolved lower layer to equal a length times the velocity gradient. The effective length in units of depth is b. Zero b is the no-slip reference. For a normalized height z above the bed the steady speed divided by the column mean is (b + z − z²/2) / (b + 1/3). Integrating the lower half gives a deficit of 1 / [8(b + 1/3)]. One alternative matches that deficit to the logarithmic velocity profile and the other matches the depth-average mixing coefficient. The same two values were used at every site.

## Transfer to erosion

Read the [unsteady sediment guide](../ssc216_phase_20261230/README.md) for the common controls. The post-issue correction uses the causal transient only. Static drag still comes from the hydraulic solver. The effective resistance changes the near-bed response to acceleration. This is a simplified wall law. It does not imply a moving solid bed or a measurement of the bottom stress.

The response at the sediment bed is the original no-slip response F divided by 1 + b F. The expansion in relaxing modes uses positive weights. The final mode accounts for the remaining first and second moments. The derivative and one-component calculations provide independent lower-cost comparisons. Wall names in the report include log or eddy for the resistance, followed by lead for a derivative, one for one relaxation or a mode count. The profile comparison covers two frequencies and the numerical test spans four nondimensional frequencies. Skill in one component does not establish a correct total momentum balance.

## Offline reproduction

Start with the [profile archive environment](../ssc216_watercolumn_20261230/README.md) and the [phase replay](../ssc216_phase_20261230/README.md), including existing MODEL outputs, ST, PROFILE, RAW, PH and OUT variables. Keep ST as new private scratch. The original source receipts must match.

~~~sh
V=tools/validation
WA=$V/ssc216_wall_20261230
export PYTHONPATH="$WA:$PH:$V/ssc216_watercolumn_20261230:$V/bay_bed_density_20261229:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$WA/check_wall.py"
python -B "$WA/wall.py" "$PROFILE" "$RAW" "$OUT/wall.json"
cmp "$WA/results.json" "$OUT/wall.json"
for day in 10-18 11-02 11-19
do
  python -B "$WA/response.py" "$W" "$MODEL" "$day"
done
python -B "$PH/verify_more.py" "$MODEL" "$OBS" wall "$OUT/bed.json"
cmp "$WA/bed.json" "$OUT/bed.json"
~~~

The response runner checks the recorded velocity decision before starting. No velocity harmonics are read into a sediment simulation. Both stages use the offline controlled inputs. None of the data establish receipt at a live forecast deadline.
