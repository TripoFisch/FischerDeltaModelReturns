# Check the assumed opening response

The [local hydraulic test](README.md) uses the same long-wave admittance at both openings. The actual transverse openings could be narrower, wider or partly blocked by shallow bars. Repeat without changing the survey, bed or station support. This is a sensitivity check. No additional optical score is generated.

Use both 100 and 200 m lateral limits on all three release dates. Multiply the opening admittance by one half, one and two in turn. Use substeps of 300, 150 and 75 seconds. The frozen boundary flows are interval means. Hold each constant within its original interval and interpolate stage and volume between its boundaries. Recompute local stage, wet volume, pressure and velocity mode before each substep. Sum the two new face volumes and reaggregate to the original 300-second clock. Verify the aggregate storage change and each new opening flow. Compare only at the original clock. The finer clock cannot recover unobserved substep forcing.

## All 54 water tests

Every combination below includes three dates and three clock resolutions. Each direction percentage is the minimum at either pool opening. Gross flow ranges cover both 268 faces. Use identical 90% direction and 80 to 120% gross volume checks for every port. Both storage checks must be within 20% as well.

| Lateral extent | Relative admittance | Cases passing | Worst opening agreement | Gross face flow |
|---|---:|---:|---:|---:|
| 100 m | Half | 9/9 | 97.35% | 97.67–98.34% |
| 100 m | Original | 9/9 | 94.49% | 96.07–96.84% |
| 100 m | Double | 9/9 | 90.55% | 93.49–94.65% |
| 200 m | Half | 9/9 | 97.92% | 98.16–98.86% |
| 200 m | Original | 9/9 | 95.73% | 96.93–97.77% |
| 200 m | Double | 9/9 | 92.51% | 94.98–96.17% |

Every opening response and time step kept both face and opening budgets within the registered limits. At twice the reference admittance, the minimum direction agreement of 90.55% barely clears the 90% threshold. Keep the local response for further experiments. Obtain opening geometry or water-level measurements before treating this parameter as a calibrated field property.

The pressure correction opposes departures from the original opening exchange. Its incremental work is measured as the sum of each opening's squared flow change divided by its positive admittance, times density, gravity and duration. This is a nonnegative hydraulic loss for the incremental motion. It is not an estimate of all tidal work.

The maximum face RMSE between the one-step and four-step nominal responses is 0.113 cubic metres per second or less. Reaggregated channel balances close to within 1e-11 cubic metres. The original interval and unchanged response reproduce both pre-rounding face arrays exactly. The highest local head adjustment over these trials is 3.16 cm, rounded up.

See the [complete records](stress.json), [sensitivity solver](stress268.py) and [replay instructions](README.md).
