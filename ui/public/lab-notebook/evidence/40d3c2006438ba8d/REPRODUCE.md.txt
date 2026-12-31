# Reproduce the North Bay study

The numerical reports are retained alongside the scripts. To check them offline using only the Python standard library, run this from the model repository root.

```sh
python -IB tools/validation/bay_resolved_corridors_20261231/verify.py
```

## Fixed inputs

A full reconstruction needs the issue archives. Keep them read-only. Do not use a moving forecast or a current station download in their place. Some of the following data are private frozen receipts. None are copied into the notebook patch.

| Variable | Required contents |
| --- | --- |
| FIRST | Frozen 20261231T0115Z cycle root including the versions directory. Used here for identical static mesh and handoff support. |
| DATA | Original Bay arrays, matched FDF and signed publication metadata for the 04:45 issue released at 06:37:35 UTC. |
| GEOMETRY | Matching bay.json and mesh.npz with original identity and clock preserved. |
| DELTA | Paired Delta and Bay quality files with the issued index, original geometry and source.json. The required receipt SHA256 is e289f4169cc3cb160e91a7fe9c37dc419abd89d2aac428eaefe0af1317fa1a15. |
| RAW | The existing checked [source files](../gate_resolved_faces_20261231/receipt_grid.json) for 03 UTC SFBOFS, 31 December 2026. This study made no new retrieval. |
| OUT | A separate writable, empty directory. Use absolute paths for all six variables. |

The [paired publication study](../delta_bay_reference_flux_20261231/README.md) and [source-grid study](../gate_resolved_faces_20261231/README.md) describe the archive contracts. The [seven survey routes](../bay_strait_20261229/sections.json), local display water and regional configuration are checked by digest. The fixed study uses Python 3.13.5 with the project FVCOM plugin, NumPy 2.5.5, SciPy 1.18.1, Shapely 2.2.0, pyproj 3.8.0, Clarabel 0.11.1 and h5py 3.16.0. Use one BLAS thread. Optimization precision and serialized floating-point values can differ with library releases.

## Run the tests

The path order keeps the study's short module names separate from similarly named programs elsewhere in the repository. The code reads only the earlier reports needed for the declared diagnostic chain. The flow, property and storage trials recompute the original geometry from the frozen inputs.

```sh
set -eu
v="$PWD/tools/validation"
study="$v/bay_resolved_corridors_20261231"
survey="$v/bay_strait_20261229/sections.json"
region="$PWD/regions/sf-bay-delta"
export PYTHONPATH="$study:$v/gate_resolved_faces_20261231:$v/native_coast_mortar_20261231:$v/delta_bay_reference_flux_20261231:$v/delta_bay_linear_depth_20261231:$v/delta_bay_coupling_20261231:$PWD/python:$PWD/tools:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -BPs "$study/manufacture.py"

run_study() {
    test_name=$1
    shift
    python -BPs "$study/$test_name.py" "$FIRST" "$DATA" "$GEOMETRY" "$RAW" "$survey" "$OUT/$test_name.json" "$@"
}
for study_name in corridor_inputs regional_check route_geometry route_sections lift_check budget_check layer_check dual_geometry dual_balance dual_links stream_check
do
    run_study "$study_name"
done
for study_name in pocket_geometry pocket_water map_check island_check
do
    run_study "$study_name" --region "$region"
done
run_study boundary_check --delta "$DELTA"
run_study path_check --delta "$DELTA" --region "$region" --boundary "$OUT/boundary_check.json"
run_study junction_check --delta "$DELTA" --arcs "$OUT/path_check.json"
run_study east_check --delta "$DELTA" --arcs "$OUT/path_check.json"
python -IB "$study/verify.py" "$OUT"
```

To confirm exact reproducibility on the recorded software stack, compare every output by filename with its committed counterpart. The offline validator also tests physical identities with explicit tolerances. The eight manufactured cases use only analytic data, including opposite currents carrying tracer when the net water rate is zero.

The [published comparison](README.md) and [technical notes](METHOD.md) distinguish an unsuccessful physical test from a failed verification. The latter should stop reproduction. Expected scientific failures, including impossible conservation and direction constraints, are required by the verifier.
