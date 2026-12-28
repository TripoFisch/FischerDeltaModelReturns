# Does tributary heat mix in the same proportion as the water?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

The advection step carries the full local river flow, after which tributary heat is applied separately. Can that order distort branch fractions or generate water outside its source temperatures?

Isolate tributary mixing with no surface flux and fixed control volumes. Compare the current step to combining all known inflow temperatures simultaneously with the remaining main flow. Use downstream discharge including routed inflows. When tributary flow exceeds discharge, assume a local perfectly mixed loss of the excess and report that limitation. Keep discharge and water ledgers unchanged. Use incoming turnover for stability. Test unequal, multiple and dominant tributaries, reversed iteration order, missing observations and no-tributary controls.

Require the exact one-step finite-volume heat balance on constant geometry, a steady mixing limit within numerical error, boundedness and order independence in all supported tests. Check a range of travel steps. Require unaltered weather-only output, original flow and station inputs and passing river and non-Bay regressions. Capture source hashes, run times and previous control.

Synthetic channels with dimensions in SI and temperature in degrees Celsius. No dated observation targets, no change in calibration or forecast skill claim. Permit a local repair only if it removes a reproducible conservation or stability error without altering ordinary main-stem advection. No forcing changes.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
