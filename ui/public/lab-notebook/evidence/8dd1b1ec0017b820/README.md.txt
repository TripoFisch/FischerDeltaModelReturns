# Flow and conductivity measured together

The same historical issue contained discharge and salt forecasts at Georgiana Slough (GSS), the Sacramento River above the Delta Cross Channel (SDC) and the Delta Cross Channel (DLC). No other flow gauge was substituted. The two main stations supplied sufficient net flow for 66 starts overall. The restricted channel never qualified. Some discharge files carried additional hours 342 and 348 past the final salt prediction. Those two values were removed before calculation. All times through the final salt prediction had to match exactly.

## Reading the comparison

* **lasting** is the earlier [tide and drift estimate](../delta_drift_context_20261231/README.md). Unavailable station starts keep their published forecasts.
* **flat** removes changes in the slowly varying level. The faster movements are retained. This control isolates the effect of the drift without requiring an alternative estimate of freshwater supply.
* **load** uses the lower tenth percentile of historical 25-hour conductivity means as an approximate background. The excess concentration is multiplied by the initial flow divided by the new flow, then bounded by past concentration range. This is a diagnostic dilution curve.
* **response** estimates the median slope of conductivity against log flow over well-separated earlier pairs. **lagged** uses the flow one block earlier. Both apply changes relative to the first forecast block.

The flow average is a 25-hour integral of the linearly interpolated Sturgeon discharge. Net and absolute flow are checked separately. The concentration response is a station estimate. It changes no salt flux or stored water in a channel. The later six-hour predictions may alias the tide. The **without** rows omit readings on December 15 through 17, including every forecast verified against them. The **second** rows select lead days 8–14.

## Reproduce

Use the earlier study's Python setup with its directory and this directory on PYTHONPATH. Use the frozen December 31 00 UTC archive. PRIOR contains the earlier drift-context series. Choose a new destination.

```sh
python -m pytest -q test_flow_memory.py
python lock_flow.py PRIOR/forecast.jsonl STORE/ledger/sf-bay-delta.sqlite NEW_FOLDER
python score_flow.py STORE NEW_FOLDER
```

The lock checks the previous digest and validates the clocks of the matching issued forecast. The separate scorer checks the new digest and verifies the first day and unmodified stations by exact equality. All 350 station-day controls must match.