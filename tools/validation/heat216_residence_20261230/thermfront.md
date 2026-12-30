# Can river temperature forecasts share a slow thermal signal at new measurement sites?

Registered 2026-12-30T16:47:00.150960+00:00.

Can a point forecast initialized from measured temperature and driven by a slowly changing thermal signal from other channels outperform local change, holding and the uncorrected solver in the expanded group?

The climate forcing can move many Delta channels in the same direction. A shallow thermometer also has a local daily cycle and may see an offset relative to its channel. Test a portable point forecast on the ten additional mapped instruments, without using a successful thermometer as a chosen donor. Keep measured temperature entirely separate from the solver water and its heat ledger.

Use the mapped additional channels and original six as predefined groups, with no extrapolation to the unmapped RRI station in the primary. Use only measured history to issue and unmodified channel forecasts, never realized future meteorology. Form the same 24-hour moving mean of each modeled temperature trajectory with nearest complete window extension. Decompose each into slow change relative to issue and a fast residual. Use the target's measured temperature at the last valid quarter within four hours. Retain fast changes relative to the first prediction. For the primary share half the slow change with the median of the other mapped channels. Require at least three different other channels and count each channel only once. A peer needs no thermometer for this test and may not be selected by future coverage. Two alternatives use only local change or all of the shared change. A separate equilibrium alternative anchors the slow component to the previous 24 observed hourly means with at least 20 bins, keeps the local fast fluctuation and relaxes the initial point mismatch over a day. Use the local-change alternative if the equilibrium estimate lacks support.

See [shared controls and decision criteria](design.md).
