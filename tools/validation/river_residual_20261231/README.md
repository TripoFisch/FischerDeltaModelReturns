# Reproduce the supply-balance experiment

Start from a private copy of the same survey store, verified numerical forecasts and archives as the Feather and Vernalis studies. The digest checks require the original bytes. Use the Feather and Vernalis Python paths plus these directories under tools/validation with suffix _20261231.

* vernalis_columns
* vernalis_gap
* vernalis_trace
* vernalis_transfer
* feather_transit
* feather_arrival
* river_residual

Use unique private output paths. Here transit and vernalis are the trajectory directories from the earlier two studies. The first command checks limiting behavior. The second reads only the input windows and recreates the donor geometry. The third verifies the frozen predictions and earlier controls before reporting results.

```sh
study=tools/validation/river_residual_20261231
python "$study/test_residual.py"
python "$study/reconstruct.py" "$work/agency2/paired.jsonl" "$store/cnrfc-issues" \
    "$work/response/family.jsonl" "$work/offset/offset.jsonl" \
    "$store/ledger/sf-bay-delta.sqlite" "$store/fdmr.sqlite" \
    "$private/transit" "$private/vernalis" "$private/balance"
python "$study/compare_balance.py" "$private/balance" "$store/fdmr.sqlite" \
    "$work/response/family.jsonl" "$store/cnrfc-issues" \
    "$private/transit" "$private/vernalis" tools/validation/vernalis_gap_20261231/changes.json
```

All flow errors are in m³/s. Branch is the earlier approach that eventually returns to the raw flow sum. Sparse is that earlier approach with a direction check. Constant keeps a fixed residual and the existing input bridges. Anomaly uses forecast changes at every inlet. Fraction scales each change by the observed fraction transmitted. Agreement accepts the change shared by three different transit times. None uses future readings at the outlet.

At Vernalis comparison is CNRFC at native hours. At Boyd’s Landing comparison is the public forecast at common recorded times. Issued span means the available agency duration. The main 14-day and first-day scores preserve every matched unedited quarter hour. Trace tables show the separate retrospective impact of setting aside the two flagged observation times. The gates in checks.json use raw data. The earlier 143 aggregate comparisons must reproduce exactly in count and within the prescribed arithmetic tolerance in error.
