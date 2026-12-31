Use the unchanged [river-seasons](../river_seasons_20261231/README.md) environment and agency files. Add the river_seasons_20261231 directory and this folder to PYTHONPATH. Supply the previous private output directory and use a new destination for this comparison.

```sh
q=tools/validation/river_duplicate_columns_20261231
python -m pytest -q "$q/test_repeated.py"
python "$q/repeated.py" "$store/fdmr.sqlite" "$work/agency2/paired.jsonl" "$downloads" "$previous" "$scratch"
python tools/validation/river_seasons_20261231/grade.py "$scratch" "$store/fdmr.sqlite"
```

Every existing prediction must match exactly. The archive audit in columns.json counts comparisons in the context of each start, so an issue used on two adjacent starts may occur twice. Review checks.json alongside the shared and long-range summary. No operational model is changed by this test.
