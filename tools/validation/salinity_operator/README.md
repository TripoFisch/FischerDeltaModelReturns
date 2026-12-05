# Explicit station operators and salinity initialization

This experiment separates output sampling from physical-state changes. The
default three-item station and `Transport.at(channel, distance)` retain their
original interpolation. Explicit stations may add `channel_cell`, `junction`
or `legacy`; pools accept `pool_mean`. A channel cell is a finite-volume mean,
not a moving QUAL parcel or an automatically instrument-equivalent value.
Junction sampling requires an exact endpoint. The driver and assimilation's
modeled observation window use the same declared operator.

The frozen [plan](plan.json) evaluates five physical states through two output
operators: free, once initialized with legacy or endpoint-cell innovations,
each with existing 10 km or prespecified 5 km localization. Only endpoint
stations change operator; interior interpolation, station position, source,
water, geometry, dispersion and numerical resolution stay fixed. The 5 km
branch is a half-length sensitivity, not a fitted setting.

Six nonoverlapping calendar windows cover September 3 through December 1.
Earlier conditional/rolling studies have exposed this period, including a
September 3 launch and overlapping September 17 diagnostic. None is described
as untouched validation. All eight target stations remain excluded from the
analysis by source identity and location. Future target observations score the
result; only pre-origin given observations can initialize it. Their latest
revisions do not establish as-issued availability.

One event per process, using the frozen source and actual native runtime:

```sh
export PYTHONPATH="$RUNTIME:$SOURCE/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$SOURCE/tools/validation/salinity_operator/run.py" \
  --frozen /srv/fdmr-compute/salinity/frozen-20261204 \
  --consistent /srv/fdmr-compute/salinity/consistent-20261204 \
  --out "$RESULTS" --event oct03
```

Prepare the declaration once before concurrent events (`--prepare-only`). Score
only after all six declared events complete, using separately hashed `score.py`.
Use the root-managed `fdmr-research-hour.slice`, one CPU/1.5 GiB per event,
zero swap and a 15-minute `TimeoutStartSec`. GEFS is unchanged; the root
coordinator owns pausing/restoring the normal worker.

No default production operator or assimilation setting changes. Retain every
station/day/regional/tidal harm, explicit analysis inventory increments and
all failed preflights. EC-volume is a proxy, not kilograms of salt. Sampling
comparisons do not establish a correct physical observation operator, and
shorter localization may trade improvements for losses elsewhere.
