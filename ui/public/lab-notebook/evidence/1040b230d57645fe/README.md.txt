# Independent record of a second prediction on the same launch

At 10:51:16 UTC on December 31 we froze a second file alongside the earlier forecast. It shares all the original controls and targets. It is a new estimate using the same model launch and cannot count as another start. The study covers 23 conductivity and two salinity records. Only the conductivity estimate can change.

The private files include numerical station forecasts. The public supplement gives their hashes and counts. The locker verifies the hashes of the original issue archive, network geometry and first prediction file. It reproduces all prior predictions before appending the two estimates. A second run against the sealed output directory is intentionally blocked.

Use the model Python environment with the repository's `python`, `tools/validation` and these validation subdirectories on PYTHONPATH, each suffixed `_20261231`. Include delta_drift_forward, delta_tide_outlook, delta_drift_context, delta_drift, delta_tide_trust, delta_tide_age, delta_dispersion, delta_halfday, salt_slow, salt_vintage, salt_provenance, river_memory, river_offset, river_guidance, river_response and river_seasons.

From this directory run the synthetic checks with `python -m pytest -q test_lasting.py`. After January 14 at 12 UTC use the two private files, a settled read-only ledger and a fresh destination. Example using paths relative to the private research directory

```sh
python score_lasting.py ../delta-tide-outlook/predictions.json ../delta-drift-forward/predictions.json fdmr.sqlite new-results.json --through 2027-01-14T12:00:00Z
```

Preserve missing station days. The first day is partial and excluded from the main test. Neither the retrospective development results nor the number of changed values establishes forecast skill. A successful assessment would justify more independent starts.