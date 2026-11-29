#!/bin/sh
# Install the model runner's schedule and development server. Run as root
# inside the model runner container (CT 705); touches nothing outside it.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
chmod 755 "$HERE/cycle.sh"
for u in fdmr-cycle@.service fdmr-cycle-failed@.service fdmr-hourly.timer fdmr-nightly.timer fdmr-delta.timer fdmr-dev-server.service \
    fdmr-whatif.service fdmr-whatif-work.service fdmr-whatif-work.timer; do
  install -m 644 "$HERE/$u" /etc/systemd/system/$u
done
# The what-ifs' queue (#130), owned by the runner's user.
install -d -o fdmr -g fdmr /srv/fdmr-data/whatif
systemctl daemon-reload
systemctl enable --now fdmr-hourly.timer fdmr-nightly.timer fdmr-delta.timer fdmr-dev-server.service \
  fdmr-whatif.service fdmr-whatif-work.timer
systemctl list-timers 'fdmr-*' --no-pager
