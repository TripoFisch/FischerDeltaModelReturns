# Can floodplain geometry handle the steep Newcastle flume?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-newcastle-20261229.html) · Physical flume · 2026-12-29 · completed

The Australian rectangular flumes exposed a fit exception as well as hydraulic errors.

## Question

How much does the empirical curve lose when a real measured flow enters steep or smooth banks?

## Method

Reconstruct rectangular cross-sections, both bench elevations, roughness pointers, bed slopes, measured temperature and discharge from the six Newcastle NSW physical tests. Verify center and outer widths and the apparent missing height limit for Test 02. Test unchanged stock, constant-roughness Manning and locally fitted exchange, using lower 70 percent of distinct discharges and minimum eight training cases. Repeat every fourth omitted group. Use UK drag only, no selection on test rows. Use Wark (1993), Appendix 4, pp. A4.15–18. The source tables and shape definitions have been inspected. No candidate score from these Australian experiments has been evaluated. Measured equilibrium depths and discharges have no forecast dates. No Australian measurement may enter a UK coefficient. Separate the mild and steep slopes, smooth and rough strips and subcritical and supercritical flow. Report absent local fits without reducing the minimum sample size.

## Measured

Use matched discharge and measured section. Report inferred stage RMSE in millimetres and normalized section area, top width and mean velocity errors. Require physically admissible states, smaller overall stage and velocity error against the unmodified Sturgeon fit on eligible held observations, no geometric family losing more than 5% and robustness to geometry, slope and reported instrument precision. Report unsupported fits and losses. A bench test alone cannot establish a Bay forecast improvement.

## Results

Newcastle supplied 85 observed pairs. The cross-section Froude number was above one in all 28 steep cases. N4 had only seven records and could not train the required empirical control.

On 10 larger flows with working stock fits, depth error dropped from 5.76 to 2.69 mm with exchange. For 14 other high flows restored only by a study guard, the guarded fit gave 2.07 mm versus exchange at 7.45 mm.

## Physics

The steep gravel tests differ from emergent rods and the smooth UK sections. Local fits and predictions using printed resistance must be kept separate.

## Prediction

The original solver missed 14 high-flow verifications through exceptions. Comparing only available controls would overstate the physical gain.

## Decision

Keep full support accounting. Investigate the exception independently and test the printed resistance laws.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-newcastle-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-newcastle-20261229.json)
