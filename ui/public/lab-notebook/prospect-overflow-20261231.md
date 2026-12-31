# Can water return over the Prospect Island overflow crest?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-overflow-20261231.html) · Forecast scoring · 2026-12-31 · completed

The trial crest passed water both ways, but our diagnostic reversed a sign. We preserved the six trajectories without scoring their forecast accuracy.

## Question

Does reversible overflow improve Miner and Sutter at high water without moving the error to a neighboring branch?

## Method

Check the published NAVD88 convention against the model driver, HYDRO v8.5.1 input identity and the permitted 7 ft crest. Add a third, reversible high-stage opening at node 307 to the original mapped basin experiment. Keep the same forcing and six open historical dates.

Compare simulated device flow to the submerged and free-outfall equations. Audit storage, continuity, direction and the implied pressure residual on the five-minute clock. Keep all historical discharges private.

## Measured

Flow direction, integrated transport in each direction, wet and submerged sample counts, pressure and flow-law residuals, stored-water consistency and numerical support.

## Results

All six primary numerics completed, but the automatic check compared an inward-positive opening against an outward-positive device by subtraction. The native equations require their sum. Disregard the original opening difference as a physical residual. All six acceptance flags from this experiment are unusable.

The wet-head pressure check is a separate problem. Its maximum was above 0.2 mm for the October and November trajectories. In the last run the largest direct flow discrepancy was 0.066 m³/s. Small depths near the crest can magnify the pressure equivalent. A corrected check must retain both measures.

The November 19 trial had 666 active five-minute endpoints, 266 with tailwater above the lip. At the computed levels, neglecting submergence increased the absolute flow index by 1.77 million m³. The numerical trajectory contained about 5.36 million m³ inward and 0.65 million m³ outward over 332 hours. These are provisional model diagnostics with failed checks, never measured volumes.

The original sensitivity placements and elevations carry forward to the corrected audit. No station outcome was opened for the failed device diagnostic.

## Physics

Submerged flow and recession out of the wetland can be important. A one-way overflow estimate cannot capture both effects. The simulation has not passed the numerical checks.

## Prediction

No gauge score was accepted. The planned neighbor and high-water screens remain mandatory after any numerical correction.

## Decision

Reject these acceptance flags. Preserve their original records, correct only the sign audit separately and rerun identical hydraulic inputs before interpreting station performance.

## Limitations

The ambiguous connection check invalidates the acceptance flags. Water-balance and maximum residual fields include warmup, while event and directional volumes are restricted to the paired clock. The overflow dimensions are design values. Surface height, true wetted width and the as-built location at that time were not surveyed in this experiment.

## Reproduction

Use the same private archive and setup as prospect_spur_20261231. Run test_overflow.py then overflow.py BASE REFERENCE RAW DATE:crest for each registered date. Never use its original opening_difference_m3s column to judge the native equations.

Run verify_original.py on the stored records. See correction.md and prospect_gate_check_20261231 for the separately registered audit.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject these acceptance flags. Preserve their original records, correct only the sign audit separately and rerun identical hydraulic inputs before interpreting station performance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-overflow-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-overflow-20261231.json)
