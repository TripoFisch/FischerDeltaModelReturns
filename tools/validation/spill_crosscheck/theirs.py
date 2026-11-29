"""OpenDrift's side of the spill cross-check (run.py): a separate program,
run in OpenDrift's own environment, that reads the cases and writes where
OceanDrift's element ends, in metres east and north of the case's origin on
an azimuthal equidistant projection about it (WGS84), the plane our side runs
on. OpenDrift (Dagestad et al. 2018,
ref:dagestad2018) is GPL version 2 only, which cannot be combined with our
GPL-3 code: it is run beside the engine, never imported by it.

    OPENDRIFT_PYTHON theirs.py SPEC.json OUT.json
"""

import json
import math
import sys
from datetime import datetime, timedelta, timezone

import numpy as np
import pyproj
from opendrift.models.oceandrift import OceanDrift
from opendrift.readers.basereader.continuous import ContinuousReader
from opendrift.readers.reader_constant import Reader as ConstantReader


class Eddy(ContinuousReader):
    """A solid-body eddy about (cx, cy) m on the plane `proj4`, turning once every `period` s."""

    def __init__(self, proj4, cx, cy, period):
        self.proj4, self.name = proj4, "eddy"
        self.variables = ["x_sea_water_velocity", "y_sea_water_velocity"]
        self.cx, self.cy, self.w = cx, cy, 2 * math.pi / period
        self.start_time = self.end_time = self.time_step = None
        self.xmin, self.xmax, self.ymin, self.ymax = -1e6, 1e6, -1e6, 1e6
        super().__init__()

    def get_variables(self, requested_variables, time=None, x=None, y=None, z=None):
        requested_variables, time, x, y, z, _ = self.check_arguments(requested_variables, time, x, y, z)
        dx, dy = np.asarray(x) - self.cx, np.asarray(y) - self.cy
        return {"x": x, "y": y, "z": z, "time": time,
                "x_sea_water_velocity": -self.w * dy, "y_sea_water_velocity": self.w * dx}


def main(spec_path, out_path):
    spec = json.loads(open(spec_path).read())
    plane = f"+proj=aeqd +lat_0={spec['lat0']} +lon_0={spec['lon0']} +datum=WGS84 +units=m"
    to_ll = pyproj.Transformer.from_crs(plane, "EPSG:4326", always_xy=True)
    start = datetime.fromtimestamp(spec["t0"], timezone.utc).replace(tzinfo=None)
    out = {"version": __import__("opendrift").__version__}
    for name, c in spec["cases"].items():
        o = OceanDrift(loglevel=50)
        o.set_config("environment:constant:horizontal_diffusivity", 0)
        o.set_config("drift:vertical_mixing", False)
        o.set_config("drift:advection_scheme", "runge-kutta")
        o.set_config("general:use_auto_landmask", False)
        o.set_config("general:coastline_action", "none")
        fields = {"x_wind": c["wind"][0], "y_wind": c["wind"][1],
                  "sea_surface_wave_stokes_drift_x_velocity": c["stokes"][0], "sea_surface_wave_stokes_drift_y_velocity": c["stokes"][1],
                  "land_binary_mask": 0}
        if c["current"] == "eddy":
            cx, cy = c["centre"]
            o.add_reader([Eddy(plane, cx, cy, spec["period"]), ConstantReader(fields)])
        else:
            o.add_reader(ConstantReader({**fields, "x_sea_water_velocity": c["u"], "y_sea_water_velocity": c["v"]}))
        x0, y0 = c["start"]
        lon0, lat0 = to_ll.transform(x0, y0)
        o.seed_elements(lon=lon0, lat=lat0, time=start, wind_drift_factor=c["windage"], z=0)
        o.run(duration=timedelta(hours=spec["hours"]), time_step=60, time_step_output=3600)
        lon, lat = o.result.lon.values.ravel(), o.result.lat.values.ravel()
        x, y = to_ll.transform(lon[-1], lat[-1], direction="INVERSE")
        out[name] = [float(x), float(y)]
    open(out_path, "w").write(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
