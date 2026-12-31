#!/bin/sh
# Rebuild and put live everything an update to ~/fdmr needs (runner/README.md):
# the engine's Python binding, its WebAssembly, the viewer, then the viewer's
# deploy. Run as the fdmr user. Stops at the first step that fails; a failed
# later UI build does not undo an already installed Python/native update.
set -eu
ROOT=${FDMR_ROOT:-$HOME/fdmr}
DATA=${FDMR_DATA:-/srv/fdmr-data}
PY=${FDMR_PYTHON:-$HOME/venv/bin/python}
cd "$ROOT"
# Hold the cycle/source-staging lock from identity verification through the
# completed build. Otherwise another update could change source while waiting
# for installation, or while the viewer is built from that source.
# A staging wrapper may already hold this exact lock through FD 9. Reuse only
# the same inode; flock still acquires/checks it, without a bypass environment.
if [ ! /proc/self/fd/9 -ef "$DATA/.cycle.lock" ]; then
    exec 9>"$DATA/.cycle.lock"
fi
flock -w 3000 9
# No installation begins until every tracked byte belongs to a commit on main.
"$PY" runner/require_main.py --root "$ROOT" --commit "${FDMR_DEPLOY_COMMIT:?set the full commit already merged into main}"
# shellcheck source=/dev/null
. "$HOME/.cargo/env"
# The binding is replaced only between cycles: a cycle that had the old one
# loaded and then imported more of the engine would mix the two (as code
# copied in mid-cycle did on 28 Nov 2026). The same lock as cycle.sh's.
# The project's own packages too: an editable install lists its packages when it is made, so a package
# added since (fdmr_geo, 28 Nov 2026) was importable only from python/ itself.
"$PY" -m pip install -q -e ./python ./crates/fdmr-py
wasm-pack build crates/fdmr-wasm --target web --release --out-dir ../../ui/src/compute/pkg
cd ui
npm ci --silent --prefer-offline --no-audit --no-fund
npm run -s check
rm -rf dist
npm run -s build
[ -f dist/index.html ] || { echo "no build: nothing put live" >&2; exit 1; }
# Keep FD 9 locked through the post-build source check, copy and live verification.
"$PY" -IB "$ROOT/runner/web/activate_viewer.py" "$ROOT" "${FDMR_APP:-/srv/fdmr-data/app}" "$FDMR_DEPLOY_COMMIT" --built
