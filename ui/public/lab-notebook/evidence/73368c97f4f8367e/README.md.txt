# Replaying the public launch archive

Run from the repository root with Python 3.11 or later and NumPy. Use the immutable database pair recorded in inventory.json and verification.json. The historical station ledger, private published tracks and observations remain outside the public repository. The first file contains both stations at the same issued cycle. Verification is separate and uses a downstream measurement only after that forecast was published.

```sh
v=tools/validation
i=$v/cache_issues_20261231
p=$v/cache_forecast_20261231
s=$v/cache_signal_20261231
a=$v/cache_choice_20261231
export PYTHONPATH="$i:$p:$s:$a"
mkdir -m 700 "$out/pairs"
python "$i/issued.py" "$ledger" "$out/pairs"
python "$p/test_vintage_and_route.py"
python "$p/prospective.py" "$out/pairs/clocks.jsonl" "$out/first"
python "$p/audit.py" "$out/first/estimates.jsonl" "$out/first/forecast.json" "$obs" "$out/observed"
python "$s/test_signal.py"
python "$s/signal_test.py" "$out/pairs/clocks.jsonl" "$out/first/estimates.jsonl" \
    "$out/first/forecast.json" "$out/second"
python "$p/audit.py" "$out/second/estimates.jsonl" "$out/second/freeze.json" "$obs" "$out/second_obs"
python "$p/compact.py" "$out/observed" "$out/second_obs" "$out/signalScores"
python "$a/test_choose.py"
python "$a/choose.py" "$ledger" "$out/pairs/clocks.jsonl" "$out/second/estimates.jsonl" "$out/third"
python "$p/audit.py" "$out/third/estimates.jsonl" "$out/third/selection.json" "$obs" "$out/third_obs"
python "$p/compact.py" "$out/second_obs" "$out/third_obs" "$out/choiceScores"
```

The release history includes multiple daily runs with overlapping forecasts. The daily panel takes the earliest publication on each nominal UTC launch date. The every panel includes all eligible launches. The all group is the whole period. Early ends 17 December, later begins on 18 December and lastWeek begins 24 December. The latter two groups overlap.

Use first80 for a first day with 80 percent or more of the scheduled targets verified. The first horizon also retains partial starts. Later windows count hours after publication. Mature uses a fully elapsed 336-hour nominal issue with at least 80 percent coverage. Day14 reports its final nominal 24 hours. Reading pairs can recur between forecasts. The reported horizon counts are target pairs and cannot be treated as independent events.

The original controls are issued, hold using the nominal cutoff, and publishedHold from the launch packet. In each table the fields ending in Wins count starts where that row beat the named control. Ties are counted separately. LeaveOneOut counts the number of single-start omissions under which pooled squared error was still lower. All errors and bias are in m³/s, positive bias meaning the estimate was high. Model labels beginning shift, one and two use translation, one store and two stores respectively. The three study plans give the channel, dry-state and historical selection rules. The last label surge means routing the published change after an unusually strong upstream rise. It does not refer to coastal surge.

The first table has all the controls. Each later table adds only the new rows after checking all preceding rows and the private observation digest. The private full tables can be recreated with the commands above.
