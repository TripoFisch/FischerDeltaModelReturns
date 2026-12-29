# Can an inactive branch leave the original hydraulics unchanged?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-closed-port-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Inactive equations were enough to alter the water solution.

## Question

The coincident split failed its identity test. Is the extra unknown sufficient to cause this, or do two independently solved wet orifices behave differently?

## Method

Keep the southern coefficient and initial flow exactly intact. Add explicit closed eastern and northern ports with zero flow at 318 and 319. Preserve all original opening columns and compare full warmup and replay volumes and flows and replay salinity to the original, in relative L2 norm. Also test two coincident openings merged analytically before solver assembly by adding the coefficients and initial flows. Verify exact identity of all assembled data against the original. Retain the failed split receipts. Do not extrapolate the success of an absent equation to a closed-port run.

## Measured

Require relative differences under 1e-5 separately on every start and identical input upon merging. If the closed control passes use this fixed two-extra-port network in the next trial. Otherwise diagnose before any adoption. No comparison can override an identity failure.

## Results

Every closed-port comparison exceeded the original discharge test even though the additional openings had zero conductance and zero initial flow.

The peak discrepancy in September was 576.84 µS/cm. Coincident orifices combined analytically reproduced their original coefficients.

## Physics

A changed linear system can perturb integration even with physically unused openings.

## Prediction

Closed apertures cannot support a skill claim on this solver layout.

## Decision

Reject the original fixed-layout test and require a clean control before comparing active geometry.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the original fixed-layout test and require a clean control before comparing active geometry.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-closed-port-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-closed-port-20261228.json)
