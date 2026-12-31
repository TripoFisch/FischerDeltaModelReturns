"""Native pressure, source-clock and exact-fallback checks."""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from pressure_guard import Control, GRAVITY, HOURS, PRODUCT, RHO, SECONDS, Weather, response
from pressure_messages import epoch, require, validate_catalog


def checks():
    t = epoch("20250116")+43200
    clocks = tuple(t+SECONDS)
    weather = Weather(PRODUCT, "X", "Y", "hPa", t-43200, clocks, t-3200, t-3000,
                      tuple([1010.] + [1020.]*(len(HOURS)-1)), "a"*64, 10.)
    c = Control("X", "Y", t, clocks, "m", "arbitrary", (-5.,)*len(HOURS), (1010.,)*1681, t+90, t, "b"*64)
    opts = dict(enabled=True, release=t+120)
    direct, status = response(c, weather, **opts)
    shift = 1000/(RHO*GRAVITY)
    require(status == "ready" and direct[0] == -5 and np.allclose(direct[1:], -5.-shift), "hydrostatics")
    offset = replace(c, y=tuple(x+2 for x in c.y))
    moved, _ = response(offset, weather, **opts)
    require(np.allclose(np.subtract(moved,direct), 2), "datum shift")
    delayed, _ = response(c, weather, lag=True, **opts)
    require(np.allclose(delayed, -5.-shift*(1-np.exp(-HOURS/6.))), "lag timing")
    p = replace(weather, hpa=(1020.,)*len(HOURS))
    anchored, _ = response(c, p, **opts)
    require(np.allclose(anchored, -5.-shift*np.minimum(1., HOURS/24)), "cutoff continuity")
    failures = {"disabled": (c, weather, {}), "no source": (c, None, opts),
                "late release": (c, weather, dict(enabled=True, release=clocks[1])),
                "unrecorded": (c, weather, dict(enabled=True))}
    for k,v in dict(source_digest="?", received=t+180, site="x", pressure_station="Z",
                    unit="Pa", product="analysis", distance_km=41, valid=clocks[1:],
                    hpa=weather.hpa[:-1], origin=t-86400, modified=t+1).items():
        failures["weather."+k] = c, replace(weather, **{k:v}), opts
    for k,v in dict(datum="", history_received=t+180, level_unit="ft", source_digest="x",
                    history_end=t+360, valid=tuple(x+3600 for x in clocks),
                    y=c.y[:-1], lookback_hpa=(float("nan"),)*1680+(1010.,)).items():
        failures["gauge."+k] = replace(c, **{k:v}), weather, opts
    failures["persistence forbidden"] = replace(c, lookback_hpa=c.lookback_hpa[:-1]+(float("nan"),)), weather, opts
    failures["pressure range"] = c, replace(weather, hpa=(760.,)+weather.hpa[1:]), opts
    for name,(control, w, flags) in failures.items():
        series, reason = response(control,w,**flags)
        require(series is control.y and reason != "ready", name)
    catalog = dict(param="msl", date="20250116", time="0000", stream="oper", type="fc",
                   levtype="sfc", step="12", _offset=100, _length=1234, **{"class":"od"})
    require(validate_catalog([catalog],"20250116",12) == (100,1234), "catalog")
    invalid = [[catalog]*2, [], [dict(catalog, type="an")], [dict(catalog, time="1200")],
               [dict(catalog, step="15")], [dict(catalog, date="20250115")]]
    for rows in invalid:
        try:
            validate_catalog(rows, "20250116",12)
        except ValueError:
            continue
        raise AssertionError("bad catalog")
    return dict(fallback=sorted(failures), invalid_catalogs=len(invalid), nominal_cm_per_10_hpa=shift*100)


if __name__ == "__main__":
    print(checks())
