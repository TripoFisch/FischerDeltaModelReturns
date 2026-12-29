# Replaying the Keswick discharge comparison

Run `python -B verify_orders.py` in this directory to verify the public study files with the standard library. The retained [receipts](receipts.json) give the original checksums, LF line endings, dependency versions and public source hashes. The [development lock](before.json) predates the six 2026 launches' retrievals here. Keep it intact. Archive contents may have changed since collection.

Exact numerical replay also requires the earlier [rain](../bay_tributary_rain_20261229/reproduce.md) and [river routing](../bay_tributary_route_20261229/reproduce.md) workspaces. Rebuild those first, with their offline archives including all three private routing arrays. Restore only the input files checked under separate in `keswick-orders-inputs-20261229.tar.gz` to the new SCR folder. Do this in a separate workspace using Python 3.13.5 and the recorded dependencies, not in your original study. Reuse the earlier RESEARCH, VAL and Python settings. Run the following with network access disabled.

```sh
export SCR="$RESEARCH/build/keswick-orders"
export DNIN="$RESEARCH/build/tributary-route"
export RAINCACHE="$RESEARCH/build/tributary-rain"
export PYTHONPATH="$VAL/bay_keswick_orders_20261229:$VAL/bay_tributary_route_20261229:$VAL/bay_tributary_rain_20261229:$VAL/bay_thermal_source_20261229:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd "$VAL/bay_keswick_orders_20261229"
python -B verify_orders.py inputs
python -B orders_source.py
python -B collect_orders.py pilot
python -B collect_orders.py fit nov early wet
python -B issued_orders.py development
python -B measure_orders.py development
python -B state_orders.py development
python -B calibrate_orders.py
python -B bias_orders.py development
python -B score_orders.py development
python -B stress_orders.py development
python -B reach_orders.py development
python -B seal_orders.py
python -B collect_orders.py new
python -B issued_orders.py retrieve
python -B issued_orders.py challenge
python -B measure_orders.py challenge
python -B state_orders.py challenge
python -B bias_orders.py challenge
python -B score_orders.py challenge
python -B stress_orders.py challenge
python -B reach_orders.py challenge
python -B compare_orders.py development
python -B compare_orders.py challenge
python -B precision_orders.py
python -B verify_orders.py all
```

The acquisition commands read the checked local cache first. Raw state and federal data stay separate from the public study. Provider endpoints, source-specific terms, quality flags and archive checksums remain authoritative. We do not present derived comparisons as official NOAA or California data products. The [source and method guide](methods.md) describes station identity and clock assumptions.

