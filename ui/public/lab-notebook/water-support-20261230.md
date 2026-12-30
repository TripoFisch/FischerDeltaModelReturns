# Can mapped banks explain gaps in eight regions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/water-support-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The final Delta map recovers 2,920 routed river positions, 2,622 network positions and 1,900 existing pool samples. The other regions benefit from safer movement inside pools. Open gaps remain.

## Question

Can missing ambient markers be recovered from mapped channels without crossing banks, shifting tracers or changing the water balance?

## Method

Compare the 27 declared reach geometries in all nine maps. Test 100 positions per channel, even and odd samples separately. Test four interior locations in each triangle and every published pool seed. Preserve all unsupported points in the counts.

Allow the existing ten metres on either side of a mapped stream crossing to span consecutive vertices of the same way. Each segment must remain within 45° of the channel direction. Reject sharp turns, reversals, multiple crossings, offsets beyond 25 m and intervening banks. Apply the same rule to ambient channel symbols. Use the separately tested marsh polygons in the final map.

Count mixed triangles to see whether a nearby wet sample would justify moving an unsupported one. An isolated interior point cannot establish a connected path or preserve its barycentric position. Do not relocate mesh particles.

## Measured

Counts are fixed spatial probes. They include gates and hidden sections, and do not represent the number of particles visible in any given frame. All points fell inside the declared map extents. The accompanying CSV lists all before and after counts by category.

## Results

San Francisco Bay–Delta missing river points fell from 30,588 to 27,668 of 129,500, a reduction of 1,462 and 1,458 in the alternating samples. The Delta network fell from 8,974 to 6,352 of 55,300. Two potential additions on channel 400 crossed the new observed core boundary and were refused. Pool starts fell from 5,952 to 4,052 unsupported of 10,062.

The Bay and coastal meshes still have 4,402 unsupported positions among 59,596. Of those, 2,108 were in triangles where all four probes missed. The remaining 2,294 shared a triangle with at least one wet probe.

Network gaps including gates held at 178 of 5,700 sampled positions in Columbia, 146 of 9,100 in Rhine–Meuse, one of 3,800 in New York and 13 of 2,400 in Venice. Eight of 14,352 Rhine sea samples missed. No static positions missed in the declared layers in Humboldt Bay, Puget Sound, Mississippi–Atchafalaya or the Bosporus control. Even these maps could lose moving pool markers before the separate movement repair.

Local checks passed for 56 Python cases, 70 browser code tests and 117 Rust cases. The WebAssembly build, Rust lint and UI type checks passed.

## Physics

Model width, model position and mapped bank support are distinct. A shoreline alone cannot identify bed elevation or tidal storage.

## Prediction

A display reconstruction does not measure forecast skill.

## Decision

Keep the measured line and marsh improvements locally. Keep mesh positions unchanged and preserve warnings. No hydraulic change or deployment.

## Limitations

Stream continuity does not prove that a waterway carries the model discharge. Sparse branches and gaps require independent mapping. Neither locks nor a flooded field can be treated as permanently open by assumption. These checks cover the declared bank layers, not every upstream reach in the system.

## Reproduction

Use the pinning helper and four static runs described in the replay guide. Compare disaggregated counts and the CSV. See the paired pool, marsh projection and short-bend studies from the same day.

## Record history

- 2026-12-30 · Registered before new position measurements.
- 2026-12-30 · Keep the measured line and marsh improvements locally. Keep mesh positions unchanged and preserve warnings. No hydraulic change or deployment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/water-support-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/water-support-20261230.json)
