#!/bin/sh
# Put the built app (ui/dist) where the viewer's web server serves it:
# /srv/fdmr-data/app/<stamp>, then point /srv/fdmr-data/app/current at it in one
# step, so a visitor never sees half a build. Retire older builds only after verifying the new live viewer.
# Run as the fdmr user once the viewer is built: runner/update.sh builds it
# (the engine's WebAssembly first, then ui/) and then runs this.
set -eu
ROOT=${FDMR_ROOT:-$HOME/fdmr}
APP=${FDMR_APP:-/srv/fdmr-data/app}
PY=${FDMR_PYTHON:-$HOME/venv/bin/python}
"$PY" "$ROOT/runner/require_main.py" --root "$ROOT" --commit "${FDMR_DEPLOY_COMMIT:?set the full commit already merged into main}" --verify-viewer-manifest "$ROOT/ui/dist"
stamp=$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$APP"
mkdir "$APP/$stamp"
cp -r "$ROOT/ui/dist/." "$APP/$stamp/"
chmod -R a+rX "$APP/$stamp"
ln -sfn "$stamp" "$APP/.current.tmp"
mv -T "$APP/.current.tmp" "$APP/current"
"$PY" "$ROOT/runner/require_main.py" --root "$ROOT" --commit "$FDMR_DEPLOY_COMMIT" --verify-viewer-manifest "$APP/$stamp"
"$PY" "$ROOT/runner/web/retire_viewers.py" "$APP" "$stamp"
echo "app $stamp is live"
