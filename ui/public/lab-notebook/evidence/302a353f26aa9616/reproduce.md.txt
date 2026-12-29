# Offline replay

Check the published evidence with `python -B verify_spill.py public` and a recent Python interpreter with assertions enabled. Preserve LF line endings.

For a full replay make a disposable copy of the complete matching 2.1.3 source tree and keep the earlier studies alongside this one. Use the same Python, NumPy, SciPy and native module as [the manifest](receipts.json). The [earlier pulse instructions](../bay_river_pulse_20261229/reproduce.md) describe project dependencies. Here only the two separate [rain](../bay_tributary_rain_20261229/reproduce.md) and [route](../bay_tributary_route_20261229/reproduce.md) raw archives are required. The channel shape controls are read from the earlier pulse study. No USGS continuous or channel measurement requests are made.

Run in the disposable study copy with project dependencies installed and the native module on PYTHONPATH.

```sh
export DNIN=/private/cache/tributary-route
export RAINCACHE=/private/cache/tributary-rain
export SCR=/private/scratch/river-spill
export SVRAW=/private/scratch/unused
export PYTHONPATH="$PWD:$PWD/../bay_river_pulse_20261229:$PWD/../bay_channel_surveys_20261229:$PWD/../../../python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_spill.py input
python -B hx_sources.py plan
python -B hx_self.py
python -B hx_lock.py check
python -B hx_eval.py develop
python -B hx_lock.py selected
python -B hx_eval.py reverse
python -B hx_lock.py complete
python -B hx_tables.py
python -B verify_spill.py all
```

The commands regenerate the derived files and compare them to the original [development](pre.json), [selection](chosen.json) and [reverse](evaluated.json) hashes. Do not refresh these references. The provider archives are separate from Git. Use the [DWR conditions](https://water.ca.gov/Conditions-of-Use) and [NWS data terms](https://www.weather.gov/DISCLAIMER.PHP) for source materials. Re-downloading a file may not recover its original bytes or clock.

