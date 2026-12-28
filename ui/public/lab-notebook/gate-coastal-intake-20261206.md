# Gate and coastal input inventory: historical layers available, replacement ports still missing

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-coastal-intake-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

Twenty retained historical SFBOFS files contain full-layer temperature, salinity and horizontal currents, plus stage, wind and surface-forcing metadata. They can support a conditional prescribed-boundary diagnostic after its geometry and initialization are declared. No two-port Gate replacement geometry, surveyed datum tie or responsive Bay/coast coupling is established by this inventory.

## Question

Which retained geometry and source fields can support the next real-geometry Gate experiment, and which missing contracts prevent a coupling or accuracy claim?

## Method

Inspect the proposed Gate-strait-coast design, source geometry receipts, archived model files and actual serialized Bay/coast boundaries without changing or downloading source data.

Verify all twenty historical original files against their existing complete-file hashes and timestamps; inventory variable shapes, units, component basis and finite support.

Reconstruct exact retained boundary coordinates, source node indices and depths, and check that the two modern seam partitions form a unique coordinate bijection.

Keep the February 2017 fields separate from the November–December 2026 coastal archive. Preserve unsupported datum, initialization, ownership and observation-support requirements.

## Measured

Twenty hourly historical fields span 2017-02-27 17:00 through 2017-02-28 12:00 UTC on 54,120 nodes, 102,264 faces and twenty layers with twenty-one interfaces.

Temperature and salinity each contain 21,648,000 finite node-layer values across the retained hours; eastward and northward current components each contain 40,905,600 finite face-layer values. Finite counts are availability checks, not physical quality assurance.

The separate modern archive contains 337 hourly timestamps from 2026-11-21 00:00 through 2026-12-05 00:00 UTC, with transformed current, level and view arrays on its serialized geometry. It is not a complete thermohaline layer-state archive.

## Results

Historical temperature, salinity, horizontal velocity, stage and wind fields are already retained. Surface heat-flux, short-wave, atmospheric-pressure and stress variables are present by metadata; those fields still need a declared numerical quality and sign convention. No vertical-velocity variable is present.

The existing Gate parcel line runs from [-122.4768, 37.8085] to [-122.4790, 37.8290], with Bay-side reference point [-122.42, 37.83]. This map-chosen diagnostic line is not a new coupling cut, a survey, or a two-port ownership partition.

Exact available boundary sets include 46 historical outer edges, 16 historical Delta-classification edges, 66 paired modern Bay/coast edges, 94 modern outer coastal edges and 36 modern Bay/Delta edges. The modern seam has an exact unique geographic-coordinate match on both sides.

Bay–Gate and Gate–coast replacement cuts, parent-cell removals, wet-face/layer overlap maps and lateral-lane geometry remain undeclared. The source bed and stage have geoid labels but no admitted realization, survey epoch or observation datum tie; suitable initial state and spin-up remain unspecified.

The offline inventory reconstruction, three focused tests and all 23 artifact hashes pass. The successful read-only compute inventory used 1.523 CPU seconds and 139.3 MiB peak memory under a one-CPU, 2 GiB, zero-swap cap. Both failed intake attempts and their original source are retained.

## Physics

This establishes source availability and boundary provenance. It does not demonstrate reciprocal water, salt, heat or momentum exchange, conservative replacement ownership, or a responsive neighboring hydraulic solver.

## Prediction

No new hydraulic run or current-accuracy score was performed. The February observation cohort is already exposed and its acquisition averaging and geographic realization remain conditional; this inventory provides no forecast-gain or independent-validation claim.

## Decision

Use retained historical fields first, freeze geometry-only rules for both cuts and parent removals, then declare remapping, datum treatment, density and heat conventions, initialization and spin-up. Limit any acquisition to the exact missing historical window or reference metadata. Keep a prescribed-boundary diagnostic distinct from a genuine two-way replacement.

## Limitations

The retained coarse historical geometry uses an explicitly conditional modern metric-coordinate bridge. Available model bathymetry is not a newly surveyed cross-section or a certified absolute datum transformation.

A twenty-hour source window does not establish adequate spin-up. Tiny negative source salinities reach -2.49e-8; any positivity policy must be declared rather than silently applied.

The modern coastal carrier uses a depth cap and does not provide full-column ocean storage or lower-boundary exchange. Its fields must not substitute for missing 2017 forcing.

No contemporaneous historical WCOFS boundary or DSM2 crossing-hour series is admitted here. Prior failed archive requests remain failed evidence; daily or present-day flows do not fill that gap.

No observation values were fetched or rescored. Exact acquisition averaging, measured versus extrapolated section support, initialization, and two-way hydraulic response remain unresolved.

## Reproduction

From the repository root, run python tools/validation/gate_coastal_intake/inventory.py --check. It reconstructs the retained inventory and boundary coordinates without network access or writes.

Run python -m pytest --import-mode=importlib tools/validation/gate_coastal_intake -q -p no:cacheprovider for escaped-path, receipt-mismatch and archive-header checks.

The compact archive retains the exact geometry JSONs, GeoJSON boundary coordinates, source/configuration snapshots, metadata receipt and execution logs. Original full model files remain on compute and are identified by URL, timestamp, size and SHA-256.

## Record history

- 2026-12-06 · Completed a read-only intake for the proposed Gate-strait-coast experiment. Verified twenty historical model files and exact existing boundaries, preserved failed attempts, separated modern forcing, and recorded undeclared replacement cuts and unresolved datum/initialization requirements. No model, forecast, observation score or production setting changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-coastal-intake-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-coastal-intake-20261206.json)
