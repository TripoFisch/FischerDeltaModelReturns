# Reproduce the travelling-time study

Use the setup of feather_arrival_20261231 and add tools/validation/feather_transit_20261231 at the front of PYTHONPATH. The independent study uses the exact private archives, pre-start cutoffs, outlet clock and observation units of that earlier experiment. Use a new output directory.

```sh
study=tools/validation/feather_transit_20261231
python "$study/test_transit.py"
python "$study/construct.py" "$work/agency2/paired.jsonl" \
    "$store/cnrfc-issues" "$work/response/family.jsonl" \
    "$work/offset/offset.jsonl" "$store/ledger/sf-bay-delta.sqlite" \
    "$store/fdmr.sqlite" "$private/channel" "$private/transit"
python "$study/verify.py" "$private/transit" "$store/fdmr.sqlite" \
    "$work/response/family.jsonl" "$work/route2/starts.csv"
```

Use summary.csv for common observation support, starts.csv for individual launches, and gates.json for the rule checks and first-day paired win counts. The evidence covers discharge at Boyd’s Landing above Star Bend, in m³/s. The transit, branch and sparse forecasts alter only this station. Gridley and the other sites retain the earlier trajectories.

All labels use the same controls as the earlier outlet study. All means exact quarter-hour targets, public means the smaller set of recorded public forecast times, and partial is the incomplete last launch. Full windows cover the original nominal 14-day horizon after removing times at or before actual publication. Paired counts exceed distinct target counts whenever forecasts overlap.
