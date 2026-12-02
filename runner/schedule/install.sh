#!/bin/sh
# Install the model runner's schedule and development server. Run as root
# inside the model runner container (CT 705); touches nothing outside it.
#
# Each region's cycles run at its own times (its region.toml's [schedule]):
# fdmr_runner.schedule checks they are staggered and writes one timer per
# region and kind of cycle, fdmr-cycle-<region>-<kind>.timer. Timers of a
# region or kind no longer scheduled are stopped and removed. The one timer
# per kind for every region together (fdmr-hourly, -delta, -nightly.timer),
# used before 1 Dec 2026, is stopped and removed too.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
PY=${FDMR_PYTHON:-/home/fdmr/venv/bin/python}
chmod 755 "$HERE/cycle.sh"
for u in fdmr-cycle@.service fdmr-cycle-failed@.service fdmr-dev-server.service \
    fdmr-whatif.service fdmr-whatif-work.service fdmr-whatif-work.timer; do
  install -m 644 "$HERE/$u" /etc/systemd/system/$u
done

# The regions' timers: written to a scratch folder first, so a timetable that
# fails its check changes nothing.
NEW=$(mktemp -d)
(cd "$ROOT/python" && PYTHONDONTWRITEBYTECODE=1 "$PY" -m fdmr_runner.schedule units "$ROOT/regions" "$NEW") >/dev/null
for old in fdmr-hourly.timer fdmr-delta.timer fdmr-nightly.timer /etc/systemd/system/fdmr-cycle-*-*.timer; do
  name=$(basename "$old")
  [ -f "/etc/systemd/system/$name" ] || continue
  [ -f "$NEW/$name" ] && continue
  systemctl disable --now "$name" 2>/dev/null || true
  rm -f "/etc/systemd/system/$name"
done
for t in "$NEW"/*.timer; do
  install -m 644 "$t" /etc/systemd/system/
done

# The what-ifs' queue (#130), owned by the runner's user.
install -d -o fdmr -g fdmr /srv/fdmr-data/whatif /srv/fdmr-data/emulator
systemctl daemon-reload
# shellcheck disable=SC2046
systemctl enable --now $(cd "$NEW" && ls ./*.timer | sed 's|^\./||') fdmr-dev-server.service \
  fdmr-whatif.service fdmr-whatif-work.timer
rm -rf "$NEW"
systemctl list-timers 'fdmr-*' --no-pager
