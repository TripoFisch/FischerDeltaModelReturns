# Reproduce the Feather outlet update

Use the same read-only December archives and imports as river_route_20261231, including that study’s scripts. Add tools/validation/feather_arrival_20261231 to the front of the Python path. Run from the repository root. Use a new private destination and retain the input and trajectory digests.

```sh
study=tools/validation/feather_arrival_20261231
python "$study/test_arrival.py"
python "$study/prepare.py" "$work/agency2/paired.jsonl" \
    "$store/cnrfc-issues" "$work/response/family.jsonl" \
    "$work/offset/offset.jsonl" "$store/ledger/sf-bay-delta.sqlite" \
    "$store/fdmr.sqlite" "$work/route2" "$private/channel"
python "$study/evaluate.py" "$private/channel" "$store/fdmr.sqlite" \
    "$work/response/family.jsonl" "$work/route2/starts.csv"
python "$study/gridley.py" "$private/channel" "$store/fdmr.sqlite" "$work/response/family.jsonl"
```

Read summary.csv, starts.csv and failures.json for Boyd’s Landing above Star Bend. All is the quarter-hour grid, public uses exact common archived publication targets. A full window has 14 measured days on the original nominal clock after excluding pre-publication times. A day-one window needs a complete 24 hours after actual publication. The held value is the last reading by the nominal start. The updated candidates consume that past gauge reading, unlike the withheld raw join and change forecasts.

Gridley is a control station with no change to the prior simulation. The file gridley.csv reports the original join, the change-based join, both adjacent cells and holding. The agency comparison is only at native whole hours and ends at the last issued value. The published comparison has a separate clock. The two panels with partial coverage of the 14-day runs use only the available common targets. All errors are in m³/s. Unique counts are distinct measurement times. Repeated failures on the same measurements cannot count as independent evidence.
