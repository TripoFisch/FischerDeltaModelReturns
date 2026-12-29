# Can a second Sherman Lake entrance carry a real tidal circulation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-circuit-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

An additional route creates exchange but moves the error to other stations.

## Question

A single widened section still cannot let the shoal fill while a deeper channel drains. Can two parallel paths with a shared opening resolve that missing motion?

## Method

Prototype a new north-south connection from node 354 into the western end of 297 at node 470 using only a share of the existing 297 storage, selected using the terrain. Add no new tidal prism. Preserve identity of old channels. Check initial states and the new salt inventory, convergence at low exchange and sensitivity to parallel length and partition. Screen independently from the widened channel, first at one date then across all six if admissible. Where a singular or ambiguous cold state prevents a fair trial, document the failure and try a different construction.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

A branch from node 354 to 470, taking 10% of 297’s section, reduced average relative error by 0.20% and won 13 of 15 strict comparisons against DSM2 QUAL, up from ten. Error averaged 598.60 against 616.17 µS/cm for DSM2.

The same change worsened 55 station periods by over 5%. A shorter 35% path and a long 80% path had 158 and 176 such losses. The longer 35% route stopped on a valve check.

## Physics

The trial permits circulation between existing branches while preserving the uniform-stage storage curve. Initial volumes still differ under the actual slope.

## Prediction

Better averages and more comparator wins do not outweigh the local losses.

## Decision

Reject the connection as implemented. Retain the map and volume controls.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-circuit-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-circuit-20261229.json)
