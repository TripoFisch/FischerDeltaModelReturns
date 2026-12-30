# Do tracked water origins help more than plain averaging?

Registered 2026-12-30T15:25:44.419166+00:00.

Did the earlier gain come from shared water, using a mean rather than a median, or simply averaging irregular forecasts?

Water-source markers classify inputs, not outlet residence or actual exchange. A plain mean control and deliberately mismatched source histories can separate the aggregation choice from the proposed mechanism.

This follow-up is selected after seeing the [commonality study](kinship.md). Fix its stronger constant half-weight estimate as the target of attribution only. Keep the original primary calculation as a reference. Compare a simple arithmetic mean without origin weights and the previous median half adjustment, on identical peer and target lists. Include source overlaps that ignore initial water, by removing initial water before computing the unnormalised sum of shared fractions and retaining the same weighted averaging as before. Do not amplify uncertain small water fractions by rescaling before computing shared amounts. Use the uniform average on steps without overlap.

Exhaustively assign the six original station tag histories to forecast locations in all 720 possible orders, keeping the same order across all seven starts. Only shuffle donor and target markers, never clocks, actual observations or forecast paths. A station missing its measurements may still have a valid hydraulic marker. Include identity as a control. Reproduce the original error under identity. Score each assignment with the same within-station and within-date root mean square averaging. Record percentiles, number at or below identity and results for full support and the available second week. This is a falsification control, not a probability or exchangeable sampling test.

Require both the usual safety checks and lower error than unweighted mean overall, in week two and after every one-start omission. Require fewer than 5% of the incorrect assignments to match or beat the true assignment overall and in week two. Failing these checks leaves no demonstrated attribution to the source tags, even if spatial sharing remains promising.

See [shared controls and decision criteria](design.md).
