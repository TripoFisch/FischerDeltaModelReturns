#!/bin/bash
# Run on the web runner. Import validates the bounded payload before publishing it.
set -euo pipefail
timeout 120s ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 \
    -o ServerAliveInterval=15 -o ServerAliveCountMax=2 \
    "${FDMR_GEFS_HOST:?}" /home/fdmr/bin/fdmr-gefs-export |
    "${FDMR_GEFS_PYTHON:?}" -m fdmr_runner.gefs_weather import \
        --archive "${FDMR_GEFS_ARCHIVE:?}" --areas "${FDMR_GEFS_AREAS:?}"
