# Can mixing from bed stress or horizontal deformation reduce false opposition around the cylinder?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-wake-mixing-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Additional stirring improved velocity error in the flume but worsened turn timing and false alarms. The largest velocity improvement produced the most false calls.

## Question

Molecular diffusion led to too much predicted opposition despite better velocity and timing. Does part of the remaining error reflect extra stirring near the island?

## Method

Repeat the same Run24 column test with two positive contributions to effective viscosity, separately and together. Estimate vertical stirring from the previous smooth-wall viscous slope and a depth profile in the form 0.4 z (1−z/H) times friction speed, comparing a molecular sublayer damping length of 26 wall units and an undamped sensitivity. Test horizontal stirring from the instantaneous Frobenius norm of the symmetric horizontal strain of the measured column flow, multiplied by the squared mid-depth mixing length (0.1 H)². Treat as one depth-mean additional viscosity in each column. Solve the same constrained vertical equation and retain the exact mean, with the same forcing and sample bins as before.

## Measured

Compare to the 24-cell molecular solution with four implicit substeps, and to the original neutral two-layer drag. Require improvement over the molecular case on RMS error, hits, false calls and timing both near and far at 5% speed. Repeat 2% and 10% and high-weight checks. Require no energy source from the mixing operator and verify the imposed column mean. Report unsupported derivative locations.

## Results

The spatial derivative mask retained 2,951 of 2,977 complete columns. At 5% the undamped bed estimate reduced near-zone RMS error from 0.713 to 0.484 mm/s and far-zone error from 0.450 to 0.236. Near hits increased from 3,010 to 3,436 while false alarms rose from 3,453 to 5,332. Far false calls rose from 6,958 to 11,825.

Near the island, wall damping gave 0.649 mm/s, horizontal deformation 0.650, and both together 0.601. The combined choice raised near false calls to 4,835 and far false calls to 9,145.

All four alternatives worsened penalized timing versus molecular diffusion in both directions in each zone. Each diffusion step had strictly positive damping, the two implementations agreed on the molecular solution and mean closure stayed within 3.5e−18 m/s.

## Physics

Changes in mixing can correct a velocity magnitude without improving the phase of the shear. The measured wake also varies across the horizontal plane.

## Prediction

No added viscosity passed the joint test for signed detections and timing.

## Decision

Reject all four as replacements. Test unresolved horizontal momentum and vorticity transport separately.

## Limitations

The derivative test drops columns with missing neighbors. Extra viscosity was uniform over depth within each column. No sensor-independent estimate of turbulent stress was available.

The second half of Run24 is now a development set. The measured speed components supply a diagnostic driver. No future velocity enters an issued model. Use no new UWA experiments and keep Run09 closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-wake-mixing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/current-transfer-wake-mixing-20261229.json)
