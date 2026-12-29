# Offline field-visit replay

Use a disposable LF checkout of this study in the original tree. The published [evidence inventory](evaluated.json) contains the final public files, original input checksums and code dependencies. Compare the original files and plan hashes against that inventory and [pre.json](pre.json), which also fixes the site list and earlier data. A separate [analysis seal](analysis-lock.json) identifies the initial comparison scripts before the field request. Keep these records unchanged. The scripts regenerate results. Do not run one-time collection or seal commands during the replay.

## Numerical comparison

Set ROOT to the matching Sturgeon tree and use the earlier [channel measurements](../bay_channel_surveys_20261229/reproduce.md) and [identity study](../bay_survey_identity_20261229/reproduce.md). Supply the model extension for that checkout, including fdmr_py on the Python path. The environment [used here](environment.json) records the extension digest and software versions. Another build can differ.

Set SVRAW to the original channel archive and SCR to the field-measurement responses and receipts for this study. The directories must be separate despite similar file names. File identities are in [evaluated.json](evaluated.json). Earlier observations can change on the agency server. A later response must not silently replace the archived file. The published numerical summaries use USGS public data. See the [USGS source and credit guidance](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits).

Run in this study folder with assertions enabled, no network and one numerical thread.

```sh
export VAL="$ROOT/tools/validation"
export SV="$VAL/bay_channel_surveys_20261229"
export ID="$VAL/bay_survey_identity_20261229"
export PYTHONPATH="$PWD:$ID:$SV:$ROOT/python:$VAL${PYTHONPATH:+:$PYTHONPATH}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -W error vx_lock.py check
python -B -W error vx_sources.py index
python -B -W error vx_records.py
python -B -W error vx_match.py
python -B -W error vx_account.py
python -B -W error vx_level.py
python -B -W error vx_hydraulic.py
```

After the replay compare all generated result hashes against the entries under files in evaluated.json. The study directory contains no raw instrument records. Station and visit summaries preserve their separate provenance.
