# Reproduce the Bay friction and freshwater tests

## Audit the archived result

From this directory run `python quickcheck.py` with Python 3.11 or later and NumPy. Keep the neighboring [prism audit](../bay_prism_20261229/quickcheck.py) in place. Compare the output with [the recorded checks](checks.txt). The script hashes the files in eight stage manifests, checks the [hourly-error index](issue-sums.json) against its [per-launch moments](issue-sums.npz) and reproduces the daily and cumulative outflow-account scores from [the rollups](supply-errors.npz). No measurement downloads or working forecast system are needed. An early check of the summary tried to count unavailable bins as though they had a pass field. The final display counts only eligible bins. No scoring function or result changed.

## Restore the source state

Use a disposable copy of the study and original inputs. Historical archives, observation flags and interpolation can change. Keep the pre-score copies of the studies intact. The [source index](sources.json) and [input bundle inventory](bundle.json) give identities. This study did not make new USGS or NOAA measurement requests.

1. Restore the [Bay survey and historical observation panels](../bay_prism_20261229/reproduce.md). Reconstruct its `parts.npz`, `fine.npz` and `m2-parts.npz` scratch files. Its control responses and station metadata remain in that study's directory. Check [the friction inputs](stress-inputs.json), including the 2020 and 2022 prior fits.
2. Restore the four public Department of Water Resources annual Dayflow tables under `$RESEARCH/build/shoal/dayflow-api/wy{year}.json` for water years 2021 through 2024 only, using [the acquisition ledger](dayflow-api.json). The first CSV request stopped with a 403. An [independent DataStore call](outflow-source.md) at the originating agency supplies the same resource IDs. For a new replication use [daily_table.py](daily_table.py) in a new copy with the saved agency catalogue and no existing dayflow-api ledger or directory. A different response hash requires a separate analysis. Omit all dates outside calendar 2021, 2023 and January–September 2024.
3. Restore exactly the six already approved USGS continuous discharge files in `$RESEARCH/build/bay/discharge`. Their earliest dates, SHA-256 digests and quarter-hour coverage appear in [the discharge audit](outflow-audit.json). This research uses site 11447650, parameter 00060, statistic 00011 and the explicit UTC offset. Do not substitute a daily mean, a filtered discharge or a new data campaign.

## Run the historical replay

Start in the [prism environment](../bay_prism_20261229/reproduce.md), with that study's code on `PYTHONPATH`. Use a clean work copy containing the scripts, frozen manifests, Markdown plans and acquisition metadata. Keep the operating data outside the run directory. Existing trial files, scores, source summaries and rolled-up outputs can cause the scripts to stop to protect earlier work.

```sh
export PRISM="$V/bay_prism_20261229" ATLAS="$RESEARCH/build/prism"
export SS="$V/bay_shoal_20261229" ST="$RESEARCH/build/shoal"
export PYTHONPATH="$SS:$PYTHONPATH" MPLCONFIGDIR="$ST/mpl"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$SS"
python account.py
python keyed.py
python shoal_modes.py inputs
sha256sum -c stress.sha256
python shoal_modes.py 2022
python shoal_modes.py 2020
python shoal_modes.py summary
python shoal_scores.py
python stress_plot.py
python quickcheck.py
```

The first unwrapped budget check stopped at a type mismatch in its JSON metadata. The [replay wrapper](keyed.py) normalizes only that metadata as explained in [the pre-specified correction](year-keys.md). The water-account test is independent of the two-dimensional tide and current work. If a Freeport file is unavailable, that comparison is unsupported. The tide trial can still use the archived setup receipts and the exact [earlier controls](../bay_prism_20261229/README.md). Do not treat an incomplete reproduction as a new validation.
