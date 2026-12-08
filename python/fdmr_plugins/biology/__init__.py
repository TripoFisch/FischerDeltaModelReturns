"""Unified slow-clock biology side-car plug-in (`fdmr_plugins.biology`,
issues #19, #28, #190, #276).

Unites:
- slow-clock biogeomorphology channel modifiers (`sidecar`: the five physical
  archetypes plus human mechanical and chemical clearing overrides, backed by
  `fdmr_math::biology::SideCar`);
- target and protected fish habitat suitability and migration-flow cues
  (`fishing`, writing `fishing.json` from `regions/<id>/fishing.toml`);
- phytoplankton / cyanobacteria temperature-salinity bloom gates (`blooms`,
  writing `blooms.json` from `regions/<id>/blooms.toml`).

No hydrodynamic runner or solver module contains species or habitat rules.
"""

from __future__ import annotations

import fdmr_py

from . import blooms, fields, fishing, sidecar
from .blooms import forecast as bloom_forecast
from .fields import daily, element_places
from .fishing import forecast as fishing_forecast
from .sidecar import ARCHETYPES, CLEARING_METHODS, build_sidecar, load_roster

BioSideCar = fdmr_py.BioSideCar

__all__ = [
    "ARCHETYPES",
    "BioSideCar",
    "CLEARING_METHODS",
    "bloom_forecast",
    "blooms",
    "build_sidecar",
    "daily",
    "element_places",
    "fields",
    "fishing",
    "fishing_forecast",
    "load_roster",
    "sidecar",
]
