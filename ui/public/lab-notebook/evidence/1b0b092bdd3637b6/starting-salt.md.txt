# Previous-tide corrections to the starting salt field

Follow the [main study](reproduce.md) with the standard Python transport library, no change to water or external inputs. Run from the present directory on the research guest. Keep the same cached state, gauge order and recent history. Temporary files are private. The public receipts preserve source identifiers and array hashes.

```sh
for c in $CASES
do
  python -B sample_cloud.py "$c"
  python -B prepare_cloud.py "$c"
  python -B seed_cloud.py "$c" cloudzero reachmean reachpoint reachcell reachmedian contact contacthalf inverse penalized tour grosspath cellpath contact_paired contact_neutral reachpoint_paired reachpoint_neutral
done
```

Use [the ordinary scoring commands](directions.md) with fixed water. Score every arm against the prior. The group labels and arms are

- `observedsite` with `cloudzero reachmean reachpoint reachcell reachmedian`
- `watercontact` with `contact contacthalf`
- `transpose` with `inverse penalized`
- `cellreach` with `tour grosspath cellpath`
- `neutralized` with `contact_paired contact_neutral reachpoint_paired reachpoint_neutral`

The six prelaunch water trajectories are rebuilt to get samples at both the channel cell and modeled station position. Require equality with the original water and the 301 stored five-minute channel means. Only the 35 initial-analysis gauges can contribute. An occupied hour has at least one observed value. Require 20 of 25 hours and no interval longer than three hours. Limit each innovation by the mean of observed and modeled concentration over available samples. The extra November stations remain verification only.

The passive matrix transports differences, with outward flux leaving at gates and unresolved exchanges and incoming water at those edges carrying no tag. Individual five-minute steps can be divided for stability. The conventional update propagates the latest metered difference and its fractional contact weight. In the inverse, let A represent transporting the initial change forward and sampling the gauge cells. Scale each observation by the inverse square root of the number of readings at that gauge. Solve the regularized least-squares problem for a field 25 hours before issue. Its transpose applies the same weights and reverses the order of all transport matrices. A dot product checks the implementation. Advance the solution to issue, remove the weighted part of the existing analysis increment and book any remaining addition. The trial at zero reproduces the original forecast. A dry or unobserved location need not be evidence for a physical source.

No matter how the initial difference is inferred, the subsequent 14-day tracer calculation uses the same production equations as the guarded replay. All salt statements use the conductivity proxy. Equal and opposite changes can balance the inventory while moving the water properties to the wrong place. Report all spatial vetoes before considering an improvement in averages.

