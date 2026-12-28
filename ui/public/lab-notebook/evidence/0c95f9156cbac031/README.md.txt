# River travel time, Freeport and the tidal marsh

Research on 27 December 2026, Sturgeon 2.1.2 with local watershed repairs. The nine named plans in this directory precede their tests. April and November measurements come from frozen research inputs, not an operational feed. The older scorecard archives are historical comparisons. No forecast was reissued and none of the protected future validation windows was used.

## What changed locally

The model had measured travel by counting whole cells. It also treated the last gauge as if it were at the mouth, which could make a pulse appear early. Split integration cells at gauge positions, integrate inverse wave speed along the reach, and subtract the times at the actual source and destination. Use the same clock for release scenarios and their joining tributaries. When reporting ensemble support, allow for any upstream back projection. Preserve end-of-cell coordinates for older diagnostics.

The second repair concerns Freeport. A final full moving-average window was being lost. During a hold the computation could also keep averaging past the end of the observations, treating part of one tide as an estimate of net discharge. Stop at the last measured sample, use the full window span with the existing minimum observation coverage, and carry that mean forward. A stale provider series with no future data follows the same path. The live provider case still needs separate evidence.

These are local corrections to reproducible numerical errors. The original ten Gridley issues still lack their hourly input files here. They still score 7.88 m³/s on day 14 against 0.92 for the last observation. No skill claim follows from the synthetic routing tests.

## What the checks mean

All flow errors are RMS differences in m³/s on matching timestamps. Time ranges are UTC unless specified. A negative bias means the model ran low. The experiments share data and adjacent forecasts overlap.

- **River timing.** A water speed of 1 m/s gives a 1.5 m/s wave in the existing kinematic approximation. The controlled Feather wave needs 22,479 s from Boyd’s Landing to the final cell centre. The old lag was zero. Checks span 29 configured reaches, including the Colorado fixture. All centre and gauge times now agree with distance divided by wave speed to a microsecond. A release pulse carried 8,100 m³ and the tributary doubled it. Every checked volume closed. The previous imposed Gridley discrepancy still causes about 7.81 m³/s of error on day two.
- **Sacramento replay.** Run the existing six-case budget with component ablation against the frozen April operation release and later storm. All 180 comparisons across five gauges, nine predictors, two periods and two aggregations retain the same pair counts. The largest error change is below 0.0002 m³/s. All five reach ledgers and the network ledger agree. This main-stem benchmark barely exercises the reach below a last gauge. The measured future releases make it a conditional replay.
- **Gridley.** For a three-hour trip, add the difference between the most recent release that can reach the target and the release three hours before issue to the measured station flow. Use no later observation. At hour three, holding steady scored 4.89 in April and 1.79 in November. Taking all changes scored 1.50 and 1.80. Carrying only hourly changes at least 10 m³/s and eight percent of the larger flow scored 1.20 and 1.79. Six large increments in April contributed to seven starts at that lead. November had none. The three-hour lag was fixed before scoring. Reporting latency and subsequent revisions are unknown.
- **First Mallard.** Fit a constant and two harmonics to paired observations and predictions at exact times. The 12.42-hour component in the first group had a median amplitude of 371 µS/cm at the gauge, 80 in Sturgeon and 554 in DSM2. Median absolute separation from the measured peak was 3.70 hours for Sturgeon and 1.32 for DSM2. Weak amplitudes make fitted timing uncertain. Mean bias accounts for 58 to 65 percent of the squared conductivity error in the four substantial groups. First Mallard still beats DSM2 in total conductivity error. These are separate issues of mean and tide.
- **Shared flow.** Decompose the three errors at each common sample into their mean and departures from it. The mean component accounted for 60 and 57 percent of squared error in December 5–10 and 15–25. Summed flow errors were 84.18 and 97.86 against DSM2’s 82.64 and 95.85. The 24.8412-hour diagnostic requires continuous coverage and retained 312 and 258 centres. The shorter filtered series have different time support.
- **Measured water balance.** Earlier data provided 1,779 joint observations of the two branches and the main stem with both Freeport identifiers at zero, three and six hours earlier. The upstream feeds nearly duplicate one another. Of the centered daily windows, 1,309 retained at least 90 percent of their weights. At the fixed three-hour travel time, downstream sum minus upstream averaged +12.72 m³/s. This includes storage, lateral flows, travel and gauge errors. It is not a calibrated source term for December.
- **Freeport.** Over 687 overlapping November hourly origins with complete previous and following 25-hour windows, a no-provider boundary missed the next tidal mean by 38.87 before and 36.55 after. This matches the last complete mean. No archived provider series was applied. An offline trial connecting two independently averaged records suppresses the synthetic false pulse and retains a continuous linear trend. It needs at least one supported forecast window and cannot verify the real provider transition.

## Reproduction

From the model repository use the project Python environment with the matching native extension. The supplied CSV, the evidence under `watershed_flow_20261227` and the original `scorecard_20261225/thirtyfirst` files suffice for the portable analysis.

```sh
D=tools/validation/bay_clock_20261227
python -B "$D/verify.py"
python -B -m pytest -q python/tests/test_river_wave_clock.py python/tests/test_tidal_mean_hold.py
```

The two patches preserve the repairs and tests. Run `wave_clock.py` and `freeport.py` on the previous code to reproduce the two control files. Use the earlier routing module from revision 511623e1 for the original `watershed_flow_20261227/verify.py` synthetic trajectory. Only its issued controls are comparable across timing changes. Use `history_source.py RESEARCH_ROOT EMPTY_OUTPUT_DIRECTORY` to extract SI observations from read-only historical snapshots. The extraction script checks before and after hashes. For the April test run `tools/validation/river_budget/run.py REGION DATA OUT --transit-plan PLAN --element-m 1000 --component-ablation` separately with each routing module. Pass the two result files to `april.py`. The archived inputs, program and output hashes are in the April comparison.

On Linux the 2.1.2 Python sources and corresponding native Rust module were staged in an isolated directory. The native module was built offline with the locked dependencies. A resource-limited, unprivileged research job ran the tests. The separate installed model and production data were left untouched.
