# A channel route check at Sunrise Club

See [the original bank study](western-links.md) for all imagery,
projections and terrain receipts. A 2022 overhead view was compared
with a static 2025 surface made public in 2026. Neither source gives
a submerged bed. The route shown by pixels is only a hypothesis for
the horizontal alignment. The project has not verified a thalweg,
private gate, bypass flow or duty cycle here.

The existing channel line sometimes cuts across the inside of a
curve. To check that, I marked 33 positions down the visible center
of water on the three 800-pixel views. I fixed these positions before
computing any alternative route. The choice of photographs was
informed by the earlier transects, so it cannot give an independent
random estimate of regional map accuracy. Photograph index 0 shows
the corner on 476, 1 is the branching area and 2 the hairpin on 479.

Use `western_path.py` offline in the original study environment.

```sh
for c in 476 479
do
    for method in original center broad linear
    do
        python -Bu western_path.py "$c" "$method"
    done
done
python -Bu western_path.py collect
```

Every route begins at the original model junction. Where it does
not fall on a low pixel, choose a nearby accessible center cell
within 35 m. Rank by distance to the junction plus the local cost
of one more step. Test four-neighbor access between the selected
pixels. The minimum-cost path allows eight-neighbor moves including
diagonal motion through open ground. A diagonal cannot cut the corner
of high or missing ground. Use the lower bound of direct metric
distance in A* and the mean traversal cost of both adjacent cells.
Edge distance comes from a Euclidean transform in overlapping strips
wider than the maximum modeled corridor. Half the assigned width
divided by available clearance penalizes pixels near a bank.

Compare the full physical path and existing route at the marked
positions. The reported pixel-path length excludes the short end
connections. It also contains stair-step excess from discrete
directions and may overstate actual channel length. It is never
substituted into the hydraulic length. Use the original width-scale
smoothing on the full line including both ends, projecting to
NAD83 UTM Zone 10, with the median hydraulic width at +1 m as one
interval. Determine whether each photographed stretch has a turn
over half a radian under every test. One sample near that lower
bound does not demonstrate that flow separation must occur.

The angular proxy sums the squared sines of neighboring direction
changes. This dimensionless screening measure is sensitive to
sampling scale. It cannot measure velocity head, friction or
the actual energy loss coefficient. A later experiment must state
how double counting the baseline roughness is tested.
