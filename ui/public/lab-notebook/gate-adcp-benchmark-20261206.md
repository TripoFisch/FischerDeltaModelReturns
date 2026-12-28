# Gate ADCP: full raw audit and a conditional historical current comparison

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-adcp-benchmark-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

All 59 USGS files are decoded, with repeated clocks, appended sections and measured versus estimated discharge preserved. One separately frozen February 2017 native SFBOFS snapshot beats zero overall but loses in the deep equal-profile panel. Averaging and geographic support assumptions keep this a conditional diagnostic, not validated forecast skill.

## Question

Can original Gate ADCP surveys support independent historically matched current validation without invented clocks, depths or missing data?

## Method

Freeze full-source parser/eligibility protocol before parsing; retain all 59 original file hashes, all source sentinels, reference/navigation/depth/averaging metadata and every failure.

Read primary paper appendix clocks and reconcile seven usable June transects against all nine raw files. Audit raw/elapsed clocks and exact duplicate content independently.

Probe actual NCEI monthly archives, native metadata and time values for all three campaigns, retaining older-layout failures and empty AWS prefixes separately.

Before retrieving currents, freeze one 2017-02-27 18 UTC native snapshot and first-transect ensemble starts within plus/minus 5 min. Use containing native faces, node-dependent sigma-depth overlap over observed 0.5 m cells, wet/finite/full-depth support and identical zero comparator.

Retain all finite and percent-good 100 panels, fixed depth groups, bin-weighted and equal-ensemble scores. No fitted phase, bias, current correction, nearest-water relocation or invented averaging interval.

## Measured

Raw units/reference/navigation/quality/depth support, sample clocks, cumulative discharge components, source hashes and parser failures.

Historically coincident nominal-time vector RMSE, component/speed biases, common-mask counts and all deep-panel harms.

## Results

All 59 files yield 53,258 exported ensembles and 8,843,688 bins. Independent raw-token traversal verifies every file/hash and component-valid count.

Primary tables explicitly use fixed PST in all campaigns. June has 8,104 repeated header-clock records and 358 elapsed-time reversals; exact endpoint closure does not repair interior ambiguity. February clocks/elapsed time agree and are monotone, but five-acquisition integration bounds are not exported.

June raw GGA files 003/004 are absent from the paper's seven usable transects; both remain decoded and no unsupported causal rejection reason is asserted. Three March files concatenate headers, and 1,335 identical appended ensembles occur across files 023 and 027.

Historical source archives are accessible. Native files use epoch 2013-01-01 UTC, 20 sigma layers, 54,120 nodes and 102,264 faces. One 55,391,676-byte original 18 UTC field is retained by hash.

Conditional snapshot: 122 profiles, 12 native faces and 9,858 supported bins. Raw/zero vector RMSE 0.684224/1.196634 m/s; equal-ensemble 0.640526/1.102447. Percent-good 100 retains 9,653 pairs and gives 0.681151/1.205109.

Deep harm remains: 30–60 m equal-ensemble raw/zero RMSE 0.899356/0.809833 m/s. Shallow speed bias is about -0.51 m/s and deep bias about +0.53 m/s. 131 finite measured bins lack full model depth support; 10,507 exported bins lack finite observed vectors.

Fifteen tests pass, including nonfinite-depth refusal. Public independent scalar arithmetic checks 32,602 quantities to 1.42 e-14; original native/ASCII checks verify 43,848 more. The finite-interface repair leaves scores byte-identical.

## Physics

The current archive supports a meaningful native-grid historical diagnostic. Cumulative discharge, sample clocks, appended sections and moving-surface depths materially affect observation support. No absolute water budget or new physical correction is validated.

## Prediction

Native raw source beats zero overall in this one ten-minute segment, but deep equal-profile harm persists. Exact averaging bounds and geographic realization remain assumptions; this does not establish historical overall skill or any forecast gain.

## Decision

Keep production unchanged. Resolve acquisition/averaging/geographic support and file-section identities, then freeze a broader comparison with bracketing native historical fields. Continue excluding provider-bad contemporary CDIP currents.

## Limitations

Single spring-tide snapshot and moving transect; no full-tidal-cycle or spring-neap validation.

Source sample starts are nominal times within plus/minus 5 min of the model instant; no reconstructed averaging bounds.

Comparison conditionally assumes compatible conventional GPS geographic coordinates; USGS realization/accuracy is undocumented.

Bin counts are correlated and include raw export duplicates in intake totals; no significance or independent sample claim.

Public compact evidence reproduces arithmetic; original full source extraction requires the separately retained ZIPs/native file.

## Reproduction

Run python tools/validation/gate_adcp_benchmark/reproduce.py for offline receipts and scalar arithmetic.

Run python -m pytest --import-mode=importlib tools/validation/gate_adcp_benchmark -q for 15 tests; see README for full original-source rerun.

## Record history

- 2026-12-06 · Completed frozen full-source audit and separately frozen historical nominal-time snapshot diagnostic. Preserved failed parser/metadata attempts, every source and mask hash, independent checks and depth harms. No production current change or forecast-gain claim.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-adcp-benchmark-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-adcp-benchmark-20261206.json)
