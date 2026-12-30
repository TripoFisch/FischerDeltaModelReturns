# Can thermal responsiveness distinguish which neighbor changes to borrow?

Registered 2026-12-30T15:33:26.747460+00:00.

Can pre-issue water response amplitudes identify how much of a shared forecast a station can absorb?

The same heat input changes the temperature of a shallow reach more than a deep one. Recent daily-change amplitudes are an imperfect proxy for effective depth and advective diversity. This trial tests whether accounting for different responses protects river stations.

A follow-up on the same already opened 142 daily 2024 starts. Preserve the historical control checks, instrument and issue times, group definitions and gates in [the transfer plan](transfer.md), which override the seven-start historical gates. Use only the previous seven days of observations per location. The candidate is a point estimate. It is not a fit to site names or outcome errors.

For each pair of active stations take observed hourly increments 24 hours apart in the preceding week, matched at common hours only. Require at least 100 matched changes. Predict a local response from neighboring forecast changes by the positive projection of the former temperature changes on the latter. Bound this slope between zero and two. Weight each neighbor by the square of the positive part of the cosine of the two 24-hour change vectors. In the primary method use these as conductances divided by the number of active other locations. Any unused share remains local, including a zero norm or inadequate support.

As secondary arms, keep amplitude unchanged but the same conductance, and use the squared cosine for both scaling and conductance with the amplitude ratio of change norms bounded by two instead of the regression slope. Keep the day-one delay and half-rate ramp. Compare all to the original confidence method, holding and the earlier plain pooling. Require numerical gates against confidence. Also report whether more modeling helps relative to the plain arithmetic mean. This is a new examination of the same years. Do not claim independent validation from these 2024 records.

See [shared controls and decision criteria](design.md).
