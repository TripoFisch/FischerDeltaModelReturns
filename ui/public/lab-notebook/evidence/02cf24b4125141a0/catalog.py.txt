"""Prepare warmed solver states for the five preselected historical development windows."""
import datetime as dt
import json
from pathlib import Path
import sys
from unittest.mock import patch
from fdmr_plugins.dsm2 import shadow_transport

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'delta_heat_mud_20261230'))
from water import capture, forecast_origin, Captured


def issue(day):
    assert day in ('08-19', '09-03', '10-03', '10-18', '11-02')
    return int(dt.datetime.fromisoformat(f'2026-{day}T08:00:00+00:00').timestamp())


def prepare(base, path, day):
    run = base / '20261119T1200Z-asof'
    start = issue(day)
    actual = shadow_transport._solver_grid

    def remember(*args, **kwargs):
        grid = actual(*args, **kwargs)
        path.with_name('channels.json').write_text(json.dumps(grid.channel_ids, default=int))
        return grid
    with patch.object(shadow_transport, 'prepare', capture), patch.object(shadow_transport, '_solver_grid', remember):
        try:
            forecast_origin.own_water(base/'region', run, run/'qual_ec.inp', 21, start, end=start+14*86400,
                                      warmup_days=7, dsstool=base/'runtime/dsstool')
        except Captured:
            pass
        else:
            raise AssertionError("unexpected hydraulic driver")


if __name__ == '__main__':
    prepare(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
