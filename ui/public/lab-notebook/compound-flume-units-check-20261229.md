# Are the laboratory calculations independent of unit and section length?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-units-check-20261229.html) · Physical flume · 2026-12-29 · completed

The steady solver passed mass, force and scaling checks.

## Question

Does the comparison obey the physical limits of a scaled open-channel experiment?

## Method

Check uniform-flow power-law limits in a no-bench trapezoid and a rectangular section. Test the cross-section solver at a Froude length scale of 20, scaling flow by length to the five-halves power and Manning roughness by the one-sixth power. Test exact zero overbank depth, dry and shallow limits and a vanishing interface drag. For the existing production geometry check equal area and speed at several element lengths.

## Measured

Conserve flow and force to numerical precision under the stated scaling. Treat a scaling failure as a bug and withhold any positive decision until explained or corrected.

## Results

Across tested geometries the maximum component imbalance was below 1.3 × 10⁻¹⁷ m³/s². Discharge scaling at a length multiple of 20 agreed within 1.2 × 10⁻¹⁵ in relative terms.

All four computational spacings retained the same area and speed. Dry depth, exact bankfull, zero drag, the trapezoid and rectangular limits passed.

## Physics

The equations satisfy the tested steady limits. Actual roughness and geometric similarity remain separate field questions.

## Prediction

These are software and physics checks. They do not measure forecast improvement.

## Decision

Keep the checks with the candidate. Do not infer full-scale accuracy from numerical similarity.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-units-check-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-units-check-20261229.json)
