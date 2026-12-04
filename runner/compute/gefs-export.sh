#!/bin/sh
# Installed as /home/fdmr/bin/fdmr-gefs-export on the compute host.
set -eu
# Configuration is root-owned; it is shared with the collection service.
set -a
# shellcheck disable=SC1091
. /etc/fdmr-gefs.conf
set +a
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
exec "${FDMR_GEFS_PYTHON:?}" -m fdmr_runner.gefs_weather export \
    --archive "${FDMR_GEFS_ARCHIVE:?}" --areas "${FDMR_GEFS_AREAS:?}"
