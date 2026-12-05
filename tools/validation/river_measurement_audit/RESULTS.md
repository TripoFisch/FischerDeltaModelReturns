# River measurement audit: what can and cannot explain the budget gap

The tested mainstem clock errors are much too small to erase the November upper-river mismatch. On the exact 246 covered hours of the November transfer case, the measured-inflow-minus-outflow residual is **−69.54 m³/s**. Giving every measured boundary a deliberately coordinated adverse **±5%** allowance still leaves an interval of **−101.12 to −37.97 m³/s**. A common adverse fractional envelope must reach **11.01%** merely to include zero. These are deterministic sensitivity assumptions, **not validated gauge errors or confidence intervals**. Unresolved storage and missing sources remain separate explanations.

The [plan](plan.json) was frozen before new field retrieval or sensitivity outcomes. The five windows are reused attribution diagnostics; no new independent event or forecast is claimed. [All raw numerical results, exact masks, source closure, execution and independent arithmetic checks](results_summary.json) are retained.

## Exact-support measurement scenarios

Each term retains its original sign: Wilkins + lower Feather + Bear + Colusa Drain − Ridge Cut Slough − Big Notch + Butte Slough − Verona. The eight boundary volumes reproduce the previous ledger in every window. Absolute flow is integrated separately, splitting linear curves at reversals, so negative Ridge Cut flow cannot artificially cancel its uncertainty contribution. Colusa mainstem is contextual, not an extra Wilkins-budget term.

| Window | Covered / nominal hours | Original residual, m³/s | Adverse 5% scenario range, m³/s | Common fractional envelope needed to include zero | Verona-only multiplicative change needed to close |
| --- | ---: | ---: | ---: | ---: | ---: |
| April initialization | 68.25 / 72 | -22.67 | -55.72 to +10.37 | 3.43% | -6.65% |
| April release pulse | 186 / 240 | +21.96 | -34.14 to +78.06 | 1.96% | +4.03% |
| April storm | 123 / 144 | -36.55 | -101.08 to +27.98 | 2.83% | -5.58% |
| Full November | 303 / 336 | -60.79 | -91.96 to -29.62 | 9.75% | -17.88% |
| November transfer | 246 / 264 | -69.54 | -101.12 to -37.97 | 11.01% | -19.97% |

The required Verona changes are diagnostic scales, not corrections. For example, reducing Verona alone by about 20% would mathematically close the transfer residual, but no independent event measurement establishes such an error. Every single-source required change and its nonnegative-multiplier feasibility flag remain in the receipt. No source was adjusted.

| Window | Includes zero at 2% | 5% | 8% | 10% | 15% |
| --- | --- | --- | --- | --- | --- |
| April initialization | no | yes | yes | yes | yes |
| April release pulse | yes | yes | yes | yes | yes |
| April storm | no | yes | yes | yes | yes |
| Full November | no | no | no | yes | yes |
| November transfer | no | no | no | no | yes |

The April mismatches are compatible with relatively small coordinated scenarios, so the ledger alone cannot distinguish modest measurement error from physical storage or lateral exchange there. The November transfer mismatch remains negative even in the 10% scenario. This does not prove actual measurement errors are below 10%, nor does crossing zero prove measurement error caused a mismatch. Qualitative individual-visit ratings and historical daily-record accuracy descriptions are different from documented instantaneous-series uncertainty. No probability or statistical significance is assigned.

## Fixed clock checks

Both sources were tested separately at −1 hour, −15 minutes, zero, +15 minutes and +1 hour; a positive shift moves recorded source timestamps later. No best shift was selected. Where shifted source support is incomplete, the reported sensitivity uses the intersection of every shift, with the zero case recomputed on that exact subset.

| Window | Wilkins all-shift hours | Largest absolute Wilkins change, m³/s | Verona all-shift hours | Largest absolute Verona change, m³/s |
| --- | ---: | ---: | ---: | ---: |
| April initialization | 68.25 | 0.285 | 68.25 | 1.167 |
| April release pulse | 184.5 | 0.796 | 185 | 2.422 |
| April storm | 122 | 0.495 | 122 | 0.656 |
| Full November | 303 | 0.467 | 303 | 0.387 |
| November transfer | 246 | 0.703 | 246 | 0.810 |

November retains its complete original covered masks. Its ≤0.81 m³/s transfer changes are small compared with the 69.54 m³/s original mismatch. The April release/storm intersections lose 1–1.5 hours in some source checks; the table does not compare those altered masks with an unchanged full-window residual. These are timestamp-error sensitivities at two mainstem sources, not a proof against all possible tributary clock problems and not travel-time calibration.

## Field measurements and datum evidence

The new fixed 2026 USGS retrieval contains 21 discharge measurements: nine at Colusa, six at Wilkins and six at Verona. Seventeen are qualitatively rated Fair and four Good; the recorded observing procedures identify ADCP measurement. Some share one field visit. There are no Wilkins or Verona visits inside the five declared budget windows. No adaptive substitute event was added.

Only two Colusa measurements have supported existing continuous data in the fixed diagnostic caches. Both belong to one April 23 visit, with explicit measurement times about 40 minutes apart. They remain separate; no nearest-date pairing or averaging is used.

| Colusa time, UTC | ADCP field flow, m³/s | Published continuous flow, m³/s | Continuous minus field |
| --- | ---: | ---: | ---: |
| 2026-04-23T19:16:20+00:00 | 430.416 | 427.584 | -0.658% |
| 2026-04-23T19:56:32+00:00 | 416.258 | 424.753 | +2.041% |

These visits may have calibrated the continuous rating and are not independent withheld truth. The instantaneous-versus-visit averaging duration is not available. Agreement at Colusa does not validate Wilkins or Verona, and two measurements in one visit are not two independent events. All 19 unsupported discharge comparisons and the unavailable field-stage datum ties remain explicit in the result. No current rating table was retrospectively applied.

On every requested original-mask endpoint, the retained mainstem NAVD88-minus-gauge-height differences are constant: −1.28 ft at Wilkins and −0.90 ft at Verona, with variation only at floating-point roundoff. This verifies transformation consistency in the retained products; both may share the same sensor and error, so it is not independent stage validation. Constant station offsets cancel temporal storage increments.

Fresh CDEC metadata explicitly places BSL stage in NAVD88 from October 2019. SB1–SB3 contain no explicit vertical datum or gauge-zero tie. Their listed station elevation 34 ft cannot supply that missing tie. The [metadata receipt](source-audit.json) and [raw source archive](source-evidence.tar.gz) retain these findings. Combining those station levels with a surveyed Sutter storage surface remains gated unless an independent benchmark connection is established.

## Audit, decision and reproducibility

Six focused tests passed locally and on the compute server. The bounded run consumed 0.692099 CPU seconds and peaked at 123,363,328 bytes (117.6 MiB), with zero swap. The configured limit was one CPU / 8 GiB; normal worker restoration and the active weather timer were verified.

An independent standard-library audit read the immutable SQLite, qualifier CSV and original raw provider archive without importing the experiment. It verified all five interval masks, 40 original signed volumes, 25 sensitivity rows, 50 mainstem clock cases, all five reversing Ridge Cut absolute-flow integrals and both Colusa comparisons. No arithmetic mismatch was found. A separate agent reviewed the implementation and physical interpretation.

**Prioritize independently measured omitted sources and storage while retaining measurement error as unresolved. Do not fit a residual-closing gauge bias.** The evidence narrows the plausible size of hour-scale clock effects but does not close the water budget, establish actual rating-error bounds, or demonstrate improved forecasts. The strict independent upper timing failure remains unchanged; flood-wave travel and pollutant-particle travel are different questions.

Run instructions are in [README.md](README.md). Canonical results: `/srv/fdmr-compute/research/budget-salinity-20261204d/measurement-analysis/run1`. Full result SHA256: `1794204b05d050216d03aae97b434967d223b5605d5dc193af927d0fd66c0657`. Source archive SHA256: `62f26b30a981cf016572cec41988e84ca0a1964a37a68b7e9a98ded88c1822ab`. Raw data, declaration, source manifest, independent audit and resource receipt are retained under the same research root; final receipts accompany the results.
