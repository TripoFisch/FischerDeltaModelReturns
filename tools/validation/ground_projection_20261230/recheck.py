"""Independent displacement check on paired Landsat classifications and face addresses."""
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
from fdmr_plugins.flooded import ground

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base/'new_hope_events_20261230'))
sys.path.insert(0, str(base/'new_hope_pulse_20261230'))
import imagery
import boundary


def check(root):
    dates = ['1986-03-14', '1986-03-21', '1986-04-06', '1986-04-22', '1986-05-08', '1986-05-24']
    scenes = {f['properties']['datetime'][:10]: f for f in json.loads((root/'catalog.json').read_bytes())['features']}
    block = imagery.BLOCK
    scale = ground.raster_longitude_m(imagery.REGION, 'new_hope', block)
    ex = boundary.choices(block)
    true = np.array([block.where(int(c), longitude_m=scale) for c in imagery.IDS])
    result = {'scenes': {}, 'faces': {}}
    with patch.object(boundary, 'KX', scale):
        original = block.where
        with patch.object(block, 'where', lambda c: original(c, longitude_m=scale)):
            choices = boundary.choices(block)
            for k, value in choices.items():
                result['faces'][k] = dict(face=value[1], legacy_distance_m=ex[k][0],
                                           updated_distance_m=value[0], same_face=value[1] == ex[k][1])
    for day in dates:
        frame = scenes[day]
        previous, a = imagery.labels(frame)
        with patch.object(imagery, 'CORNERS', true), patch.object(imagery, 'KX', scale):
            current, b = imagery.labels(frame)
        both = (a[0] >= 0) & (b[0] >= 0)
        result['scenes'][day] = dict(previous=previous, corrected=current, both=int(both.sum()),
                                     different=int(((a[0] != b[0]) & both).sum()))
    return result


if __name__ == '__main__':
    print(json.dumps(check(Path(sys.argv[1])), indent=2, allow_nan=False))
