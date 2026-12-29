# Replay the Sacramento pulse tests

Run `python -B verify_pulse.py public` from this directory with assertions enabled to check the public file manifest, the [selection lock](chosen.json) and the [evaluation lock](evaluated.json). This needs the standard library only. Keep line endings LF.

For a numerical replay work only in a disposable copy of the full 2.1.3 source tree with a matching native extension and versions from [receipts.json](receipts.json). Use a separate, initially empty scratch directory for SCR. Restore the three earlier archives in separate directories. The private source file names and hashes are in [pre.json](pre.json), alongside the repository dependencies.

- Use [USGS field measurements](../bay_channel_surveys_20261229/reproduce.md) from the earlier bay-crosssections archive for SVRAW.
- Use the [CDEC hourly and NOAA winter archives](../bay_tributary_route_20261229/reproduce.md) from tributary-route for DNIN.
- Use the [November NOAA issues](../bay_tributary_rain_20261229/reproduce.md) from tributary-rain for RAINCACHE.

The retained earlier archives contain more files than needed. This study reads only the 39 listed inputs and the three matching USGS receipt files. Run these commands in the copy of this study in the source tree. Install the project's usual dependencies and make its native module available on PYTHONPATH.

```sh
export SVRAW=/private/cache/bay-crosssections
export DNIN=/private/cache/tributary-route
export RAINCACHE=/private/cache/tributary-rain
export SCR=/private/scratch/river-pulse
export PYTHONPATH="$PWD:$PWD/../bay_channel_surveys_20261229:$PWD/../../../python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_pulse.py input
python -B ph_sources.py plan
python -B ph_self.py
python -B ph_lock.py check
python -B ph_eval.py early
python -B ph_lock.py selected
python -B ph_eval.py late
python -B ph_lock.py complete
python -B ph_tables.py
python -B verify_pulse.py all
```

This replay rewrites derived results in the disposable copy and compares every original checksum. Keep the original lock files intact. No provider is contacted. [USGS credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits), [California DWR use conditions](https://water.ca.gov/Conditions-of-Use) and [National Weather Service data terms](https://www.weather.gov/DISCLAIMER.PHP) apply to the respective sources. New service downloads may differ from the earlier archives.

