# Reproduce the tracer transfer tests

The eight accompanying reports preserve all comparisons. Run the offline evidence checks with only Python’s standard library from the repository root.

```sh
python -IB tools/validation/bay_pressure_march_20261231/verify.py
```

## Input requirements

Use the fixed, read-only FIRST, DATA, GEOMETRY and RAW sources and the software versions in the [preceding study](../bay_resolved_corridors_20261231/REPRODUCE.md). The raw files belong to NOAA SFBOFS cycle 20261231T0300Z. The corresponding Sturgeon issue index SHA256 is 9ac29172448a0cd67a77996aa3badbfd9bc9ceef33b70d302e153c2f8d77a660. Do not substitute newer files. No Delta archive or station data is needed. The full reproduction requires access to the private frozen receipts. Use absolute paths and create a new empty directory for OUT. These instructions do not download data.

The source checks decode and compare the whole issued input, including forecast properties, before forming the water transfers. In the actual time integration, the solver accepts only the detached hydrodynamic interval, the starting concentrations and method choices. It has no clock lookup or access to later concentrations. The scoring code obtains the target from the original forecast after the trajectory. Stored initial and target hashes verify the three restarts and the whole run use identical fields. The mean and the vertical groups have separate hashes.

## Commands

```sh
set -eu
v="$PWD/tools/validation"
study="$v/bay_pressure_march_20261231"
survey="$v/bay_strait_20261229/sections.json"
export PYTHONPATH="$study:$v/bay_resolved_corridors_20261231:$v/gate_resolved_faces_20261231:$v/native_coast_mortar_20261231:$v/delta_bay_reference_flux_20261231:$v/delta_bay_linear_depth_20261231:$v/delta_bay_coupling_20261231:$PWD/python:$PWD/tools:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -BPs "$study/manufacture.py"
run_transfer() {
    script=$1
    shift
    python -BPs "$study/$script.py" "$FIRST" "$DATA" "$GEOMETRY" "$RAW" "$survey" "$@"
}
run_transfer single "$OUT"
run_transfer layer_run "$OUT/layers_2.json" --layers 2
run_transfer layer_run "$OUT/layers_4.json" --layers 4
run_transfer common "$OUT/common.json"
python -IB "$study/verify.py" "$OUT"
for report in "$study"/*.json
do
    cmp "$report" "$OUT/$(basename "$report")"
done
```

The [16 small tests](manufacture.py) cover a constant property, repeated counterflow, expanding volumes, a failed mass expectation after cancelling volume changes, link direction, local bounds, time isolation, rejection of broken mass and vertical ledgers and the variance split. The [offline checks](verify.py) cover all 23 overlapping masks, source identity through restarts, analysis weights, signed transfer, the clock, layer fractions and the scalar ledgers. Binary comparisons can differ under different numerical libraries.

## How to read the reports

* [Input](march_inputs.json) gives time support, counts, mask sizes, geometric checks and pressure mismatch at a half-hour interval. The [common-clock test](common.json) adds the gross water burden before cancellation and the root mean square split into mean and spatial components.
* [One group](transport_check.json), [restricted quadratic interpolation](balanced.json), [shorter steps](refined.json) and [both changes](refined_balanced.json) share the original concentration fields and bank definitions.
* [Two groups](layers_2.json) and [four groups](layers_4.json) compare independent and vertically coupled calculations. The field "steps" in independent metadata gives the minimum safe clock. The matched number in "matched_steps" is the clock actually used. The paired vertical results use the same steps.
* "net" combines currents between the same volumes before transporting concentration. "opposed" preserves simultaneous transfers. The suffix "_limited" applies a symmetric correction limited by both local concentration ranges. "hold" leaves the starting concentrations unchanged.
* All times are UTC. Differences for salinity are in practical salinity units. Temperature differences are in degrees Celsius. Bias is candidate minus source. The area weighting uses assigned original plan area. Volume weighting uses the source water at the target instant. Counts of improved or worse cells refer to absolute discrepancies compared with holding in that same volume. Changes of at most 1e-10 are ties. The profiles in "layer_rms" compare corresponding original sigma groups using their water volumes.
* In "water", "absolute_m3" sums absolute adjustments at every step. The individual steps can cancel within a half-hour block. In the layer metadata "absolute_volume_m3" uses absolute block totals, while the solver ledger "absolute_other_volume_m3" sums the absolute values at every individual step. The independent treatment admits different source amounts in each layer. The vertical transfer instead enforces matching shares. "other" in a scalar ledger is the signed quantity added by the unmatched water. "absolute_other" sums absolute scalar contributions before cancellation.
