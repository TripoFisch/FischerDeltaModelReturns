"""Runner adapter bridging stored macro-climate (`cpc.py` ENSO/ONI) and multi-year
hydrologic records into `BioSideCar` and regional fish/bio-filter forecasts (#294).
"""

from __future__ import annotations

from fdmr_adapters import cpc
from fdmr_store import Store


def latest_climate_context(
    store: Store,
    as_of_s: int,
    *,
    upwelling_anomaly: float = 0.0,
    flow_percentile_365d: float = 0.5,
) -> dict[str, float | str]:
    """Read the latest Oceanic Niño Index (`oni`) and weekly `nino34` SST anomaly
    stored at or before `as_of_s` (`ref:cpc_enso`, `#294`).
    """
    lookback_s = as_of_s - 180 * 86_400
    oni_last = store.last_value(cpc.SOURCE, "oni", "sst_anomaly", lookback_s, as_of_s + 1)
    n34_last = store.last_value(cpc.SOURCE, "nino34", "sst_anomaly", lookback_s, as_of_s + 1)

    oni_c = float(oni_last.value) if (oni_last and oni_last.value is not None) else 0.0
    nino34_c = float(n34_last.value) if (n34_last and n34_last.value is not None) else oni_c

    if oni_c >= 0.5:
        phase = "el_nino"
    elif oni_c <= -0.5:
        phase = "la_nina"
    else:
        phase = "neutral"

    return {
        "oni_c": round(oni_c, 3),
        "nino34_c": round(nino34_c, 3),
        "enso_phase": phase,
        "upwelling_anomaly": round(float(upwelling_anomaly), 3),
        "flow_percentile_365d": round(min(max(float(flow_percentile_365d), 0.0), 1.0), 3),
    }
