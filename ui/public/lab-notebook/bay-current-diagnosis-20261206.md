# Near-Gate current error: tides, radar resolution and native source cells

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-current-diagnosis-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

The weak near-Gate comparison persists with separate 500 m radar, native SFBOFS cells and shallower source views. Fixed tidal columns account for 85.5% of the raw 2 km inside-Gate squared error. Correct centered-hour averaging helps modestly, but no current repair is admitted. All negative results and exact common masks are retained.

## Question

Can timing, source extraction, coarse remapping or vertical sampling explain the near-Gate current mismatch without fitting away the error?

## Method

Freeze a descriptive mean/tidal/residual decomposition on every original 2 km Bay-owned point and mask. Use fixed M2/S2/K1/O1 columns to describe error, never to generate a fitted prediction.

Under the separately frozen radar-resolution protocol, evaluate unchanged raw/corrected Bay fields against verified 500 m radar coordinates on their own 336-hour common support, with zero and exact 24-hour repeat and every original region/block.

Declare 24 source hours at uniform 14-hour intervals before acquisition. Retain original NOAA response bytes, metadata and hashes; reconstruct all five coarse current/level/view arrays and require parity with frozen source caches before any new comparison.

At every fixed original 2 km and 500 m Bay-owned location, compare native containing-face 2 m/1 m/top/mean values with coarse 2 m on identical finite/wet masks. Retain missing faces and selected 20-layer values for offline arithmetic; never extrapolate to nearest water.

Separately declare a post-outcome speed/availability diagnostic without changing score masks. Check whether model speeds above 1 m/s coincide with missing observations; disclose provider QC and footprint limitations without claiming the model is true.

Scope a consistent future EN-to-projected-XY vector/flux/metric contract, without an isolated rotation in runtime or a claim that it explains EN-to-EN radar error.

## Measured

Vector RMSE, component and speed biases, all existing simple comparators and all regional/block harms.

Per-cell orthogonal mean/tidal/residual MSE, descriptive tidal amplitude ratios and phase differences, source/cache parity, native/coarse and vertical operator RMS differences.

All original/common support counts, native missing/dry exclusions, fixed speed-bin observation availability, archive identities and public-only numerical reproduction.

## Results

Inside the Gate on the unchanged 2 km cohort, raw 2 m RMSE 0.491794 m/s corresponds to MSE 0.241861 = 0.014273 per-cell mean + 0.206729 fixed tidal projection + 0.020859 residual. Tidal error accounts for 85.5%; this is description, not a fitted corrected forecast. Eleven of thirteen cells have M2 amplitude ratios 1.79–3.21, with mostly small phase differences and retained local exceptions.

Separate 500 m near-Gate radar supplies 51,385 pairs over 177 cells and 336 hours, all Bay-owned. Raw 2 m/corrected 2 m/zero RMSE is 0.549748/0.552187/0.449222 m/s. Inside the Gate 51,016 pairs give 0.544940/0.547413/0.449678; outside 369 pairs over 4 cells give 1.014847/1.015251/0.380976. Different grids prevent calling this a software-change comparison.

On 48,042 500 m inside-Gate repeat-common pairs, raw/corrected/zero/repeat RMSE is 0.532128/0.534574/0.443663/0.322097 m/s. On the stricter 45,922-pair time mask, physically centered-hour averaging improves raw 0.520649→0.504576 and corrected 0.522701→0.506525, while zero remains 0.440150. All three fixed time interpretations remain published.

All 24 source hours succeed, and u/v/level/u_views/v_views reproduce frozen caches exactly. No observed native face is absent or dry in either cohort. On 312 fixed 2 km inside-Gate pairs, coarse 2 m/native 2 m/native 1 m/native top layer/zero RMSE is 0.493039/0.520726/0.524416/0.525386/0.331022 m/s. On 3,654 500 m pairs it is 0.542758/0.560211/0.562777/0.563174/0.447523. Finer native sampling and shallower views worsen these radar scores.

Native/coarse 2 m difference RMS is 0.069975 m/s for the 2 km subset and 0.059819 for 500 m; top-minus 2 m RMS is 0.012651 and 0.010381. These fixed 24-hour operator results do not replace the full 14-day scores.

The speed-support diagnostic does not support missing-fast-hours as the main explanation: all 533 inside-Gate 2 km model samples above 1 m/s have observations; 3,833/3,835 slower samples do. At 159 eligible 500 m cells, availability is 92.670% above 1 m/s versus 92.679% at or below 1 m/s. Rounded observed speeds can slightly exceed 1 m/s, so a strict published-vector cap is not asserted.

Five manufactured tests pass. Independent 500 m review verifies 10,836 direct scalar checks with max difference 1.11e-15, every source vector exactly and exact Gate/observation/repeat masks. Public reproduction verifies 85 payload files and 209,043 numerical checks; maximum difference 2.85e-14 on compute and 6.34e-12 on Windows.

A separate centered-QR independent audit verifies 44,072 scalar checks across all eligible cells/four branches, descriptive phasors, weighted decomposition identities and every panel/block MSE/bias/count, with maximum difference 1.78e-15. This supplemental audit imports no producer decomposition routine.

## Physics

Source clock, components, cache extraction and matched support remain verified. Temporal support matters but is insufficient. Native coarsening and top-layer choice do not remove the error on the declared sample. A real EN/XY bookkeeping inconsistency needs a coordinated vector/flux/metric repair, not a velocity-only rotation.

## Prediction

No Bay forecast or dye improvement is demonstrated. Existing near-Gate fields still lose to strong simple controls; separate 500 m and native observations diagnose the weakness rather than admit a replacement. Physically better representation and demonstrated prediction improvement remain separate claims.

## Decision

Keep the original scores and all harms. Do not damp model amplitudes to fit radar. Obtain independent in-channel acoustic current records and the actual radar radial observation operator. Plan the consistent coordinate-vector research carrier separately; production fields and defaults remain unchanged.

## Limitations

Both observation products have different grids, footprints, depth and quality processing; their scores cannot be directly compared as the same observations. Radar processing metadata does not show why individual vectors were rejected or prove source-model amplitudes correct.

All dates are exposed retrospective development data; this is not an independent forecast holdout or an observed dye validation. Short harmonic records cannot fully separate every constituent.

Twenty-four uniformly spaced native hours diagnose source operators, not the entire 14-day native model. Original source arrays are retained privately by hash; selected layers suffice for public vertical arithmetic, not independent complete file extraction.

The 500 m outside-Gate sample is spatially sparse. Every insufficient/block panel and support loss remains in the full results. Lower depth-mean error does not make depth mean an appropriate radar-depth operator.

Independent 500 m review separately checks direct arithmetic/source masks; correlation/direction checks are reproduced with fixed public methods rather than independently reimplemented.

The EN/XY contract is a scoped follow-up only. No new-format native, Python or WASM implementation or trajectory improvement is claimed.

## Reproduction

Download manifest.json and all nine listed archives, verify SHA-256/bytes, and extract into one empty directory. Each artifact is below 8 MB; full paired source/native layer arithmetic is public.

With Python, NumPy and h5py, run python extracted/source/reproduce.py extracted --output reproduction.json. This requires no original forcing or network. Read README for the original-source acquisition/cache parity limits.

Run python -m unittest tools.validation.bay_current_diagnosis.test_diagnosis -v for manufactured decomposition, containment, layer-overlap and vector-error tests.

## Record history

- 2026-12-06 · Completed frozen decomposition, separately declared 500 m comparison,24-hour native source/operator and descriptive support diagnostics. Retained unsuccessful wrapper/pre-score attempts, every harm and all original study bytes. No production current change, fitted correction, commit or deployment by this study.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-current-diagnosis-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-current-diagnosis-20261206.json)
