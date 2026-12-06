# Gate current operator ladder

This frozen extension of the [32-transect Gate comparison](../gate_current_followup/README.md) separates native physical-depth sampling, production spatial patches, sigma-layer averaging, and the actual published mean/surface/bed kernels. It is a conditional historical diagnostic. It does not change production currents, fit a gain or lag, or demonstrate forecast improvement.

The production baseline is `0947a50229c36e3c7305c8599eb53cc81212a7bb`. `source-baseline.tar` contains the exact selected production modules and Bay configuration. The unchanged production `mesh.coarsen`, `element_mean`, `node_mean`, `element_depth`, `views_of`, and `match_crossings` functions are used directly. The protocol, coordinate bridge amendment, and partial-view time clarification were frozen before inspecting new scores.

## Observation and source support

All 32 February transects remain: 9,843 original ensembles, 1,653,624 exported bins, and 683,208 finite measured vectors. No missing observed cell is imputed. The preceding native and full-column-uniform results are reproduced to a maximum vector-component difference of 8.65e-15 m/s. This nominal-time ladder uses 19 of the 20 retained native hourly fields; the previous 12 UTC field served the earlier plus-30-minute probe. Complete file hashes link every used hour to the prior audit of identical `lon`, `lat`, `nv`, `h`, and `siglev` arrays across all 20 files.

The original USGS clocks, fixed PST conversion, nominal ensemble starts, and geographic-position interpretation are inherited unchanged. Exact five-acquisition averaging endpoints and geographic realization remain unresolved. There is no new claim that the strict benchmark gates are satisfied.

## Spatial, component and depth operators

The original 2017 netCDF classic files have zero `x` and `y` coordinates. The first unchanged production mesh attempt failed, and its source/log are retained. Before scoring, the amendment allowed metric coordinates from a retained contemporary template only after exact equality of its longitude, latitude, node order, connectivity, and bathymetry. Original 2017 `art1`, bathymetry, free surface, sigma coordinates and current fields remain in use. This is an explicit research compatibility bridge, not a demonstration that the current ingest accepts those historical binaries without adaptation.

The baseline Bay configuration produces 8,429 nodes and 13,163 triangles, with 46 open edges and 16 Delta edges. Each containing coarse triangle contributes its barycentric nodal weights. Each node contributes its exact production area patch; their product gives nonnegative donor-face coefficients summing to one. No point is relocated to nearby water. Complete geographic containment and the production nearest-12 candidate procedure agree on support for all 9,843 profiles. Witnesses expose all donor identities, coefficients, geometry, water depths, sigma interfaces, vectors and view bounds for 79 profiles and both brackets.

The source `u` and `v` standard names specify eastward and northward sea-water velocity in m/s. Spatial weighting keeps those components unchanged. The metric coordinate bridge is used for the production mesh, not to rotate the vectors. Its local metric-to-geographic Jacobian has about 0.30 degrees of axis rotation and about 0.2% scale variation. That is a separate contract to check in a future flux/correction review; this experiment does not infer a production defect or change a vector convention from it.

The source timestamp is decoded from the documented 2013-01-01 UTC epoch and integer day/millisecond fields. Both actual hourly brackets must support the observation. Positive-down physical depths below the instantaneous surface use `h + zeta` and the native sigma interfaces; no absolute ADCP datum is invented. Node-dependent source interfaces are retained for native and physical-first cells. The published view reconstruction uses the production shared, evenly spaced sigma convention, verified against every source field.

| Operator | Physical meaning and support rule |
| --- | --- |
| Native | Containing native face, local physical interfaces, complete measured 0.5 m cell coverage at both brackets. |
| Uniform native control | Full modeled-column depth mean at the native location. It preserves that full-column mean, not the mean over the observed subset. |
| Physical-first patch | Integrate every positive-weight donor over the same measured physical interval, then apply the production patch/barycentric coefficients. Every donor must cover the whole cell; no missing donor is dropped or renormalized. |
| Sigma-first patch | Apply production patches to each native sigma layer, interpolate coarse layers and water depth, then integrate the measured cell. This layer-retaining diagnostic is not a published 20-layer current product. |
| Actual current views | Full column, top max(2 m, first layer), and bottom layer. Each is a mixture of donor-specific physical-depth kernels, not one arbitrary ADCP depth. |

For a full-view observation, finite measured cells must cover the entire kernel at both brackets. For the separately labeled partial-view diagnostic, observations and model are restricted to exactly the same measured portion of the kernel. Each bracket is normalized by its own retained mass before interpolation of those normalized vectors. This differs from interpolating numerators and masses first. Both retained masses, minimum coverage, and unsupported profiles are public. A native-point control is integrated under the same measured coarse kernel where that is fully supported.

## Historical correction boundary

The [official California DSM2 catalog](https://data.ca.gov/@california-department-of-water-resources/dsm2) lists historical output archives. No historical crossing-hour forcing was found in the retained research paths. One HEAD and one bounded tail-range request to each of the listed 2023.01 and 2022.01 output archives returned HTTP 403 on compute; all requests and failures are retained. The separate 2017 historical-input listing does not establish the required crossing-output series. No further retrieval sweep was attempted.

Historical corrected-current scores are therefore absent. Modern forcing, daily aggregate outflow and fabricated crossing discharges are not substituted. Four separately labeled manufactured tests exercise unchanged production `match_crossings` with signed targets and two water levels. They establish a code invariant: the common barotropic increment changes bulk velocity and preserves view contrasts within float32 rounding. They cannot establish historical current accuracy or fix a vertical contrast by themselves.

## Reproduce and inspect

From the repository root, with Python, NumPy and SciPy installed:

```text
python tools/validation/gate_operator_ladder/reproduce.py
python -m pytest --import-mode=importlib tools/validation/gate_operator_ladder -q
```

The public replay verifies every manifest and paired-block hash, extracts into a fresh temporary directory, runs three standalone independent checkers, regenerates all result fields, and reruns the four production correction invariants. It does not alter retained evidence or require network access. Checkers write only to stdout unless an explicit new receipt path is supplied. Full original-source extraction additionally requires the retained USGS/native research files and template identified by their receipts.

For a standalone download, extract `evidence/reproduction-support.tar.gz`, then place `operator-witnesses.json.gz` and all eight `paired-cells-*.tar.gz` archives in the extracted `gate_operator_ladder/evidence` folder. Run `python gate_operator_ladder/reproduce.py`. `delivery-manifest.json` records all ten downloads. Each public file is smaller than 8 MB.

`results.json` retains all 3,240 cell/view panels, including both percent-good policies, depth bands, chronological thirds, all 32 transects and alternate weightings. `all-panel-metrics.csv.gz` provides one row per method/panel with differences; `transect-harms.json` explicitly lists all-depth and 30–60 m harms on the two new common masks. The prior native/uniform panels remain intact. Read [RESULTS.md](RESULTS.md) before interpreting an aggregate.

Compute used isolated systemd units under `fdmr-research-hour.slice`, with a 2 CPU / 5 GiB / zero-swap cap and one numerical thread. The primary extraction consumed 129.97 CPU seconds with a 793,624,576-byte memory peak. Original failures, baseline source, executed source hashes and resource receipts are retained.
