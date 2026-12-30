# How uncertain is the change comparison when a thermometer is imperfect?

Registered 2026-12-30T18:52:10.762159+00:00.

Could bounded, time-varying errors in otherwise accepted readings reverse a conclusion about daily changes?

A constant station bias cancels when two readings are differenced. Independent transients or drift across days do not. The same reading can contribute to the end of one daily change and the start of the next, so it must have the same perturbation in both uses.

Freeze the earlier two-member and original physical estimates, controlling both reporting cutoffs, and first recover the public matched change errors. Compare their mean squared errors and separately the full level comparison. For an additive perturbation of each measured reading, derive exact worst-case changes in the paired mean squared error difference by taking absolute sums of the coefficients for each shared reading. Compare constant offsets per gauge across launches, offsets common to a gauge and UTC day, and independent bounded offsets per reading. Use hypothetical 0.05 and 0.10°C bounds with no claim that either is the true instrument specification. Verify the bounds by constructing opposite admissible perturbations independently for each launch and site. Summarize tightest reversibility thresholds at six earlier, ten added, fixed five and each newly located sensor. No actual gauge values, forecast inputs, calibration or screening changes. The metric is equal-launch mean of site mean squared differences, separate from the primary mean root errors.

See [shared controls and decision criteria](design.md).
