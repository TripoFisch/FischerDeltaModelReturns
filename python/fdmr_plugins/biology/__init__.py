"""Unified slow-clock biology side-car plug-in (`fdmr_plugins.biology`,
issues #19, #28, #190, #228, #264, #276, #294).

Unites:
- slow-clock biogeomorphology channel modifiers, flow-disturbance scour hysteresis,
  and macro-climatic ENSO priors (`sidecar`);
- 4-guild estuarine bio-filtration and two-compartment benthic filter-feeder
  pollutant uptake & depuration half-lives (`biofilters`);
- target and protected fish habitat suitability, area-specific legal harvest
  rules, post-scour spawning cues, and short-term bite-window advisories (`fishing`);
- phytoplankton / cyanobacteria temperature-salinity bloom gates (`blooms`).

No hydrodynamic runner or solver module contains species or habitat rules.
"""

from __future__ import annotations

try:
    import fdmr_py as _native
except ImportError:  # pragma: no cover - Windows pure-Python test path
    _native = None

from . import biofilters, blooms, fields, fishing, sidecar
from .biofilters import (
    BenthicBedTracker,
    discover_benthic_habitat,
    evaluate_marsh_biofilter,
    load_biofilters,
    step_benthic_filter,
)
from .blooms import forecast as bloom_forecast
from .fields import daily, element_places
from .fishing import forecast as fishing_forecast
from .sidecar import (
    ARCHETYPES,
    CLEARING_METHODS,
    _PurePythonSideCar,
    build_sidecar,
    build_telemetry_packet,
    load_roster,
)

BioSideCar = _native.BioSideCar if (_native is not None and hasattr(_native, "BioSideCar")) else _PurePythonSideCar

__all__ = [
    "ARCHETYPES",
    "BenthicBedTracker",
    "BioSideCar",
    "CLEARING_METHODS",
    "biofilters",
    "bloom_forecast",
    "blooms",
    "build_sidecar",
    "build_telemetry_packet",
    "daily",
    "discover_benthic_habitat",
    "element_places",
    "evaluate_marsh_biofilter",
    "fields",
    "fishing",
    "fishing_forecast",
    "load_biofilters",
    "load_roster",
    "sidecar",
    "step_benthic_filter",
]
