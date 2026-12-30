# Can one forecast guide average temperature and another guide daily changes?

Registered 2026-12-30T18:51:50.843971+00:00.

Does requiring consistent levels and successive changes along each forecast clock improve both targets?

A forecast can move in the right direction but start at the wrong temperature, or predict the right mean while daily movements are wrong. The paired forecast carried the better average temperature and showed weaker daily changes at some gauges. Both estimates exist at issue. A constrained reconstruction can reconcile a thermometer trajectory without moving a water parcel or changing any forecast time.

Minimize the sum of squared deviations from the paired temperature curve plus squared differences of 24-hour changes from the original physical curve. Each term is in degrees Celsius squared with equal weight. Anchor the first forecast quarter to the pair. Preserve the forecast water control by applying the exact same linear operator to paired and single-weather water. Alternatives constrain the one-quarter derivatives by using a first-order difference with a 24-hour time constant, or the 24-hour changes from the already checked median donor transfer. Solve the tridiagonal normal equations on complete issued curves only. Require numerical closure below 1e-8°C and apply all standard forecast safeguards. Do not retime observations, infer weights from measured errors or report the reconstructed curve as a physical heat ledger.

See [shared controls and decision criteria](design.md).
