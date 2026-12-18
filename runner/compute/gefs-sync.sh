#!/bin/bash
# Run on the web runner. Import validates the bounded payload before publishing it.
# When the dedicated compute host is powered down / unreachable on SSH (exit 255),
# keep the existing archive cleanly rather than feeding 0 bytes into tar import.
set -euo pipefail
tmp=$(mktemp)
err=$(mktemp)
trap 'rm -f "$tmp" "$err"' EXIT

set +e
timeout 120s ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 \
    -o ServerAliveInterval=15 -o ServerAliveCountMax=2 \
    "${FDMR_GEFS_HOST:?}" /home/fdmr/bin/fdmr-gefs-export >"$tmp" 2>"$err"
rc=$?
set -e

if [ "$rc" -ne 0 ]; then
    if [ "$rc" -eq 255 ] && grep -Eiq "No route to host|Connection timed out|Network is unreachable|Connection refused|Could not resolve hostname" "$err"; then
        echo "GEFS: ${FDMR_GEFS_HOST} unreachable ($(tr '\n' ' ' <"$err" | cut -c1-120)); keeping existing archive" >&2
        exit 0
    fi
    cat "$err" >&2
    exit "$rc"
fi

"${FDMR_GEFS_PYTHON:?}" -m fdmr_runner.gefs_weather import \
    --archive "${FDMR_GEFS_ARCHIVE:?}" --areas "${FDMR_GEFS_AREAS:?}" <"$tmp"
