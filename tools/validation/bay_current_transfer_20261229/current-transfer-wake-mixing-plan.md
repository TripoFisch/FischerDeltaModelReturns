# Can mixing from bed stress or horizontal deformation reduce false opposition around the cylinder?

Registered December 29, 2026 UTC before evaluation.

Molecular diffusion led to too much predicted opposition despite better velocity and timing. Does part of the remaining error reflect extra stirring near the island?

Repeat the same Run24 column test with two positive contributions to effective viscosity, separately and together. Estimate vertical stirring from the previous smooth-wall viscous slope and a depth profile in the form 0.4 z (1−z/H) times friction speed, comparing a molecular sublayer damping length of 26 wall units and an undamped sensitivity. Test horizontal stirring from the instantaneous Frobenius norm of the symmetric horizontal strain of the measured column flow, multiplied by the squared mid-depth mixing length (0.1 H)². Treat as one depth-mean additional viscosity in each column. Solve the same constrained vertical equation and retain the exact mean, with the same forcing and sample bins as before.

Compare to the 24-cell molecular solution with four implicit substeps, and to the original neutral two-layer drag. Require improvement over the molecular case on RMS error, hits, false calls and timing both near and far at 5% speed. Repeat 2% and 10% and high-weight checks. Require no energy source from the mixing operator and verify the imposed column mean. Report unsupported derivative locations.

The second half of Run24 is now a development set. The measured speed components supply a diagnostic driver. No future velocity enters an issued model. Use no new UWA experiments and keep Run09 closed.
