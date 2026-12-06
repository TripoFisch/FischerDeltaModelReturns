"""Passive checks for the quantity registry's ``level`` and ``bed_level``.

No offset is inferred, no state is changed and a signed water-surface slope
is not a friction slope. Operators must supply actual spatial/time support.
Unknown error covariance stays unknown instead of becoming independence.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import math


@dataclass(frozen=True)
class VerticalReference:
    name: str
    # Local tidal datums need a station-specific scope. A bare MSL is unsafe.
    scope: str
    realization: str | None = None
    epoch: str | None = None
    tide_system: str | None = None


@dataclass(frozen=True)
class Level:
    value: float | None
    unit: str
    reference: VerticalReference | None
    start_utc: int
    end_utc: int
    support: str
    quality: str
    evidence: str
    sigma_m: float | None = None
    quantity: str = "level"


def reasons(level: Level, *, allow_suspect: bool = False) -> list[str]:
    """Why a supplied record cannot be used in an absolute-height check."""
    errors = []
    if level.value is None or not math.isfinite(level.value):
        errors.append("missing_or_nonfinite_value")
    if level.unit != "m":
        errors.append("non_si_height")
    if level.quantity not in {"level", "bed_level"}:
        errors.append("not_absolute_height")
    if level.reference is None or not level.reference.name or not level.reference.scope:
        errors.append("unknown_vertical_reference")
    if any(isinstance(t, bool) or not isinstance(t, int) for t in (level.start_utc, level.end_utc)):
        errors.append("invalid_utc_support")
    elif level.end_utc < level.start_utc:
        errors.append("reversed_time_support")
    if not level.support:
        errors.append("unknown_spatial_support")
    if level.quality not in ({"good", "suspect"} if allow_suspect else {"good"}):
        errors.append("ineligible_quality")
    if not level.evidence:
        errors.append("missing_provenance")
    if level.sigma_m is not None and (not math.isfinite(level.sigma_m) or level.sigma_m < 0):
        errors.append("invalid_uncertainty")
    return errors


def difference(a: Level, b: Level, *, covariance_m2: float | None = None,
               same_support: bool = True, allow_suspect: bool = False) -> dict:
    """a minus b; require explicit matching reference and time support.

Set same_support=False only for two distinct, declared along-water endpoints.
Identical nominal references with unspecified realization remain nominal checks;
the result explicitly lists the unspecified reference attributes.
"""
    errors = [f"a:{x}" for x in reasons(a, allow_suspect=allow_suspect)]
    errors += [f"b:{x}" for x in reasons(b, allow_suspect=allow_suspect)]
    if a.reference != b.reference:
        errors.append("different_vertical_references")
    if (a.start_utc, a.end_utc) != (b.start_utc, b.end_utc):
        errors.append("different_time_support")
    if same_support and a.support != b.support:
        errors.append("different_spatial_support")
    if a.quantity != b.quantity:
        errors.append("different_quantities")
    sigma = None
    if covariance_m2 is not None:
        if a.sigma_m is None or b.sigma_m is None:
            errors.append("covariance_without_marginal_uncertainty")
        elif (not math.isfinite(covariance_m2)
              or abs(covariance_m2) > a.sigma_m * b.sigma_m + 1e-15):
            errors.append("invalid_covariance")
        else:
            variance = a.sigma_m ** 2 + b.sigma_m ** 2 - 2 * covariance_m2
            sigma = math.sqrt(max(0.0, variance))
    unknown = [key for key in ("realization", "epoch", "tide_system")
               if a.reference is None or getattr(a.reference, key) is None]
    return {"eligible": not errors, "reasons": errors,
            "difference_m": a.value - b.value if not errors else None,
            "sigma_m": sigma if not errors else None,
            "reference_attributes_unspecified": unknown}


def surface_slope(upstream: Level, downstream: Level, length_m: float, *,
                  path_evidence: str, covariance_m2: float | None = None,
                  allow_suspect: bool = False) -> dict:
    """(upstream level - downstream level)/positive along-water distance.

Zero and reverse gradients are valid. This makes no current-speed prediction.
Distance is treated as fixed: any geometric distance uncertainty is additional.
"""
    result = difference(upstream, downstream, covariance_m2=covariance_m2,
                        same_support=False, allow_suspect=allow_suspect)
    if upstream.quantity != "level" or downstream.quantity != "level":
        result["reasons"].append("surface_slope_requires_water_levels")
    if not math.isfinite(length_m) or length_m <= 0 or not path_evidence:
        result["reasons"].append("unknown_or_reversed_along_water_distance")
    result["eligible"] = not result["reasons"]
    result["slope"] = result["difference_m"] / length_m if result["eligible"] else None
    result["sigma_slope"] = (result["sigma_m"] / length_m
                             if result["eligible"] and result["sigma_m"] is not None else None)
    result["distance_uncertainty_included"] = False
    return result


@dataclass(frozen=True)
class DatumTransform:
    source: VerticalReference
    target: VerticalReference
    offset_m: float
    sigma_m: float
    support: str
    valid_from_utc: int
    valid_to_utc: int
    evidence: str


def transform(level: Level, tie: DatumTransform, *, covariance_m2: float | None = None) -> Level:
    """Apply a caller-verified local vertical tie, never a fitted residual.

Covariance is between the input height and added offset. Without it, total
uncertainty stays unknown; sigma of the offset alone is not total uncertainty.
"""
    if (any(isinstance(t, bool) or not isinstance(t, int)
            for t in (tie.valid_from_utc, tie.valid_to_utc))
            or tie.valid_to_utc < tie.valid_from_utc):
        raise ValueError("invalid vertical transformation UTC validity")
    if (reasons(level, allow_suspect=True) or level.reference != tie.source
            or level.support != tie.support or not tie.evidence
            or not tie.target.name or not tie.target.scope
            or not tie.valid_from_utc <= level.start_utc <= level.end_utc <= tie.valid_to_utc
            or not math.isfinite(tie.offset_m) or not math.isfinite(tie.sigma_m) or tie.sigma_m < 0):
        raise ValueError("ineligible vertical transformation")
    sigma = None
    if covariance_m2 is not None:
        if (level.sigma_m is None or not math.isfinite(covariance_m2)
                or abs(covariance_m2) > level.sigma_m * tie.sigma_m + 1e-15):
            raise ValueError("invalid transformation covariance")
        sigma = math.sqrt(max(0.0, level.sigma_m ** 2 + tie.sigma_m ** 2 + 2 * covariance_m2))
    return replace(level, value=level.value + tie.offset_m, reference=tie.target,
                   sigma_m=sigma, evidence=f"{level.evidence}; transform:{tie.evidence}")
