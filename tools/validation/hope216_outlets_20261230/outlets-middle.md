# Can terrain predict the middle shoreline from the two outer pictures?

Registered 2026-12-30T18:50:57.321280+00:00 on the 2.1.5 research tree.

Without the middle image as an input, does steady loss of volume locate the April shoreline better than steady loss of area or water level?

Take each consecutive triplet of broad overpasses. Fit both endpoint volumes from common clear QA counts on one training half using the camera footprint method. Interpolate the middle date at its actual fraction of elapsed time. Do not use the middle picture to pick support, levels or parameters. The future endpoint is explicitly required, so this is a chronological interpolation test and cannot demonstrate forecast skill.

Compare four laws under identical measurements. Use linear volume, linear water surface elevation, linear mapped wet area and linear camera counts. Convert area or counts to the nearest attainable stage interval midpoint with explicit tie handling. Preserve dry and wet endpoints. On the central triplet repeat with paired endpoint masks and unresolved disagreements, and with the tighter invalid-edge buffer. Challenge all triplets with 25, 50 and 75 per cent occupancy thresholds, retaining the strict majority as primary. Save all inferred states before checking the middle picture.

Measure missed and excess water on the opposite spatial half, then swap. Compare available alternate optical labels and each half separately. Require a lower total mismatch than all three alternative laws in the central case, no reversal among the available camera rules and transfer to both adjacent triplets before interpreting the constant-rate law as general. Test a synthetic vertical tank, uneven time support, dry end cases and swapped endpoints.

Report count and position errors, variation with sensor occupancy and whether transfer fails when no steady decline can be assumed. Compare the middle state with the earlier retrospective consistency result.

Development pictures and measurements were open in previous studies. The last view can arrive after most available water has gone. A future image is unavailable to an issued prediction.
