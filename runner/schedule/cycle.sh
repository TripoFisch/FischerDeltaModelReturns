#!/bin/sh
# One model-runner cycle for every region (specification 9.3, cadence in the
# decisions log). Run by systemd timers as the fdmr user.
#
#   cycle.sh hourly    gauges and forecasts, a network built from open data
#                      for every region that has one (fdmr_runner.network_run,
#                      a reach in region.toml naming its `network`), then publish
#   cycle.sh nightly   the same, plus channel measurements, recalibration and the
#                      nightly regime (fdmr_runner.nightly: hindcast, scores, log)
#   cycle.sh delta     the same as hourly, plus a DSM2 run for every region that
#                      has one (regions/<id>/dsm2.toml) and NOAA's latest Bay
#                      forecast for every region with a bay (regions/<id>/bay.toml),
#                      and the coast past it (regions/<id>/coast.toml), every 6
#                      hours, and our own solver beside HYDRO (the shadow),
#                      published as a model version of its own (#172)
#
# Every publish includes the region's latest DSM2 run, its export canals and
# its Bay forecast, as reaches of their own. A region's failure does not stop
# the next one. A cycle still running when the next is due makes the next one
# wait its turn (flock), for at most FDMR_LOCK_WAIT seconds, well inside the
# unit's 50-minute timeout; past that it stops, recorded as failed (#86).
#
# What ran is recorded (#55): each region's steps before its publish, with
# whether each worked, how long it took and its peak memory (#36), in
# $DATA/store/cycle-steps-<region>.json
# (publish copies them into the cycle's index.json and reports a failed one);
# and each mode's last run, in $DATA/publish/cycle-runs.json, served beside the
# cycles for check.html.
#
# Each region runs at its own times (its region.toml's [schedule],
# fdmr_runner.schedule, 1 Dec 2026): its timers start this script as
# `cycle.sh MODE:REGION`, for that region alone. `cycle.sh MODE` on its own
# runs every region in turn, as before (by hand).
set -u
RUN=${1:-hourly}
MODE=${RUN%%:*}
ROOT=${FDMR_ROOT:-$HOME/fdmr}
DATA=${FDMR_DATA:-/srv/fdmr-data}
PY=${FDMR_PYTHON:-$HOME/venv/bin/python}
REGIONS=${FDMR_REGIONS:-"sf-bay-delta test-colorado rhine-meuse"}
case "$RUN" in
  *:*) REGIONS=${RUN#*:}
       [ -f "$ROOT/regions/$REGIONS/region.toml" ] || { echo "no region $REGIONS" >&2; exit 2; } ;;
esac

WAIT=${FDMR_LOCK_WAIT:-1500}  # 25 min: inside the unit's 50 min (fdmr-cycle@.service)
exec 9>"$DATA/.cycle.lock"
asked=$(date +%s)
if ! flock -w "$WAIT" 9; then
  echo "$RUN: waited $WAIT s for the cycle lock: not run" >&2
  exit 75
fi
echo "$RUN: waited $(( $(date +%s) - asked )) s for the cycle lock"

case "$MODE" in
  hourly|delta) FETCH="--days 16 --no-measurements" ;;
  nightly) FETCH="--days 16" ;;
  *) echo "unknown mode: $MODE" >&2; exit 2 ;;
esac

cd "$ROOT/python" || exit 1
status=0
started=$(date +%s)

# step NAME COMMAND...: run one step, and record whether it worked, how long
# it took and the most memory any one of its processes needed (fdmr_runner.stepstat).
step() {
  name=$1; shift
  "$PY" -m fdmr_runner.stepstat "$steps.tmp" "$name" -- "$@" || status=1
}

for region in $REGIONS; do
  steps="$DATA/store/cycle-steps-$region.json"
  printf '[' > "$steps.tmp"
  rdir="$ROOT/regions/$region"
  store="$DATA/store/fdmr.sqlite"
  echo "== $region: fetch ($MODE)"
  # shellcheck disable=SC2086
  step fetch "$PY" -m fdmr_runner.fetch "$rdir" "$store" $FETCH --pause 1
  if [ "$MODE" = nightly ]; then
    echo "== $region: calibrate"
    step calibrate "$PY" -m fdmr_runner.calibrate "$rdir" "$store" "$DATA/calibration"
  fi
  # A network built from open data (#152): our own solver on the store's
  # readings, every cycle. About 4 s and well under 1 GB for the Rhine-Meuse's
  # (29 Nov 2026); 10 minutes keeps a hang from holding the cycle.
  network="$DATA/network/$region"
  has_network=""
  grep -q '^network = "' "$rdir/region.toml" && has_network=1
  if [ -n "$has_network" ]; then
    echo "== $region: network (our solver)"
    mkdir -p "$network/published"
    step network timeout 600 "$PY" -m fdmr_runner.network_run "$rdir" "$store" "$network/published"
  fi
  # The sea off a region's coast from Copernicus Marine (#148; regions/<id>/sea.toml,
  # fdmr_runner.sea), nightly: the model renews its 7-day forecast once a day.
  # Copernicus Marine's toolbox runs as its own program from a venv of its own
  # (FDMR_CMEMS, default below), with the account's credentials it keeps itself
  # (`copernicusmarine login` as the fdmr user); without it the step is left
  # out. Its fetching stops starting calls after [budget] fetch_min minutes
  # (sea.toml) or 30 minutes into the cycle; 35 minutes stops it whatever.
  sea="$DATA/sea/$region"
  CMEMS="${FDMR_CMEMS:-/home/fdmr/venv-cmems/bin/copernicusmarine}"
  if [ "$MODE" = nightly ] && [ -f "$rdir/sea.toml" ]; then
    if [ -x "$CMEMS" ]; then
      echo "== $region: sea (Copernicus Marine)"
      mkdir -p "$sea/published"
      left=$(( asked + 35 * 60 - $(date +%s) ))
      if [ "$left" -gt 300 ]; then
        step sea timeout "$left" "$PY" -m fdmr_runner.sea "$rdir" "$sea" --publish "$sea/published" --cmems "$CMEMS" \
          --stop-by $(( asked + 30 * 60 ))
      else
        echo "sea: not run, $left s left of the cycle's first 35 minutes"
      fi
    else
      echo "sea: not run, no Copernicus Marine toolbox at $CMEMS"
    fi
  fi
  delta="$DATA/delta/$region"
  if [ "$MODE" = delta ] && [ -f "$rdir/dsm2.toml" ]; then
    echo "== $region: DSM2"
    mkdir -p "$delta/runs" "$delta/published"
    step dsm2 "$PY" -m fdmr_runner.delta "$rdir" "$store" "$delta/runs" --publish "$delta/published"
  fi
  canals="$DATA/canals/$region"
  if [ "$MODE" = delta ] && [ -f "$rdir/canals.toml" ] && [ -e "$delta/published/latest" ]; then
    echo "== $region: canals"
    mkdir -p "$canals/published"
    step canals "$PY" -m fdmr_runner.canals publish "$rdir" "$delta/published/latest" "$canals/published"
  fi
  bay="$DATA/bay/$region"
  if [ "$MODE" = delta ] && [ -f "$rdir/bay.toml" ]; then
    echo "== $region: Bay (NOAA)"
    mkdir -p "$bay/published"
    step bay "$PY" -m fdmr_runner.bay "$rdir" "$bay" --publish "$bay/published" --archive \
      --store "$store" --delta "$delta/published/latest"
  fi
  # The coast past the Bay (#113): NOAA's West Coast model, joined to the Bay
  # reach just published. Its model runs once a day; between, a run only
  # rejoins it to the Bay's newest hours (nothing is fetched again). The
  # archive its extension is fitted to grows by at most 64 output times a run
  # (about 2 minutes); its first year is fetched once by hand (runner/README.md).
  # NOAA's servers never hold the cycle past its 50 minutes (the 12:20 UTC
  # cycle of 1 Dec 2026 ran past them waiting on CO-OPS): the coast fetches
  # for at most [budget] fetch_min minutes (coast.toml) and starts no fetch
  # after 28 minutes of the unit's 50, which leaves the shadow its 15, the
  # publish its 2 and the coast's own work after fetching (about 3); and it
  # is stopped at 35 minutes whatever it waits on, or not started with less
  # than 5 left.
  coast="$DATA/coast/$region"
  if [ "$MODE" = delta ] && [ -f "$rdir/coast.toml" ]; then
    echo "== $region: coast (NOAA)"
    mkdir -p "$coast/published"
    left=$(( asked + 35 * 60 - $(date +%s) ))
    if [ "$left" -gt 300 ]; then
      step coast timeout "$left" "$PY" -m fdmr_runner.coast "$rdir" "$coast" --publish "$coast/published" --archive \
        --archive-limit 64 --store "$store" --bay "$bay/published/latest" --stop-by $(( asked + 28 * 60 ))
    else
      echo "coast: not run, $left s left of the cycle's first 35 minutes"
    fi
  fi
  # What the Bay draws in from the sea and what leaves for good (#110):
  # parcel runs on the Bay's published fields, nightly; the next Bay publish
  # carries the result (exchange.json in its work dir). The runs forward in
  # time take the coast's published fields too (#161), and the water's age
  # the Bay's archive (#167). About 5 minutes and 0.3 GB on the published
  # days (measured on 30 Nov 2026's, docs/run-times.md), plus the archive.
  if [ "$MODE" = nightly ] && [ -f "$rdir/exchange.toml" ] && [ -e "$bay/published/latest" ]; then
    echo "== $region: exchange at the mouth (parcels)"
    step exchange "$PY" -m fdmr_runner.exchange "$rdir" "$bay" --store "$store" --with-reach "coast=$coast"
  fi
  # The network's residence time, exposure time and return coefficient by
  # spring and neap tide (#197): parcel runs on its published flows, nightly;
  # the network's next publish carries them (timescales.json in its work dir).
  # The Delta's took 17 s and 0.16 GB on 1 Dec 2026's published days
  # (docs/run-times.md); 10 minutes keeps a hang from holding the cycle.
  nt="$network"
  [ -f "$rdir/dsm2.toml" ] && nt="$delta"
  if [ "$MODE" = nightly ] && [ -f "$rdir/network_timescales.toml" ] && [ -e "$nt/published/latest" ]; then
    echo "== $region: the network's time scales (parcels)"
    step timescales timeout 600 "$PY" -m fdmr_runner.network_timescales "$rdir" "$nt"
  fi
  # Our own solver beside HYDRO over the run's last days (fdmr_runner.shadow,
  # #120): after everything the published run needs, and never failing the
  # cycle. A failure is recorded in the steps, so in the cycle's problems.
  # It took 73 s on CT 705 (29 Nov 2026); 15 minutes keeps a hang from
  # holding the cycle past its unit's timeout.
  if [ "$MODE" = delta ] && [ -f "$rdir/dsm2.toml" ] && [ -e "$delta/published/latest" ]; then
    echo "== $region: shadow (our solver beside HYDRO)"
    "$PY" -m fdmr_runner.stepstat "$steps.tmp" shadow -- \
      timeout 900 "$PY" -m fdmr_runner.shadow "$rdir" "$delta/runs" "$delta/published/latest" \
      --versions "$delta/versions" || true
  fi
  printf ']' >> "$steps.tmp" && mv "$steps.tmp" "$steps"
  # The reaches published on their own schedule, for every region that has
  # them: one that should be there and is not, publish reports.
  with=""
  [ -f "$rdir/dsm2.toml" ] && with="$with --with-reach $delta/published/latest"
  [ -f "$rdir/bay.toml" ] && with="$with --with-reach $bay/published/latest"
  [ -f "$rdir/coast.toml" ] && with="$with --with-reach $coast/published/latest"
  [ -f "$rdir/canals.toml" ] && with="$with --with-reach $canals/published/latest"
  [ -n "$has_network" ] && with="$with --with-reach $network/published/latest"
  [ -f "$rdir/sea.toml" ] && [ -e "$sea/published/latest" ] && with="$with --with-reach $sea/published/latest"
  # The region's other model versions (#172): each reach a version publishes
  # itself, in <its runs' folder>/versions/<version>/latest (the shadow's, for
  # one). publish links each beside the default and checks it is from the
  # same run; a region that declares no versions has none.
  for v in "$delta"/versions/*/latest; do
    [ -e "$v" ] && with="$with --version $(basename "$(dirname "$v")")=$v"
  done
  echo "== $region: publish"
  # shellcheck disable=SC2086
  "$PY" -m fdmr_runner.publish "$rdir" "$store" "$DATA/publish/$region" \
    --calibration "$DATA/calibration/$region.json" $with || status=1
  if [ "$MODE" = nightly ]; then
    echo "== $region: nightly regime (hindcast, scores, log)"
    "$PY" -m fdmr_runner.nightly "$rdir" "$store" "$DATA" || status=1
  fi
  # WCOFS's own 3D fields (#149, for runs in full 3D, #112), in a run of their
  # own after everything published: the newest first, for at most
  # [model_levels] budget_min minutes a night (coast.toml), none started
  # after 44 minutes of the unit's 50, stopped after 10 minutes or at 47
  # whatever it waits on, until all are held. A slow server delays them,
  # never the cycle, and does not fail it.
  if [ "$MODE" = nightly ] && [ -f "$rdir/coast.toml" ]; then
    echo "== $region: the coast's model levels (NOAA)"
    left=$(( asked + 47 * 60 - $(date +%s) ))
    [ "$left" -gt 600 ] && left=600
    if [ "$left" -gt 60 ]; then
      timeout "$left" "$PY" -m fdmr_runner.coast "$rdir" "$coast" --levels --stop-by $(( asked + 44 * 60 )) \
        || echo "coast's model levels: stopped or failed; the next night goes on"
    else
      echo "coast's model levels: not run, $left s left of the cycle's first 47 minutes"
    fi
  fi
done

# This run's last outcome, beside the published cycles: by MODE:REGION for a
# region's own cycle, by MODE for every region's.
"$PY" -m fdmr_runner.cycle_runs "$DATA/publish/cycle-runs.json" "$RUN" "$started" "$status" || true
exit $status
