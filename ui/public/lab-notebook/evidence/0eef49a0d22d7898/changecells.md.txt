# Is one forecast weather cell responsible for the air improvement?

Registered 2026-12-30T19:02:35.689960+00:00.

What happens if we omit the western or one of the two inland weather cells when computing the serial regional mean?

The two western station observations share a model cell. The three weather trajectories have equal weight in the standard method. Dropping a trajectory reveals whether the improvement relies on one geographic regime. It is not permission to report a missing forecast as complete.

Rebuild the frozen three-cell mixed atmospheric forecast at every valid three-hour knot. Omit one of Sacramento, Stockton and Travis from both the regional mean and its daily-change term at a time. Keep all four measurement sites, the original issue-time join and the previous weekly air cycle and memory. At 30 and 15 minutes report matched early, late and full station errors, daily regional errors, individual sites, every launch and omission contrasts. Compare both the original pair and the full serial mean. Require improvement over the existing pair under each omission and at both tolerances for a robustness claim. Stronger claims require the standard five launch wins and every single-launch omission. Only issue a separate, controlled water sensitivity test if at least one regional alternative still improves whole or late air error against the prior equal pair. The operational offline estimator remains strict on missing inputs.

See [shared controls and decision criteria](design.md).
