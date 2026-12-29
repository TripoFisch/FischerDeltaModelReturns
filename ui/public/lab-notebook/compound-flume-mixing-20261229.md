# Can a single materials rule protect smooth sections while helping rough floodplains?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-mixing-20261229.html) · Physical flume · 2026-12-29 · completed

A material-specific coefficient helped the pooled depth score but failed several families.

## Question

Is interfacial friction useful primarily across a material contrast?

## Method

Separate coupling coefficients on smooth and rough sections. Also test a drag that scales with the relative area of water above the floodplain crest, and a coefficient attenuated when the two free speeds nearly match. Compare the original shared exchange with zero coupling over smooth banks and a fitted coefficient on rough ones. Primary is separate coefficients with one bed resistance. Repeat the geometry transfer and Myers checks with the same frozen rules. Use the previous Wallingford splits without changing any training or support rule. They are now development diagnostics. Report section level, average velocity and width for each held family and compare both stock and fixed alternatives. No changes to the running model.

## Measured

Use matched discharge and measured section. Report inferred stage RMSE in millimetres and normalized section area, top width and mean velocity errors. Require physically admissible states, smaller overall stage and velocity error against the unmodified Sturgeon fit on eligible held observations, no geometric family losing more than 5% and robustness to geometry, slope and reported instrument precision. Report unsupported fits and losses. A bench test alone cannot establish a Bay forecast improvement.

## Results

Separate coupling coefficients reduced the common high-flow depth error from 4.03 to 3.35 mm. On the systematic split they gave 2.38 mm versus 2.47 mm for stock.

On the seven-section transfer they gave 2.88 mm overall but lost against the divided control on several smooth sections. River Main depth error rose from 2.49 to 2.79 mm.

## Physics

Exchange depends on the velocity contrast and flooded area as well as surface type. Material labels alone cannot resolve the asymmetry.

## Prediction

The apparent average gain lacks the required consistency across individual sections.

## Decision

Keep the comparison, reject a blanket coupling rule and prioritize an independently tested lateral velocity calculation.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-mixing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-mixing-20261229.json)
