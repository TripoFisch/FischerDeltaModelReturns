"""Independent native-grid spot checks at the first and last development runs."""

import math
import json
from availability import HERE, ISSUES, cycle
from native import message, native
from single import single

out = []
for origin, h in [(ISSUES[0], 18), (ISSUES[-1], 342)]:
    run = cycle(origin)
    _, _, obj = native(origin)
    point, _, _ = single(origin)
    obs = point["hourly"]
    checked = {}
    for code, layer in (
        ("UGRD", "10 m above ground"),
        ("VGRD", "10 m above ground"),
        ("PRES", "surface"),
        ("SPFH", "2 m above ground"),
        ("TCDC", "entire atmosphere"),
    ):
        vals = message(run, h, obj[h], code, layer)
        checked[code] = vals
        print(code, vals["unit"], vals["value"], flush=True)
    speed = math.hypot(checked["UGRD"]["value"], checked["VGRD"]["value"])
    pressure = checked["PRES"]["value"] / 100
    q = checked["SPFH"]["value"]
    assert 700 < pressure < 1100 and 0 < q < 0.1
    loge = math.log(pressure * q / (0.622 + 0.378 * q) / 6.112)
    dew = 243.5 * loge / (17.67 - loge)
    compare = dict(
        wind_native_ms=speed,
        wind_point_ms=obs["wind_speed_10m"][h],
        dew_native_c=dew,
        dew_point_c=obs["dew_point_2m"][h],
        cloud_mean_percent=checked["TCDC"]["value"],
        cloud_point_percent=obs["cloud_cover"][h],
    )
    print(compare)
    out.append(
        dict(
            issue=origin.isoformat(),
            cycle=run.isoformat(),
            h=h,
            measurements=checked,
            comparison=compare,
        )
    )
(HERE / "components.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
