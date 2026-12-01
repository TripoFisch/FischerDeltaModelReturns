#!/bin/sh
# One model-runner cycle (specification 9.3, cadence in the decisions log).
# Run by systemd timers as the fdmr user.
#
#   cycle.sh MODE:REGION   one region's cycle: what its timers start (its
#                          region.toml's [schedule], fdmr_runner.schedule)
#   cycle.sh MODE          every region with a [schedule] in turn (by hand),
#                          or those in FDMR_REGIONS
#
# MODE is the kind of cycle (fdmr_runner.drivers.MODES):
#   hourly    gauges and forecasts, and every reach run from them
#   full      the same, plus every reach an external model's forecast drives
#             (`delta` before #180, and still read as it)
#   nightly   the hourly's work, plus channel measurements, recalibration,
#             nightly reaches and the nightly regime (hindcast, scores, log)
#
# What a region's cycle runs is built from its reaches, by fdmr_runner.cycle:
# each reach's driver (fdmr_runner.drivers, by its kind and its flow source),
# in the order its [[handoffs]] pass the water on, then publish. Nothing here
# names a region, a reach or a model (#180).
#
# A region's failure does not stop the next one. A cycle still running when
# the next is due makes the next one wait its turn (flock), for at most
# FDMR_LOCK_WAIT seconds, well inside the unit's 50-minute timeout; past that
# it stops, recorded as failed (#86). The steps' time budgets count from when
# the cycle asked for the lock.
#
# What ran is recorded (#55): each region's steps before its publish, with
# whether each worked, how long it took and its peak memory (#36), in
# $DATA/store/cycle-steps-<region>.json (publish copies them into the cycle's
# index.json and reports a failed one); and each run's outcome, in
# $DATA/publish/cycle-runs.json, served beside the cycles for check.html.
set -u
RUN=${1:-hourly}
MODE=${RUN%%:*}
ROOT=${FDMR_ROOT:-$HOME/fdmr}
DATA=${FDMR_DATA:-/srv/fdmr-data}
PY=${FDMR_PYTHON:-$HOME/venv/bin/python}
CMEMS=${FDMR_CMEMS:-/home/fdmr/venv-cmems/bin/copernicusmarine}

case "$MODE" in
  hourly|full|nightly|delta) ;;
  *) echo "unknown mode: $MODE" >&2; exit 2 ;;
esac
case "$RUN" in
  *:*) REGIONS=${RUN#*:}
       [ -f "$ROOT/regions/$REGIONS/region.toml" ] || { echo "no region $REGIONS" >&2; exit 2; } ;;
  *) REGIONS=${FDMR_REGIONS:-$(cd "$ROOT/python" && "$PY" -m fdmr_runner.schedule regions "$ROOT/regions")} ;;
esac

WAIT=${FDMR_LOCK_WAIT:-1500}  # 25 min: inside the unit's 50 min (fdmr-cycle@.service)
exec 9>"$DATA/.cycle.lock"
asked=$(date +%s)
if ! flock -w "$WAIT" 9; then
  echo "$RUN: waited $WAIT s for the cycle lock: not run" >&2
  exit 75
fi
echo "$RUN: waited $(( $(date +%s) - asked )) s for the cycle lock"

cd "$ROOT/python" || exit 1
status=0
started=$(date +%s)
for region in $REGIONS; do
  "$PY" -m fdmr_runner.cycle "$MODE" "$ROOT/regions/$region" --data "$DATA" --python "$PY" \
    --asked "$asked" --cmems "$CMEMS" || status=1
done

# This run's last outcome, beside the published cycles: by MODE:REGION for a
# region's own cycle, by MODE for every region's.
"$PY" -m fdmr_runner.cycle_runs "$DATA/publish/cycle-runs.json" "$RUN" "$started" "$status" || true
exit $status
