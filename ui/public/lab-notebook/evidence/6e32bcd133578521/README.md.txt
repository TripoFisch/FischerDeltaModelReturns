# Water around the island at Turner Cut

[Plan fixed before comparison](protocol.md) · [Pooled and station results](table.txt)

The island can reduce the amount of water passing the gauge without fixing which way the water goes. The best trial reduced root mean square flow error by 5.55% on the combined sample but disagreed in direction on 146 of 278 rising intervals. Keep the existing model. See also the [station timing study](../delta_turner_gauge_20261230/README.md) before interpreting small differences in level.

## What changed

Water moving from 140 to 26 passes the gauge in channel 172. Use the mean of the two original end flows Q to infer a driving head at each five-minute step. Write the head as M times the change in Q plus R times Q times its absolute value. M is length divided by gravity, area and 300 seconds. R is length times squared Manning roughness divided by squared area and hydraulic radius to the power 4/3. Preserve the ratio of rectangular to original wetted perimeter when changing a section. The equivalent pressure retains the old forcing and any error in it. This is a controlled response experiment.

At the issue keep the total Q, initially distributing the two arms in proportion to inverse square root of resistance. Solve both arm momenta together with a Newton step, including the common approach loss once in each complete path. Flow changes perturb water levels and currents in the surrounding 553-channel network. Use the linear tangent of drag at mean absolute current outside 172, implicit time stepping and half of each channel surface at each endpoint for storage. Hold boundary level corrections at zero. Eliminate the other flows and levels with a sparse factorization to obtain the two outlet pressure responses before each nonlinear solve. Compare the reconstructed free-node continuity residual each step. The new node within 30 has no added storage. Operations remain fixed.

* **identity** represents one original channel by two parallel arms with doubled inertia and quadrupled resistance and zero approach loss. **single** uses the mapped approach plus an area-weighted mean arm length with unchanged mean inventory and surface area.
* **scaled** uses separate [surveyed paths](../delta_turner_fork_20261230/paths.json) with area and width scaled to the original mean volume and plan area. **fixed** evaluates surveyed areas at the mean simulated stage. **moving** adds waterline width times contemporaneous stage above zero NAVD88 to each surveyed area. Simulated stage spans 0.70 to 2.53 m. Widening beyond the sampled banks is unknown. **volume** also matches original volume each step and original plan area. These inventory checks describe conveyance geometry. Storage in the correction remains in the original network.
* **ports** takes moving areas and connects the west branch separately along 30, allowing different level corrections. **west** also applies the background level difference from the original network. Both evaluate the projected connection and leave the inventory of 30 unchanged. A projection is not proof the channels meet there.

## What counted

At quarter hours add the through-flow correction and the endpoint storage rates interpolated to the original station distance. Add level corrections linearly along each channel. Compare the original stage samples after removing the mean error separately for each start and station. Stage units are metres, flow is cubic metres per second. Pool absolute and squared errors by reading count. Phase uses the median absolute lag of the paired 745-minute component over starts. The table reports the worst pooled station and quantity ratio relative to identity. The JSON summaries include counts of zero support, sign changes, conflicts with both flows above 5 cubic metres per second and raw biases. A missing measurement is never a zero error.

Use the unshifted [screened observations](../delta_turner_maps_20261230/README.md). Holding the last usable reading from the day ending at issue is a reference using observation timestamps. Availability at issue is unverified. No discharge hold is available for RRI and PPT. The marker groups and their original sign counts come from the [Vernalis test](../delta_heat_returns_20261230/direction.json). Gross passage sums absolute flow at equal time intervals. This is not net transfer. Changing the branch flows has not been coupled back to the marker. There are no new operational, competitor or forecast claims.

## Repeat

From the repository root, check the saved aggregate results with the Python standard library. The two manufactured flow tests also require the project dependencies.

```sh
D=tools/validation/delta_turner_transient_20261230
python -I "$D/checks.py" | cmp "$D/table.txt" -
PYTHONPATH="$PWD/$D:${PYTHONPATH:-}" python -m pytest -q "$D/test_transient.py"
```

To regenerate, use the project environment including the native module, NumPy and SciPy. Supply W containing the verified [water histories](../delta_mud_clock_20261230/report.json) and X containing season/09-18, turner station exports, [turnerfork arrays](../delta_turner_fork_20261230/README.md) and [heatreturns/pulse arrays](../delta_heat_returns_20261230/README.md). The replay script checks the original water fingerprint before deserialization. Use only trusted local inputs. The original private exports are excluded. Identical outputs were obtained in a second run in the same environment. Library or processor changes can alter roundoff.

```sh
export PYTHONPATH="$PWD/tools/validation/delta_turner_maps_20261230:$PWD/python:${PYTHONPATH:-}"
out=$(mktemp -d)
for day in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
    python "$D/run.py" "$W" "$X" "$out" "$day"
    cmp "$D/$day.json" "$out/$day.json"
done
python -I "$D/checks.py" "$out" | cmp "$D/table.txt" -
```
