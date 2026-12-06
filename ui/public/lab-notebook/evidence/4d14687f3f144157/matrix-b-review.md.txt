# Independent Gate coupling review

This is a retrospective numerical review of the frozen synthetic matrix, with two finite storage columns. It supplies no observed Gate current, spill-return or Bay/coast forecast skill. Inputs and producer files were read only; every comparison below uses exact common recorded times, without interpolation or a favorable subset.

**Evidence integrity passes; simulation completion is 30 of 31.** The independent rerun passes **1,499,296 checks across 37,766 accepted steps**. `density_exchange-l2-dt60` stops at 4,380 s of its declared 44,712 s after 73 accepted steps. The next step is rejected with `ValueError: finite columns require wet layers and nonnegative inventories`; its before/after state hashes match. That supports the reported rollback, not successful completion or a diagnosis of which candidate inventory failed. The original witness remains intact.

## Conservation and manufactured repair

All accepted steps satisfy the declared absolute-plus-relative budget bound. The largest absolute residuals are:

| Inventory | Gate step | Basin layer step | Whole system step | Whole system cumulative |
| --- | ---: | ---: | ---: | ---: |
| Water, m³ | 3.815e-8 | 2.384e-7 | 1.525e-6 | 1.907e-5 |
| Salinity × volume, PSU·m³ | 1.309e-6 | 7.629e-6 | 4.622e-5 | 7.477e-4 |
| Passive dye, kg | 6.550e-14 | 1.137e-13 | 3.524e-12 | 1.182e-11 |

The seven homogeneous/stratified still-water cases retain zero velocity. The tidal constant-dye case preserves its declared 2e-6 kg/m³ concentration to a maximum difference of 2.202e-20 kg/m³. Both moving and reversal checkpoint replays reproduce every final array exactly and match the main witness. Their recorded forks are 22,380 s and 3,480 s; the reversal brackets coast-face net flow from −22.751 to +39.717 m³/s. This is an in-memory continuation check, not disk restart support.

The exact retained legacy-API fixtures confirm a genuine salt-content repair:

| Fixture, initially 100 PSU·m³ | Old export | Candidate export | Old unexplained creation | Candidate residual |
| --- | ---: | ---: | ---: | ---: |
| Full drain | 125 | 100 | +25 | 0 |
| Four-face partial drain | 140 | 100 | +40 | 0 |

Water residual is zero in both versions. These are salinity-content units, not kilograms of salt. The baseline and candidate extension identities are recorded in `analysis.json`; the repair is numerical correctness, not observational validation.

## Timestep, layers and grid

For each layer count, all three exchange timesteps share **747 exact times**, including the full 89,424 s endpoint. RMS differences in the three owner dye inventories are:

| Layers | 120→60 s, kg | 60→30 s, kg | Ratio of successive differences |
| --- | ---: | ---: | ---: |
| 1 | 0.017346 | 0.004370 | 3.970 |
| 2 | 0.016929 | 0.004271 | 3.964 |
| 4 | 0.016461 | 0.004159 | 3.958 |
| 8 | 0.016082 | 0.004055 | 3.966 |

Basin-level difference ratios are 3.988–3.989; coast-section discharge ratios are 3.790–3.793. These shrinking differences support temporal stability over this comparison, but are not error against truth or proof of an asymptotic convergence order. At four layers, the 60→30 s coast discharge RMS difference is still 21.514 m³/s.

At 60 s, successive 1→2, 2→4 and 4→8 layer changes give owner-dye RMS differences of 0.19470, 0.15154 and 0.06796 kg. Final coast dye is **14.8647, 14.3359, 13.8230 and 13.9415 kg**: its sign of change reverses at eight layers. This does not establish an optimal layer count. Density cases with four and eight layers both finish near 100 kg in the coast, yet their trajectories differ by up to **11.085 kg**; matching endpoints conceal transient sensitivity. Comparisons involving the failed two-layer density case stop at the shared 4,380 s and are explicitly partial.

**Along-channel grid sensitivity is much larger.** At four layers/60 s, changing 500 m to 250 m cells changes final Bay/Gate/coast inventories from **12.0777/73.1620/13.8230 kg** to **4.6122/88.6094/6.4771 kg**. The changes are **−7.4656/+15.4474/−7.3459 kg**, with a 6.0179 kg owner-inventory RMS difference. Fine cell inventories were summed over exact pairs occupying each coarse 500 m cell; their spatial RMS difference is 2.9278 kg. Only two grids were run. Tracer grid convergence is unresolved; this evidence cannot identify how much of the difference is numerical diffusion without another declared test.

Tightening all coupling tolerances tenfold changes any final owner dye inventory by at most **2.667e-5 kg**, far below the grid effect. The corresponding coast discharge RMS difference is 0.001569 m³/s.

## Release depth, mixing and opposing flows

For a 100 kg passive release, moving the initial slab from the top 10 m to the bottom 10 m changes final coast dye by **0, +0.8422, +1.1299 and +0.4422 kg** for 1, 2, 4 and 8 layers. The one-layer cases are identical because both releases become the same whole-column initial concentration. Neither release represents a floating or settling material.

At four layers, the top release ends with 99.062682 kg across all owners because the explicitly modeled external coastal withdrawal removes **0.937318 kg**; the bottom release has zero external dye loss. Their 1.129921 kg difference in final coast inventory therefore includes differing external removal as well as internal transfer. With vertical scalar exchange enabled, final coast dye increases by 0.277074 kg at 60 s and 0.277419 kg at 30 s. This is sensitivity to the declared mixing law, not a fitted improvement.

The primary four-layer run has **96 of 1,492 recorded states** with opposing layer-flow signs on at least one single face; 71 occur at the coast face. Raw counts increase with sampling frequency and must not be compared as event frequency. On the same 747 times, the four-layer 120/60/30 s runs have **51/46/45** such samples. These are vertical counterflow snapshots, not durations, independent events, or resolved lateral/headland circulation.

The primary top-release run records 14.838103 kg crossing Gate→coast and 0.077834 kg coast→Gate. Gross crossings can count material repeatedly. They are not unique export/return fractions or spill probabilities.

## Files and reproduction

`analysis.json` retains all 31 case metrics, exact common-time comparisons, failed-case records, extrema, input hashes and limitations. `audit-recheck.json` retains every independent audit metric. The portable `analyze.py` imports only the independently authored auditor, never the producer or native solver; no new simulations are run. Its independently rerun outputs are in `portable-reproduction/`; `portable-reproduction-check.json` confirms every numerical/scientific field matches the first analysis and the audit receipt is byte-identical. The original executed `analysis.py` is retained for provenance.

With NumPy installed, use explicit locations and a fresh output directory. Baseline files are optional, but must be supplied together to reproduce the manufactured repair comparison:

```text
python analyze.py --results CASE_RESULTS_DIRECTORY --audit AUDIT_SOURCE.py --baseline OLD_FIXTURE_OUTPUT.txt --candidate-baseline CANDIDATE_FIXTURE_OUTPUT.txt --out NEW_OUTPUT_DIRECTORY
```

Observation support, real basin momentum/heat response, lateral circulation, wet/dry finite-column behavior, spatial tracer convergence and material-specific transport remain unresolved.
