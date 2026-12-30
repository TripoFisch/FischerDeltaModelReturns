# Can a short hydraulic window return an empty time series safely?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/network-output-shapes-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Short runs and pool-only networks now return correctly shaped arrays even when no output is due. The solver still reports the initial channel state when requested.

## Question

A controlled test found that the native solver allows a report interval longer than the run, while its Python wrapper can fail. Can the proposed wrapper handle short windows and channel-free networks without changing existing nonempty runs?

## Method

Use the exact private candidate from the isolated hope216-empty-20261230 exercise only after reviewing changes and identifying all earlier evidence links. Preserve exact existing sources in the lab archive before altering shared code. Include no gated wrapper assumptions beyond the API in this module.

Verify analytically known empty shapes with and without channels and with and without points. Use the independent native interval and element-width checks, and test the normal stepped and batch routes. Verify that unsupported flooded output strides still fail. Run related solver, transport and network regressions. No promotion if a previously successful normal case changes data.

Use successful schema tests only to authorize a software correction. Store the unchanged source ID and new source ID, rerun on the private branch and leave release and deployment to the dedicated task.

## Measured

Array shapes, values and dtypes, preserved error conditions and related tests, unmodified runtime inputs.

## Results

Before the change, six of eight new checks failed. Two independent causes were an ambiguous reshape of an empty record and stacking an empty list for a network without channels. All eight checks passed with the candidate.

Seven-step pool fills returned seven, three or zero interval records at output spacings of one, two and eight steps. Every available storage record matched a known 100 m³/s inflow with the initial half step. The single-channel case kept its initial million m³ without inventing an interval.

All 69 tests in the selected network, transport, flood, breach and clock suites passed. The separate width check exercised links, open pools, multi-face flooded areas and a combined network. Earlier evidence references now point to the exact source versions used by those studies.

## Physics

The wrapper packs existing results and supplies an empty shape for absent rows. No continuity equation, bank exchange, model input or integration step changed.

## Prediction

No forecast gain is claimed. This prevents failures in diagnostic and short reporting windows.

## Decision

Adopt the tested array handling locally. Keep the existing restriction that flooded point histories require every step.

## Limitations

Robustness correction only. Time and geography tests cannot establish forecast accuracy or a gain in physical performance.

## Reproduction

With the native extension installed, run pytest on python/tests/test_network_output_shapes.py, test_native_output_clock.py, test_saint_venant_binding.py, test_shadow.py, test_shadow_transport.py, test_transport_flooded.py, test_flooded_ground.py, test_breach.py, test_dsm2_network.py and test_c1_speed_and_bank_storage.py.

The former wrapper can be recovered from the archived pump driver snapshot. Consult source.json to identify the exact revisions.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Six failures reproduced before adoption. Retained the independently checked source after all related tests passed. Previous notebook sources are preserved at their original revisions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/network-output-shapes-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/network-output-shapes-20261230.json)
