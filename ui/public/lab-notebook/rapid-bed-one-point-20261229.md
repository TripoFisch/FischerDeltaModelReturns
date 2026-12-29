# Can one known flow pin down the roughness of an otherwise unfamiliar channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-one-point-20261229.html) · Steep streams · 2026-12-29 · completed

A shallow-flow law nearly halved error on average but lost badly on one group.

## Question

A single water-level and discharge reading may be cheaper than measuring every obstacle. Can a change in depth then be extrapolated reliably?

## Method

Within each of the 44 flume setups use the lowest measured flow as the sole reference. Predict depths at all higher measured flows. Separately reverse the direction using the highest reference. Controls are Sturgeon wide-channel Manning, Chezy and constant velocity at the reference. Compare fixed-wall Manning, full-bed variable-power with constant scale chosen at the reference, and the low-submergence asymptotic depth exponent of two fifths. Use only fixed grade for the primary calculation. Keep all profiles grouped and compare the latter 33 configurations separately. A measured reference is more information than the ungauged comparison and cannot be mixed into it.

## Measured

Require lower depth RMSE, MAE, absolute bias, no rank block more than 5% worse, and agreement for high and low references. Verify monotone discharge and positive depth.

## Results

Using one low-flow reference per held bed, increasing-flow depth error fell from 12.04 to 6.26 mm. Using a high-flow reference and going down, it fell from 7.19 to 4.59.

On beds 12–20 the low-reference error increased from 3.50 to 7.44 mm. The high-reference error increased from 2.25 to 6.33 mm.

## Physics

A two-fifths depth exponent follows from the shallow limit of obstacle drag in a wide channel. It does not represent every obstruction.

## Prediction

This method had real losses even with a local reference reading. The extra measurement makes this a different test from the ungauged law.

## Decision

Do not apply a universal shallow exponent. Investigate where local measurements support one.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-one-point-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-one-point-20261229.json)
