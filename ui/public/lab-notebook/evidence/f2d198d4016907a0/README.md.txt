Use the same PYTHONPATH and private inputs as river-wave-consensus. Add tools/validation/river_pulse_volume_20261231 and verify the digest of the original wave trial in receipt.json. Set scratch to a new directory. The evaluation script reuses the common thresholds and reports maximum per-site losses.

```sh
q=tools/validation/river_pulse_volume_20261231
python -m pytest -q "$q/test_pulse.py"
python "$q/pulse.py" "$store/cnrfc-issues" "$work/agency2/paired.jsonl" "$waves/predictions.jsonl" "$scratch"
python "$q/check.py" "$scratch" "$store/fdmr.sqlite" tools/validation/river_offset_20261231/stations.csv
```

Each block uses the trapezoidal area between the first and last sample. Neither the unsampled bridge from the last point of one block to the first point of another nor the unobserved network is included in that area. The change control remains unchanged on short and signed blocks. The displacement estimate can pile water at one sample as a wave contracts. Check the peak ratios as well as the volume.
