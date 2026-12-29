# Can dilution or background uncertainty get through the recurring instrument failures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dilution-reliability-20261228.html) · Delta salinity · 2026-12-28 · completed

None of the seven proposed increments survived both western probes.

## Question

A regional mean gain can rely on a single downstream gauge.

## Method

Test eligible approaches first under omit434 and low437. Test all survivors under low434, low117 and west434. Use lowest mean relative RMSE and then smallest worst loss to choose one to check across the entire family of 170 paired inputs. Compare same station and time on both sides, no target perturbations.

## Measured

Keep only after complete delta-ec-reliability tests and both matched QUAL windows. A partial run cannot qualify. Document and stop failures.

## Results

The two unweighted fractions passed when Sherman was omitted and lost a five-day comparison after a negative shift in channel 437.

Both weighted fractions and all three energy alternatives passed the negative shift but lost one five-day comparison when the Sherman increment was omitted. All failures took the result from 14 of 21 to 13.

## Physics

The same preparation that protects one case can remove useful support in the other.

## Prediction

The regional benefits are conditional on the starting observations.

## Decision

Stop at the first pair of probes. Keep these as experiments and retain the physical control.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Stop at the first pair of probes. Keep these as experiments and retain the physical control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dilution-reliability-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dilution-reliability-20261228.json)
