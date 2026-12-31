# Incoming signals on the Delta channel network

Read [the original conductivity reconstruction](../salt_slow_20261231/plan.md) and the fixed [test plan](plan.md) before comparing results. The date groups in this study are inherited from that reconstruction. They differ from the public comparison.

## Reproduction

Set PYTHONPATH to the model python directory and the following folders inside tools/validation, each ending in _20261231. Include delta_dispersion, salt_slow, salt_provenance, salt_vintage and river_memory. Use an environment with NumPy and SciPy. From this folder run the following against the original private ledger, the strict and vintage forecast files, and the published 04:45 UTC Sturgeon Delta geometry of 31 December. The receipt and seal.py identify each input by digest. Supply a new working folder for the forecast command.

```
python -m pytest -q test_spread.py
python seal.py STORE/ledger/sf-bay-delta.sqlite slow.jsonl vintage.jsonl geometry/delta.json NEW_FOLDER
python evaluate.py STORE NEW_FOLDER
```

The forecast command independently reproduces the strict histories. It never opens the verification database. The evaluator checks the forecast signature, verifies 791 primary gauge rows and all 210 original summary rows, and scores the four alternatives. The first comparison script expected subgroup rows at station level in the prior table. That table only included principal windows. The check now follows its published schema. No predictions changed.

## Physical interpretation

The conductance of a reach is proportional to cross-section area times dispersion length divided by length. The original model multiplies dispersion length by absolute velocity. Taking the same reference speed throughout here makes the unknown common scale cancel. At a channel centre represented by two half reaches this gives a weighted discrete Laplace equation. Eliminating unobserved nodes leaves boundary-to-boundary conductances. Dividing the other outgoing conductances by their sum gives that centre's weights. A donor behind another gauge on a single path cannot double count the nearer source.

The open case uses channel connections alone, excluding gated channels even when they were open in reality. The pool case joins the ungated main pool openings, excluding floodplain subcells. Neither variant models actual gate operations. The ratio variant scales each change by the receiving gauge's last recorded concentration relative to that at the donor. The store variant smooths the transferred change in a first-order store. Its input varies linearly between predictions. The local tidal estimate remains in all cases. Negative predicted concentrations trigger a return to the strict local curve for the entire launch. No values are clipped.

## Tables

* receipt.json gives coverage, geometry and forecast identities. Eligibility counts include both sampling schemes and must not be summed as independent issues.
* weights.json records every source, weight and eligible method for each station start. An empty map or fewer than two donors means no proposal. Eligibility also requires a nonnegative prediction.
* focus.csv shows the individual controls and each alternative. The labels full, day14, late, newest and newestAll denote the 14-day sample, its final day, a later three-day sample, a later one-day sample and the alternative selection of all eligible one-day starts.
* stations.csv and summary.csv include gauge errors, distinct readings and paired controls. The regional RMSE column is the median gauge error and MAE is pooled across all pairs. Slashed groups show sensitivities, not additional independent forecasts. All errors use µS/cm.
* checks.csv gives the decision criteria. A failed gate cannot be repaired by omitting a station or scoring only its best dates.
