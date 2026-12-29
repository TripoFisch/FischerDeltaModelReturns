# Does the stored-water correction survive the unmodified transport solver?

Registered December 28, 2026 UTC before evaluating this test.

Can a portable prior-tide restart reproduce the mixed-store gain without instrumenting the transport solver? Does the choice of one or two tides control the result?

Use the tagged 2.1.3 Python transport and native water, no probe, limiter or partition hooks. Reproduce the mixed western control and the prior 25 hours of signed storage correction independently on each of the six existing dates. Pass only the selected pool, available channel updates and water history through issue. Add a 12.5-hour transport sensitivity using exactly the same 25-hour gauge estimates. Keep the other independent regional restarts outside this paired component test. No new geometry, parameters, gauge sources or observation windows.

Demand simulation agreement within 1e-5 at all 43 gauges with the earlier western and mixed-history arms, identical timestamps and water hashes, nonnegative tracer, mass accounting and unchanged prior-tide selection rules. Report both lengths against the western baseline at full length and in week two. Check both target sites on five of six starts including August across RMSE, MAE and late RMSE and protect all eligible full-period records from over 5% loss. Suppress any inference of robust improvement if the shorter history reverses those conclusions. Unit-test zero increments, opposite signs, future-data exclusion, invalid volumes and unsupported boundaries. This tests local research readiness only.

Use the previously frozen six starts, 2.1.3 commit d4fb95ab and regional dsm2.toml 9850a61d. The same known intervals and mixed-provenance forcing cannot validate an issued forecast. No DSM2 conductivity comparison, protected holdout, live switch or automatic update.
