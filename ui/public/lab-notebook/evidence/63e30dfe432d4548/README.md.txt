# A main-river indicator for salt drift

The modeled corridor goes from Freeport, channel 414, through Hood, 417, the Sacramento above the Cross Channel, 421, and then 422 and 366 to Georgiana Slough. The last two gauges were the primary comparison. The first two test whether a flow response transfers nearby. Channel 365 is the gated branch and receives no change. This geometry identifies the corridor in the published network. It does not certify every field gauge's sample volume.

Each method retains the changing part of the [previous salt estimate](../delta_flow_memory_20261231/README.md). All signals are available from earlier histories and the same issued discharge forecast. No later verification value is used.

* **steady** fixes the slow level at the first 25-hour mean.
* **main** restores slow drift according to the fraction of flow that has changed in the main river. **local** uses the Georgiana flow for that branch where available.
* **span** restores the full slow movement if the change in log flow reaches the historical range between its 10th and 90th percentiles.
* **memory** also includes a fitted salt response, relaxing over 25 hours and fading out as the previous discharge range is exceeded. This is a proxy for a changing supply. Nothing is routed upstream.

The transition starts after the first day from publication. We use the common waveform only as a conditioning variable. The estimates remain at station level and do not modify the network water or salt balances.

## Reproduction

Use the environment in the preceding study, adding that study and this directory. PRIOR is the private flow-memory experiment. GEOMETRY is the pinned Delta network used in the earlier drift study. STORE holds the frozen measurement archive through December 31 00 UTC. Use a new output directory.

```sh
python -m pytest -q test_regime.py
python lock_regime.py PRIOR/forecast.jsonl GEOMETRY STORE/ledger/sf-bay-delta.sqlite NEW_FOLDER
python score_regime.py STORE NEW_FOLDER
```

The scoring table retains the original published values whenever the estimate could not be constructed. The row labeled **second** covers days 8–14. The rows labeled **without** omit December 15–17 measurements and every overlapping forecast at those times. Tests outside this corridor retain the original estimates.