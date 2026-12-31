# Can a wet channel share tidal momentum without a velocity jump at the shoal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/san-pablo-native-shear-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Accounting for faster flow over shallow beds eliminated all 898 failures on the original test. Combining it with resistance to cross-edge shear also passed. A separate surface observation test remains open.

## Question

Can smoothing tied to the dimensions and wet depths of the mesh meet the existing gates while still changing both channel and shoal currents?

## Method

Use the identical sealed patch, solution targets, masks and reference velocity. Preserve all original volume, tracer and coastal gates and all 1,341 times. Require lower mean hourly volume-weighted mismatch to the hydraulic target in both reporting zones to qualify for further study. No rescaling to meet a gate. Keep any failure.

Use the original kinetic energy objective and a divergence-free streamfunction for each alternative. In the face variant, charge the squared tangential jump at the shallower endpoint times a volume represented by each face. Use edge length, centroid spacing and mean face depth. At a boundary use the distance from the cell centre to its edge midpoint, with zero perturbation on the other side.

In the slope variant, penalize the analytical velocity gradient due to depth change alone. Use its maximum on each cell times the square root of wet plan area, squared and weighted by water volume. In the combined variant apply both terms. These are resolution-dependent penalties with unit coefficient. They are approximations to avoid unresolved shear, without local tuning or an estimate of observed viscosity.

Independently record prospective surface predictions at the sole previously paired NDBC 2 km location in the patch, 37.909481 north and 122.447716 west. Add the correction equally through depth to the existing top two metre carrier. Retain the unmodified source outside the patch. Compare the unchanged, failed and three new fields. Treat every rejected field as a diagnostic only.

Use an area-weighted wet footprint of three kilometres around that radar point as the primary observation proxy, using equal-area subtriangles within the actual mesh. Also keep the exact central-point calculation for sensitivity. The published search radius motivates this approximation. It is not a reconstruction of the radar inversion. Require full finite source coverage over the wet support. Report unsupported hours. Never extend the 20 surface hours.

Compare identical east and north components at the exact UTC times of the NDBC West Coast 2 km source from the new dataset only. Require recorded issue preceding each target by at least one hour. No nearest times, revisions or alternate providers. Keep provider quality metadata. Report errors by time and vector root mean square differences, including any failures. With limited samples and uncertain temporal support this is only a prospective diagnostic, never sufficient to promote a model.

## Measured

Speed ratio at most two, gradient ratio at most two, jump ratio at most one. The previous conservation gates apply unchanged. Report all failed times. Record actual forecast save time, admissible targets and missing values.

## Results

Over 1,341 times, face damping alone passed the speed and tangential jump tests but failed the gradient limit 39 times. Its peak gradient was 3.06 times the simultaneous carrier maximum. The slope choice and the combined choice had zero failures, with peak ratios of 1.62 and 1.17.

The combined method had the largest margin for the three velocity limits. At worst, speed was 1.07 times the carrier maximum and the tangential jump 0.58 times that maximum. Every variant stayed within 4.55 × 10⁻¹³ m³/s for local water balance and 4.1 × 10⁻¹⁶ relative error for the incremental salt tracer. Six small checks verified rotation, leakage, shear sensitivity, exact locations and missing data.

Against the independently calculated seven-section target, the slope variant reduced mean hourly velocity mismatch from 0.157 to 0.125 m/s in deep cells and 0.196 to 0.147 m/s on shoals. The combined method yielded 0.131 and 0.151 m/s. Agreement with this calculation is an engineering objective and does not measure accuracy against observed currents.

The surface proxy was recorded for all 20 available hours using 189 mesh triangles. Only 44.1 percent of the modelled area within that radar search radius lies within the altered patch. Predicted changes can be small at this location. Earlier radar observations yielded zero matched forecast hours.

## Physics

Horizontal exchange tends to damp tangential jumps between adjacent parcels. A given transport is also faster in thinner water. These two processes can be addressed separately or together.

## Prediction

A forecast can be checked at one deep radar location as a surface proxy only. Keep failures and controls. No claim of regional skill or shoal validation.

## Decision

Retain the slope and combined constructions in research. Reject face damping on its own. Continue operating with the original carrier until independent, depth-appropriate measurements show an improvement.

## Limitations

Neither a mesh stability improvement nor a one-location surface test validates the salt, depth-mean current, fish response or shoal currents.

## Reproduction

After the original closure and support checks, run run_shear.py CYCLE SEALED_SHADOW RADAR_INVENTORY NEW_PRIVATE_FOLDER. Each rerun writes a new dated receipt. The linked receipts describe the archived calculations only.

Run checks.py for deterministic small meshes and synthetic gauge coverage. Use score_radar.py separately as described in the prospective diagnostic.

## Record history

- 2026-12-31 · Registered three physically distinct penalties and an independent surface diagnostic before calculations. The prior result failed 898 of 1,341 smoothness checks.
- 2026-12-31 · Confirmed all 47 forecast and numerical output files matched byte for byte, and the resulting shear checks were identical. Adopted the second receipt saved at 03:44:49 UTC. All 336 hourly targets remained prospective.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/san-pablo-native-shear-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/san-pablo-native-shear-20261231.json)
