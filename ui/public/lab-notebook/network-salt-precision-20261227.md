# Does the map file preserve the corrected salt values?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/network-salt-precision-20261227.html) · Whole-system quality assessment · 2026-12-27 · completed

All 7,296 salinity values, including the gate passage, passed the same file test using 32-bit storage.

## Question

Can the three tidal files meet the same readback tolerance without losing the mixing diagnostic?

## Method

Use existing 32-bit storage for salinity in the three networks, compare to compact output on the same frozen tides and flows, and read back each field after adding the stratification diagnostic.

## Measured

File error, byte cost, channel and gate coverage, level and flow identity, depth, mixing diagnostic and original salt tests.

## Results

All 7,296 salinity values, including the gate passage, passed the same file test using 32-bit storage.

The largest error was 0.000001904. All three retained their stratification indicator. The earlier hydraulic and transport results reproduced exactly.

Storage increased by 14,592 bytes over the two days in all three networks combined.

## Physics

Only the storage precision changed. Preserving that setting when adding the mixing indicator prevented a second rounding step.

## Prediction

Tidal input units and present concentrations remain separate questions. This experiment did not score a forecast, fish response, held reading or competitor.

## Decision

Retain the unit correction together with 32-bit salinity in these three networks for release checks. No past issue changed.

## Limitations

The experiment was local. Production rollout and independent validation of water conditions remain separate.

Of 117 targeted Windows checks, 116 passed and the publication-link test required symlink privileges unavailable here. Require Linux CI before rollout.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Original driver records stay outside the repository.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new network salt results.
- 2026-12-27 · Results checked on 27 December UTC. Retain the unit correction together with 32-bit salinity in these three networks for release checks. No past issue changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/network-salt-precision-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/network-salt-precision-20261227.json)
