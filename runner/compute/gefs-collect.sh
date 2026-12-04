#!/bin/sh
set -eu
exec "${FDMR_GEFS_PYTHON:?}" -m fdmr_runner.gefs_weather collect \
    --archive "${FDMR_GEFS_ARCHIVE:?}" --areas "${FDMR_GEFS_AREAS:?}"
