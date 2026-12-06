"""Legacy API-only independent drainage/dispersion fixture; stdout JSON."""
import json

import fdmr_py


def run(ports, q, dispersion):
    cells = [([-10., 10.], [10., 10.], [10., 50.], 1.)]
    faces = [(0, -p - 1, 1., 90., -1, -1) for p in range(ports)]
    block = fdmr_py.Layered(cells, faces, ports, layers=1, manning=0., interfacial=0., dispersion=dispersion)
    block.set_still(0., [], [1.])
    initial = block.totals()
    bounds = [("flow", q, [], [0.])] * ports
    report = block.advance(.01, bounds, bounds, (0., 0.), (0., 0.))
    final = block.totals()
    transferred = [sum(row[k] for row in report[2]) for k in range(4)]
    return {"ports": ports, "q_each_m3_s": q, "dispersion_m": dispersion,
            "initial_water_salt": initial, "final_water_salt": final, "integrated_port_totals": report[2],
            "water_residual": final[0] - initial[0] - transferred[0] + transferred[1],
            "salt_residual": final[1] - initial[1] - transferred[2] + transferred[3]}


print(json.dumps({"full_drain": run(1, -100000., 1.), "fan_out": run(4, -1000., 100.)}, indent=2))

from pathlib import Path
import hashlib
import sys
print(json.dumps({"python": sys.version, "module": fdmr_py.__file__,
 "native": [{"name": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in Path(fdmr_py.__file__).parent.glob("*.so")]}))
