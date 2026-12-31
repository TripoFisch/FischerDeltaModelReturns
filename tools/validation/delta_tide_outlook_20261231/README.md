# The second clock starts at noon

This is a new station forecast made on the morning of 31 December. It uses only the published 04:45 UTC numerical pair and earlier station history. The attempt to use a same-run snapshot remains empty. No information is added to that experiment. This separate test cannot demonstrate the skill of an original, complete 14-day issue.

## Forecast evidence

Both numerical forecasts were public at 06:37:35 UTC. Requiring previously archived readings from the same element and units gave 23 conductivity records and two marsh salinity records. The newest available readings lagged the nominal start by 3.5 to 5.5 hours. All 25 met the old six-hour requirement too. This run tests reuse of earlier snapshots and the tide correction. It cannot establish the value of using readings older than six hours.

At 10:30:32 UTC the estimates were sealed on the research server. Only times strictly after 12 UTC can count. The first target is 12:45 UTC. There are 89 targets per gauge through 04:45 UTC on 14 January 2027. These are possible observations, not a claim of observed coverage. Differences between model trajectories have not been scored here.

## Verification

Use Python with the model python and tools/validation directories on PYTHONPATH. Also include this directory and the delta_tide_age, delta_tide_trust, salt_vintage, salt_provenance and river_memory study directories ending in _20261231. The archive script rejects repeated or late registration. Do not rerun it. To audit the inputs independently, use construct on the read-only ledger identified by lock.json, with assertions on. The model experiment compares nine series in the original model units.

Use the original locked private predictions.json and a closed, consistent snapshot of the observation store. The scorer accepts only an elapsed UTC half-day boundary. For the first complete check after the issue expires use the following commands when the store includes that period.

```
python -m pytest -q test_outlook.py
python score_outlook.py predictions.json fdmr.sqlite 2027-01-14T12:00:00Z new-results.json
```

The scorer checks the digest of the private forecast and the registered code. It excludes the entire morning, including measurements exactly at noon. First-day results are partial. Days 2 through 14 have the registered full-day comparison. Exact-time comparisons omit all offsets. The station bias is forecast minus measured. Positive values mean the forecast was too high. Coverage reports include missed observations by day. Missing targets cannot help a trial qualify.
