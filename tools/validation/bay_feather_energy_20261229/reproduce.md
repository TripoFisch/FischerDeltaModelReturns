# Replaying the Feather temperature tests

From this directory run `python -B verify_feather.py` to check the published study files with Python's standard library. The [receipt ledger](receipts.json) records software versions, hashes of the original LF files and hashes of the separately retained input cache. Leave the [development lock](before.json) intact. It describes the historical order of acquisition and the methods frozen before opening late-season temperatures.

For a numerical replay use an isolated workspace with Python 3.13.5 and the recorded package versions. Rebuild the earlier [spawning-season study](../bay_spawn_exposure_20261229/reproduce.md) and all its dependencies first, preserving its original input archive, the RESEARCH and VAL variables and the earlier import paths. The protected years and study data exclusions are unchanged. Restore only the input files checked under separate in the associated study archive `feather-energy-inputs-20261229.tar.gz` to the new SCR directory, outside the repository. Run the following with network access disabled.

```sh
export BIOCACHE="$RESEARCH/build/spawn-exposure"
export SCR="$RESEARCH/build/feather-energy"
export PYTHONPATH="$VAL/bay_feather_energy_20261229:$VAL/bay_spawn_exposure_20261229:$VAL/bay_thermal_source_20261229:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$VAL/bay_feather_energy_20261229"
python -B verify_feather.py inputs
python -B feather_inputs.py probe
python -B feather_inputs.py development
python -B footprint_feather.py
python -B feather_data.py development
python -B fit_feather.py
python -B assess_feather.py development
python -B legacy_feather.py get
python -B legacy_feather.py compare
python -B merge_feather.py development
python -B range_feather.py development
python -B sun_feather.py probe
python -B sun_feather.py 2023 0609 0701 0803 0831
python -B energy_feather.py development
python -B timing_feather.py development
python -B tails_feather.py development
python -B signal_feather.py development
python -B episode_feather.py development
python -B sun_feather.py 2024 0609 0701 0803 0831
python -B sun_feather.py 2026 0609 0701 0803 0831
python -B seal_feather.py
python -B feather_inputs.py challenge
python -B feather_data.py challenge
python -B assess_feather.py challenge
python -B merge_feather.py challenge
python -B range_feather.py challenge
python -B energy_feather.py challenge
python -B timing_feather.py challenge
python -B tails_feather.py challenge
python -B signal_feather.py challenge
python -B episode_feather.py challenge
python -B verify_feather.py all
```

The commands re-read the stored records. Published source requests and checksums document provenance. A fresh provider download may differ from the original, especially if sensor values were revised, and it cannot reproduce the recorded retrieval times. The original creation and stamping commands are intentionally omitted from replay. Numerical values near roundoff can vary with the math libraries. Compare the original outputs before interpreting a difference. Directories from earlier studies remain read-only throughout.

