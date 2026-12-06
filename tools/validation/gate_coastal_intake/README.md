# Gate/coastal input intake for #261

**A conditional historical, prescribed-boundary Gate diagnostic can start from retained source data without a new forcing download. A two-way real-geometry replacement is not yet specified.** The 2017 SFBOFS originals contain stage, full-column horizontal velocity, temperature, salinity, wind and surface heat-flux variables. The missing work is a declared pair of Gate cuts and ownership/remapping geometry, suitable initialization/spin-up, datum treatment, and responsive neighboring hydraulics. This inventory performs no hydraulic simulation, observation score, fitting or production change.

The design contract is retained as `evidence/reference-snapshots/docs/design/gate-strait-coast.md`. Configuration snapshots preserve exactly which definitions were inspected. Existing scientific packages remain untouched.

![Retained regional boundaries and the existing Gate reference line](evidence/available-boundaries.png)

## Concrete geometry available now

| Retained object | Exact available support | What it does not establish |
|---|---|---|
| Existing Gate parcel reference | `exchange.toml [mouth]`: Fort Point–Lime Point map line **[-122.4768, 37.8085] → [-122.4790, 37.8290]**, Bay-side point **[-122.42, 37.83]**. Existing serialized Bay geometry carries its triangle inside/outside mask. | It is a map-chosen parcel diagnostic, not surveyed hydraulic geometry, two ports, or a replacement ownership map. |
| Historical SFBOFS geometry | **54,120 nodes, 102,264 faces, 20 layers / 21 interfaces**; retained `h`, `nv`, lon/lat and sigma. Prior geometry SHA-256 **ff0b93431e44fed5749be5b7ff930a3cba4a9afa58f9be69da4bdffa35fbcd21** is identical over all 20 originals. Historical ladder mesh: **8,429 nodes / 13,163 triangles**. | Coarsening uses the explicitly conditional modern metric-coordinate bridge; it is not a demonstrated survey realization. Source model depths are not a new bathymetric survey. |
| Historical outer boundary | **46 edges**, longitude -123.022827 to -122.526001, latitude 37.591820 to 37.995693; retained coarse depth **16.957–79.770 m**. | This outer arc is far outside the Gate and does not define a Gate–coast port. |
| Historical eastern classification | **16 edges** in the ladder's Delta classification. | It is not the modern full network handoff inventory; do not interchange it with the 36-edge modern set. |
| Modern Bay/coast seam | **66 edges / 67 vertices on each side**, exact geographic-coordinate bijection; depth **7.66–68.20 m**. Both complete serialized geometry JSONs are retained locally and hash-checked. | Existing seam matching does not provide hydraulic feedback, datum reconciliation, momentum closure or a Gate port. |
| Modern coastal outer boundary | **94 edges**, actual retained extent **[-124.19344, 36.81242, -122.37777, 38.47873]** in west/south/east/north order; carrier depth **15–100 m**. Modern Bay–Delta has **36 edges**. | Use the actual archived geometry rather than assuming the nominal `coast.toml` box is the serialized boundary. Capped depth cannot supply full-depth ocean storage or bottom exchange. |

`evidence/offline/available-cuts.geojson` contains every retained edge's exact coordinates, source node indices, depths, period and lineage, plus the existing Gate parcel line. Endpoint order is explicitly **not** an admitted physical port normal. The notebook-compatible PNG is a geography aid; GeoJSON and JSON retain the numbers. Neither Bay–Gate nor Gate–coast replacement cut, parent-cell removal set, face overlap map, or lateral-lane partition has been declared here.

## Time, layers and physical variables

The read-only compute inventory verified **all 20 original files**, each **55,391,676 bytes**, against the prior complete-file hashes and URLs. They cover **2017-02-27 17:00 UTC through 2017-02-28 12:00 UTC**, hourly. The nominal ADCP ladder uses 19; the last file supported its prior +30-minute sensitivity. These are retained historical model fields retrieved in 2026, not an issued 2017 forecast archive.

| Quantity | Retained source support | Remaining requirement |
|---|---|---|
| Clock | UTC integer `Itime` days and `Itime2` milliseconds from **2013-01-01**; actual values checked against every receipt. Original `time` is days, unlike the modern seconds-based template. | Freeze substep/exchange integration and gap policy. Twenty hours do not automatically provide adequate spin-up. |
| Bed and level | `h` positive down, **1–110.240 m** over the native domain; `zeta` positive up. CF names reference a geoid; internally `h + zeta` gives the source water column. | No identified geoid realization, survey epoch, gauge datum tie or uncertainty. Do not equate these labels with NAVD88, MLLW or a specific geoid. |
| Interfaces and currents | `siglev` **21 × 54,120**, common evenly spaced fractions; `u/v` **1 × 20 × 102,264**, face-centered EN in m/s. All **40,905,600 values per component** are finite across the retained hours. | Use each cut's actual wet geometry, EN-to-normal/tangent transformation and conservative layer-overlap flux map. Finite is not physical QA. No `w`, `ww` or `omega` is present. |
| Temperature and salinity | Each **1 × 20 × 54,120**, node-centered; degrees C and source salinity units `1e-3`. All **21,648,000 values per variable** are finite. Temperature spans **7.830–13.161 °C**, salinity **-2.49e-8–33.4833** globally. | Preserve the small negative source values; declare any positivity policy rather than silently clipping. Density is not supplied directly: freeze equation of state, pressure and salinity/temperature conventions. Source salinity × volume is not automatically salt mass. |
| Atmospheric/surface forcing | Every retained file includes face EN `uwind_speed/vwind_speed`, plus `short_wave`, `net_heat_flux`, `atmos_press` and `tauc`; all variable shapes/units are retained in the metadata receipt. Wind values were checked finite. | The latter four were inventoried by metadata, not numerically QA-screened. Freeze stress/heat sign, averaging interval and energy conventions before use; alternatively declare an isothermal diagnostic. |

The authoritative file-by-file receipt and first-file variable metadata are `evidence/retained-inputs.json`. Primary original URL pattern: `https://www.ncei.noaa.gov/thredds/fileServer/model-sfbofs-files/2017/02/`, with exact filenames and SHA-256 values in the retained receipt. The first file is `nos.sfbofs.fields.n002.20170227.t21z.nc`, SHA-256 **2e3218203098e67989912e75c44ef666587fd11ff9ab3dec1079e84805f50e02**. No file was newly downloaded in this intake.

## Keep the modern archive separate

The existing compute archive `/srv/fdmr-compute/research/coastal-currents-20261204h/results/fields-h2/series.npz` is present, **187,941,801 bytes**, SHA-256 **300054746441f531f7da0dd9a91b52942b61a6e86055198c83be02df9004b86c**. It has **337 hourly timestamps, 2026-11-21 00:00 through 2026-12-05 00:00 UTC**, with raw/remapped and corrected Bay/coast current and level arrays, surface/bed views and top-level diagnostics. It is **not a complete 20-/40-layer thermohaline state archive** and cannot initialize the new layered module simply by treating these views as layers.

The geometry hashes are Bay **d1f129edcc89156c97da6b7adb027f7f223af2f7abd03277205867b693da294b** and coast **9a63412a938b98d2af39d0c123d761717e29942084f7961b39c97d3dd769a89d**. Actual serialized sizes are **8,170 nodes / 12,656 triangles** for Bay and **1,217 / 2,243** for coast. These intentionally differ from the historical pre-seam coarse mesh.

This modern archive must not be substituted into a February 2017 claim. No contemporaneous 2017 WCOFS full-layer boundary or DSM2 crossing-hour series is admitted by the retained evidence. The prior historical DSM2 HEAD/range attempts returned HTTP 403; those failed receipts are referenced, not replaced with daily DTO or present-day flows. The conventional coastal cache paths `/srv/fdmr-data/coast/sf-bay-delta` and its `levels` subdirectory are absent on compute; this does not prove absence on the operational runner, which was not accessed in this intake.

## Observation eligibility

The February USGS archive is retained at **20,801,090 bytes**, SHA-256 **e4d95ed5292a4c54d694ddc1745f1ea380ee2c906af94179846c2bca53f8d50d**. The prior decoder preserves 32 transects, 9,843 ensembles, measured depth intervals, flags, positions, EN vectors and cumulative discharge components. Its 683,208 finite measured cells yielded 670,138 native-support pairs. Those outcomes are already exposed.

Depth is relative to the moving surface, not an absolute bed datum. Authors' fixed PST conversion is retained, but the exact five-acquisition averaging endpoints and geographic realization remain unresolved. Measured versus extrapolated top/bed/bank discharge must remain separate; cumulative leader rows must not be summed. None of the existing full published-view kernels is fully observed. Thus the archive supports a conditional, reused-cohort operator diagnostic, not a newly independent forecast or full-section truth claim. No observation values were retrieved or rescored here.

## Bounded next intake, in order

1. **Use retained data first.** Declare two shore-to-shore Gate cuts and a corridor from the retained native mesh and the existing reference line, with a geometry-only selection rule. Freeze the native/parent faces removed from Bay/coast, bank faces, lateral lanes, cut normals and exact face/layer overlap. Extract only those cut/corridor arrays from the 20 existing files. Do not select cuts using observed prediction errors.
2. **Freeze the experiment's role.** Same-source 2017 stage/density/current boundaries can drive a one-way, prescribed-boundary diagnostic. A genuine two-way experiment still needs responsive Bay and coastal state equations, reciprocal transfers and common-interval budgets. Matching output fields or assigning them port names is insufficient.
3. **Resolve reference metadata before an absolute-stage claim.** Obtain the original SFBOFS bathymetry vertical-reference/survey metadata and transformation uncertainty, plus the USGS horizontal realization and WinRiver acquisition/configuration information. Start with these few metadata documents or existing archive members, not a new regional data download. The two port stages cannot be replaced by one remote tide gauge or a zero offset.
4. **Acquire only a declared missing time window.** If the chosen spin-up exceeds the retained 20 hours, request a bounded list of exact historical SFBOFS filenames around this event and preserve headers, size limits and hashes. If a distinct regional coastal source is required, first establish that its actual 2017 full-layer fields and datum/time contract exist; otherwise choose a separate modern experiment with its own observation eligibility. No modern forcing fills a historical gap.
5. **Freeze QA and verification before new scores.** Define density/heat/positivity conventions, valid wet interfaces, observation averaging support, layer candidates 1/2/4/8, lateral controls, numerical refinement and stopping rules. Keep failed/unsupported cases and all harm panels. Independent dates must be separately acquired and declared before outcomes.

## Reproduce without network access

From the repository root, with NumPy and SciPy:

```sh
python tools/validation/gate_coastal_intake/inventory.py --check
python -m pytest --import-mode=importlib tools/validation/gate_coastal_intake -q -p no:cacheprovider
```

The offline check reconstructs every boundary coordinate, matches the two modern seam partitions exactly, checks copied geometry hashes, rechecks all 20 original-file receipts and reproduces the inventory. `--out NEW_DIRECTORY` creates another inventory without overwriting an existing directory. `inspect_retained.py` can repeat the source-file inspection on compute using the paths in `evidence/compute-execution.txt`; it contains no network operation. A repeated remote inspection is not needed for offline verification.

The successful job ran under `fdmr-research-hour.slice`, one CPU, 2 GiB, zero swap, one numerical thread and `ProtectSystem=strict`, with writes allowed only in the new intake results directory. It used **1.523 CPU seconds** and **139.3 MiB peak memory**. The original permission failure under `fdmr` and a NumPy private-header API failure are preserved with the original script; the successful version uses public NumPy header readers. Three focused tests cover escaped paths, receipt mismatch refusal and header-only modern archive inventory. No original dataset permissions or contents changed.

## Scheduled salinity verifier status

Read-only inspection at **2026-12-06 05:35:39 UTC** found the finite verifier active, last triggered **05:05 UTC**, last service result **success**, next trigger **06:05 UTC**. Its v2 root contains completed T04 and T05 captures only: **nothing newer than T05**. No extra capture, provider fetch, refit, promotion or service change was performed. The prior T05 salinity evidence remains untouched.
