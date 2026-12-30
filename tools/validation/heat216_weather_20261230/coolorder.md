# Does the order of cooling days matter, or is slower relaxation enough?

Registered 2026-12-30T17:26:12.182617+00:00.

Can a constant reduction in attenuation explain the apparent gain from cooling days alone?

Both cooling-only and warming-only transfer had some benefit, so a reduced rate alone could look like physical evidence. A reversal or phase shift of the same cooling exposure preserves total attenuation while acting at different points in the forecast. An alternative one-day moving mean avoids switching at arbitrary daily boundaries.

Reproduce the prior daily cooling case first. Test perpetual half rate, a constant local fraction giving exactly the same cumulative end-of-horizon attenuation as the daily case, the opposite set of days, cumulative exposure increments in reverse order, a seven-day shift of the exposure increments, and a rolling past-day cooling rule using the first predicted day at leads shorter than 24 hours. Use the identical meteorological cycle only and pair all fresh and four-hour results. Compare full-period error and paired launch differences against daily cooling and holding in both groups, never the controls' technical labels. Verify terminal retention equality of the two reordered and constant exposures. Require smaller full-mean error for daily cooling than all constant or reordered controls and a negative upper endpoint for each corresponding seven-launch bootstrap range before attributing the gain to the sequence. Include original-site point comparisons and daily changes. Record the rollout decision independently of these diagnostics.

See [shared controls and decision criteria](design.md).
