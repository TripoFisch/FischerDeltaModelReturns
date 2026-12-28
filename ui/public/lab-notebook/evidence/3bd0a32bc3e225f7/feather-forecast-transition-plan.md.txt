# Can the forecast join alone create a sustained shortfall at Gridley?

Registered December 27, 2026 UTC before this local test. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including station-based flow sampling at Gridley.

How large a flow error can a flat provider forecast introduce when the observed release remains steady?

Drive the real Feather routing kernel with constant flow of 40 m³/s, then offset only the Gridley forecast by minus 8 m³/s. Use a speed of 1 m/s and the configured chainages. Compare the existing 24 hour transition with carrying the observed level plus the future change. Also test a real falling hydrograph and a constant flow without any mismatch.

Measure daily paired errors and interpolation weight at Gridley, Boyd’s Landing and release. Use a change in the provider forecast as a preservation check. Require an exact constant-state control. Reject a general adjustment if it suppresses a genuine drop or changes unaffected gauges materially.

This is a mechanism test using an imposed difference comparable to past errors. The absolute future flow is unknown at issue. Include the indistinguishable case in which the lower forecast actually verifies after the first day. Do not promote a join rule from synthetic results. Add transparent input diagnostics only if exact recovery of the tested join inputs is possible.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
