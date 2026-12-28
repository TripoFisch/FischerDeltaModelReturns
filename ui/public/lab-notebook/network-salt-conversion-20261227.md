# Can fixed salinities reach the water without shrinking?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/network-salt-conversion-20261227.html) · Whole-system quality assessment · 2026-12-27 · completed

All 14 inlet assumptions round-tripped through the solver and field conversion. The five other open tidal configurations retained their original file hashes.

## Question

Can we correct the three regional salt scales and preserve every measured and fixed chloride control?

## Method

Declare fixed salinities explicitly, invert the existing field conversion once, and compare the concentrations seen by both inflow paths and the writer with the frozen regional settings.

## Measured

Reference seawater, round-trip precision, initial conditions, unaffected controls and invalid unit handling.

## Results

All 14 inlet assumptions round-tripped through the solver and field conversion. The five other open tidal configurations retained their original file hashes.

The observed chloride fixture stayed at 200 and 500 mg/L. All three input paths returned the specified salinity within 0.0000000001.

## Physics

Only a salinity input uses the inverse publication conversion. The model still transports chloride and never infers a unit from the number.

## Prediction

Tidal input units and present concentrations remain separate questions. This experiment did not score a forecast, fish response, held reading or competitor.

## Decision

Keep explicit units for the paired simulation and file tests. This isolated check alone cannot justify publication.

## Limitations

River concentrations remain assumptions. The density approximation limits conversion between salinity and actual chloride.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Original driver records stay outside the repository.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new network salt results.
- 2026-12-27 · Results checked on 27 December UTC. Keep explicit units for the paired simulation and file tests. This isolated check alone cannot justify publication.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/network-salt-conversion-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/network-salt-conversion-20261227.json)
