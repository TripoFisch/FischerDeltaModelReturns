# Does using an average over the first day borrow information that would never be available at forecast launch?

Registered December 29, 2026 UTC before evaluation.

The model's first 24-hour mean is available in a forecast, but these replays include later revised input. Can an estimate that uses only the first predicted moment or an independent forecast qualify?

Build three alternatives. Use the model's first 15-minute prediction and the meter's projected tide at that time to infer the bias, then a full first tidal cycle instead of the first civil day, and a bounded anomaly defined by the log ratio relative to the model opening mean. Test whether the new rule changes the prediction bias and late lead losses. Keep the smoothing times fixed and preserve original gauge exclusions separately.

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.
