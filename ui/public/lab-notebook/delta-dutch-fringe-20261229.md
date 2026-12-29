# Does represented tidal land still help when the opening and bed are changed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-fringe-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Neither a shallower western parcel nor the finer inlet fixes the reversal or salt error.

## Question

A single rough marsh is a strong simplification. Will any impact generalize to independent, physically plausible opening and depth treatments?

## Method

After an admissible west pilot, compare a narrower mouth and a shallow margin retaining only flooded land above the surface recorded at low water. Use one opening connected only at junction 223 if the parent channel meets it within one 274 model cell or 150 m. Record net area and added water inventory. Use identical water, concentration and boundary checks. Only evaluate all six after passing pilot criteria. No substitute for an unknown inlet bathymetry.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds. Use the same pilot veto as the primary test.

## Results

The shallow and 10 m cases start with 30,285 and 72,663 m³. They exchange 7.16 and 8.95 million m³ in both directions combined. In the fine run the integrated ledger discrepancy is about 0.0024 m³.

At the gauge the unmodified, shallow and fine cases have flow RMS errors of 58.49, 58.20 and 58.14 m³/s. The reversal timing error stays 33 minutes in all three.

Conductivity errors are 378.59, 387.94 and 388.53 µS/cm. No station window exceeds the 5% loss limit in the pilot. The regional mean conductivity error still rises in both alternatives.

## Physics

The geometric scenarios change the volume and exchange rate enough to test the idea. A larger exchange does not solve the missing salt supply.

## Prediction

Both alternatives fail the local gate for a six-start test. A small flow gain alone cannot qualify them.

## Decision

Keep the existing configuration. Resolve the actual feeder, its bed and sensor placement before testing direct storage again.

## Limitations

The finer face and shallow storage change conveyance and inventory simultaneously. A single trial cannot attribute the error to either effect alone.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-fringe-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-fringe-20261229.json)
