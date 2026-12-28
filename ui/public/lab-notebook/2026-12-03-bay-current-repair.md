# Repairing unrealistic Bay currents at Delta crossings

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/2026-12-03-bay-current-repair.html) · Bay and coastal interfaces · 2026-12-03 · completed

The correction removes an extreme current artifact while retaining crossing flow budgets. Independent current accuracy at the affected slough remains unverified.

## Question

Were enormous published currents caused by the physical flow, or by how Delta discharge was imposed on the Bay mesh?

## Method

Replayed archived November 19 and 26 fields with the original and corrected crossing assignments and flow correction.

Changed the shoreline-face search and drove the potential solve with the physical discharge residual; recovered normal face velocities after interpolation. Tested wet connectivity and decoded published files.

Ran the actual compiled parcel engine in three triangles at the problematic crossing and exercised the coastal consumer at eight archived source times.

## Measured

Depth-mean node and particle velocities, all crossing discharge budgets before and after file packing, sea and land-face residuals, and one timed 24-hour correction call.

## Results

At November 26 08:00 UTC the problematic published node speed fell from 24.865 to 0.461 m/s. The three parcel probe speeds fell from 19.416–23.101 to 0.347–0.391 m/s.

Across 600 crossing-hours the largest pre-packing discharge mismatch was 0.000531 m³/s. The largest decoded mismatch was 1.8105 m³/s on a 5,287.131 m³/s target.

The coastal consumer's largest crossing mismatch before packing was 0.00455 m³/s. One in-memory correction call took 3.93 seconds before and 1.33 seconds after; this is not a whole-cycle speed benchmark.

## Physics

Improved: the numerical amplification and wrong shoreline assignment were repaired, and the crossing budgets remain checked.

## Prediction

Not established: these are replay and conservation checks, not an independently measured current-skill comparison.

## Decision

Retain the correction. Verify affected currents against observations and continue checking the Bay–ocean interface.

## Limitations

The local particle probes do not validate a full spill track, re-entry probability or dispersion.

Depth-mean model currents and surface radar observations have different vertical support.

## Reproduction

Run tools/validation/bay_crossings.py with the frozen region, Bay fields, Delta publication and replay day described in the supporting report. The report gives the exact command and input paths.

## Record history

- 2026-12-04 · Retrospective notebook write-up from the existing report and retained evidence. The experiment date and any original frozen declarations are separate from this write-up; no new run is claimed.
- 2026-12-04 · Preserved the previously published source evidence byte for byte before the nearshore repair changed the working implementation. This prevents later code edits from replacing the historical evidence; experiment measurements and decisions are unchanged.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/2026-12-03-bay-current-repair.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/2026-12-03-bay-current-repair.json)
