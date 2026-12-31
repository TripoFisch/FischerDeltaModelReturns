# Can a depth-aware boundary match both ways of counting flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-bay-linear-depth-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

The new profile passed all 336 hourly water-budget checks for the added flow. The original Bay field still has a large mismatch when depth varies across an edge. Four endpoint direction changes remain unresolved.

## Question

Can we transfer the Sturgeon flow change into the Bay and coast without moving extra water through banks or inventing fast jets?

## Method

Use the 31 December 2026 01:15 UTC issue and its companion Delta run. Check the common hourly records after publication across all 25 channels, 36 inlet edges, 66 shared Bay–coast edges, 94 ocean outlets and 3,717 land edges.

Count the flow first using the current midpoint convention. Then integrate varying depth times varying velocity along each edge. Subtract the matched network discharge each time. A positive result means the Bay received more water than that network supplied. Track the original field and the added velocity separately.

Compare a shared vector at each vertex with independent tangential velocities in adjacent triangles. Test compact profiles between the endpoints that leave the face midpoint unchanged. After the corner failures, register and test a separate criterion that preserves the water entering each half of an internal edge. Bound speed throughout each modified triangle using a convex combination of polynomial control values.

Keep the timestamp, reference fields and originally delivered pressure change fixed. Preserve failed runs and earlier gates. Do not use later observations.

## Measured

Check the added discharge at each inlet, on both sides of the Bay–coast interface, at the ocean boundary and on the banks. Allow 0.01 m³/s plus two parts per million of the target. Independently compare 13,681,248 interior half-edge discharges. Require at most one percent extra peak speed and perturbation energy, no changes at dry vertices and no newly critical vertex speeds.

Report root mean square error against the matching network flow. Net sums all 25 mismatches at each hour before taking the root mean square. Per mouth treats each channel-hour as one comparison. These are numerical flow checks, with no independent measurements of forecast skill.

## Results

The original Bay field differed from the reference network by 1.929 m³/s net RMS at midpoints. Integrating depth and velocity together raised that to 134.852 m³/s, with an average excess of 38.560 m³/s. The four largest individual RMS mismatches were 68.735 at channel 434, 48.833 at 281, 31.071 at 300 and 16.319 m³/s at 51.

The existing private FDF1 correction passed its midpoint checks. Integrating depth and velocity together exposed a failure on 313 of 336 hours and up to 2.871 m³/s of added flow through one wall. Correcting only the integrated flow moved the discrepancy back to the midpoint. Forcing both edge endpoints to agree raised peak velocity changes by factors of 84 in the Bay and 566 offshore. A rounding stress test also exposed 51 non-bracketing samples. After a precision repair, the accepted ordinary replay was byte-identical.

Separate tangential velocities in adjacent triangles closed the two volume budgets but initially amplified the Bay peak by 43.6 percent. A smoother profile left opposite flows through the same wall. A local limiter still failed at seven Bay hours. One extra ring of nearby edges restored feasibility but changed flows inside the mesh. The first correction conserving both half-edges raised the sampled Bay peak by 2.17 percent. A tangential adjustment passed the Bay tests but still failed one offshore hour.

Allowing a zero-integral profile change at the open ocean resolved that last speed violation. The final trial closed both exterior budgets at 336 hours and every interior half-edge within tolerance. The worst half-edge residual was under 0.000004 m³/s. The velocity correction stayed below 1.01 times the original same-hour peak. Perturbation energy changed by −0.43 percent in the Bay and +0.66 percent offshore.

The new profile reduced the integrated mismatch of the change alone from 0.04975 to 0.0000132 m³/s RMS per mouth. The combined field still inherited 134.852 m³/s net RMS under integrated depth. This matched the reference discrepancy. The original midpoint net RMS remained 1.929 m³/s.

## Physics

Two definitions of the added water transfer can agree across the full mesh while the original vector field carries an inherited discrepancy.

## Prediction

No independent forecast or observed-current comparison was available for this reconstructed field.

## Decision

Keep this interpolation as research. Investigate reference-channel transfer before considering delivery, preserve the original fields as controls, and test scalar transport independently.

## Limitations

The strict unchanged-interior criterion still failed. Two small reversed-flow intervals appeared and two disappeared. Each newly reversed interval was shorter than a metre and carried less than 0.001 m³/s. Other shifted reversals opposed up to 0.102 m³/s. The significance in the real channel remains unknown.

The trial tested one archived issue at common hourly anchors. It did not test all intervening times, independently measured currents, salinity, heat, sediment or biological transport. The original discrepancy depends on the interpolation convention. It cannot establish that one measured current is wrong.

The current field format stores one velocity per node. The proposed triangle coefficients need explicit support in the publisher, browser and transport operators.

## Reproduction

Use the immutable 20261231T0115Z cycle and the preceding paired replay. Follow README.md for the exact commands and dependencies. Run check.py to verify the algebra and the saved results without private inputs.

## Record history

- 2026-12-31 · Registered at 2026-12-31T08:27:46+00:00.
- 2026-12-31 · Registered bracket-preserving numerical repair at 2026-12-31T08:31:49+00:00 after the initial stress failure.
- 2026-12-31 · Registered triangle velocity and edge-profile alternatives at 2026-12-31T08:34:37+00:00.
- 2026-12-31 · Registered separate wall and water operators plus local corner limits at 2026-12-31T08:37:41+00:00.
- 2026-12-31 · Registered a separate neighboring-face test and internal transfer guards at 2026-12-31T08:41:54+00:00.
- 2026-12-31 · Registered a separate criterion for each half of an interior face at 2026-12-31T08:45:42+00:00.
- 2026-12-31 · Registered a bounded tangential lift of the half-face profiles at 2026-12-31T08:47:58+00:00.
- 2026-12-31 · Registered an integral-preserving variant for a fully wet open face at 2026-12-31T08:50:12+00:00.
- 2026-12-31 · Completed the independent water-transfer checks. Retained all failed criteria and the separate inherited reference discrepancy.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-bay-linear-depth-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-bay-linear-depth-20261231.json)
