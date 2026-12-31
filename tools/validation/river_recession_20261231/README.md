# Late river flow after guidance ends

Use the [river-seasons](../river_seasons_20261231/README.md) environment and the unchanged private archive produced by [river-duplicate-columns](../river_duplicate_columns_20261231/README.md). Add river_seasons_20261231 to PYTHONPATH. Run the following steps separately. The verifier recomputes 208 previous reference scores before accepting the late forecast results.

```sh
q=tools/validation/river_recession_20261231
python -m pytest -q "$q/test_recession.py"
python "$q/recession.py" seal "$expanded/forecasts.jsonl" "$new"
python "$q/recession.py" verify "$new" "$store/fdmr.sqlite" "$expanded/stations.csv"
```

The model family follows the [streamflow recession analysis in Hydrology and Earth System Sciences](https://hess.copernicus.org/articles/27/4279/2023/). We tested specific exponents as hypotheses. The paper does not establish their applicability to these California reaches.

Let the flow above the floor at the end of guidance be Q and its fractional daily rate of decline be k. The linear reservoir yields Q exp(−kt). The second rule yields Q / (1 + kt/2)². The last rule uses the second form above a protected floor, with downstream flow at the forecast start limiting the size of the falling pulse. The terminal forecast is identical in every branch. DJF, MAM, JJA and SON label the months of the starting season. Their errors concern only the extension period. The archive score is conditional on the available seasonal starts.
