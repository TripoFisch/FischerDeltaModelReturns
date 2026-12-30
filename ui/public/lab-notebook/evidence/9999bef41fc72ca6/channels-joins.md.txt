# Can an empirical section meet the power law at the edge of its evidence?

Registered 2026-12-30T17:06:48.468258+00:00 on the 2.1.5 research tree.

Does a local monotone correction retain the survey gain when it relinquishes every unsupported discharge and joins without a hydraulic step?

Keep the earlier Near and All samples and fitter. For each width and area, group ties at the same flow in log space, perform weighted nondecreasing regression with one vote per visit and anchor both endpoint responses on the reference law. Clamp interior monotone values to those endpoint bounds. Interpolate linearly in logarithmic flow and response, using the exact original prediction outside support. Reject the correction if endpoints cannot be ordered.

Compare the unclipped empirical fit, the original refit, an abrupt fallback only on unsupported flow, the continuously joined solution and a geometric half-change blend in log space. Inspect changes just inside and outside boundaries including width and velocity. Require finite area, positive width, equal treatment of ties, invariance under unit conversion and row order, exact reference outside, and no reversal in width or area. Keep the direct-power-law baseline for every unsupported case.

Report the mean absolute width and area errors and log velocity RMSE per visit, on the full sample and in range only. Check gains after taking out the best visit and separately holding each earlier year out. For every earlier year use only the other earlier years with their own bounds. Preserve the 2020 to 2023 samples as previously viewed field support.

A portable candidate needs all three improvements against the reference on the near and all-offset comparisons including best-visit removal and no regression on pooled earlier omitted years. Require at least eight supporting visits spanning multiple years and five different flow values. Report all held-out support counts and quality restrictions.

The shape correction assumes representative cross sections and does not account for reversed flow or areas supplied from a different branch. Field follow-up after previous results is a development check. No change to the released fitter.
