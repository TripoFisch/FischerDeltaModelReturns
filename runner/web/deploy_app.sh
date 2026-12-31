#!/bin/sh
# Put the built app (ui/dist) where the viewer's web server serves it:
# /srv/fdmr-data/app/<stamp>, then point /srv/fdmr-data/app/current at it in one
# step, so a visitor never sees half a build. Retire older builds only after verifying the new live viewer.
# Run as the fdmr user once the viewer is built: runner/update.sh builds it
# (the engine's WebAssembly first, then ui/) and activates it directly. This standalone command requires its manifest.
set -eu
ROOT=${FDMR_ROOT:-$HOME/fdmr}
APP=${FDMR_APP:-/srv/fdmr-data/app}
PY=${FDMR_PYTHON:-$HOME/venv/bin/python}
DATA=${FDMR_DATA:-/srv/fdmr-data}
if [ ! /proc/self/fd/9 -ef "$DATA/.cycle.lock" ]; then
    exec 9>"$DATA/.cycle.lock"
fi
flock -w 3000 9
"$PY" -IB "$ROOT/runner/web/activate_viewer.py" "$ROOT" "$APP" "${FDMR_DEPLOY_COMMIT:?set the full commit already merged into main}"
