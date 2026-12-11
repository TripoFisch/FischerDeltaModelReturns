"""Enforced World-Contract schema (`environment.toml`) for Sturgeon regions.

Every Sturgeon region pairs its physics solvers with a machine-validated
`environment.toml` World Contract that forces strict data hygiene on our own
models and gives external model builders an unambiguous blueprint to follow.

Each contract section answers two questions in plain, testable language:
1. "I expect this part of the world to give me information in the following
   ways" (`expects`: exact physical quantities, SI units, vertical datum or
   sensor height, cadence, and spatial binding; `sources`: wired adapters and
   forecast horizons).
2. "The model won't be as good as you want / I can't be as good as possible
   unless you give me this" (`warning_if_missing`: exact physical degradation
   when an input is absent, synthetic, or truncated before the forecast end).

Subsurface bathymetry (`[contracts.subsurface_bathymetry_and_geometry]`) is
never optional (`status = "not_applicable"` is forbidden): bays and sills,
offshore approaches and bars, and river/canal depths (`z, width, wetted
perimeter` cross-sections) determine wave celerity `sqrt(gH)`, junction
admittance splits, bottom salt-wedge intrusion, sill hydraulic control, and
compound-section sensor reconstruction.

CLI usage:
    python -m fdmr_runner.environment_schema --all
    python -m fdmr_runner.environment_schema regions/sf-bay-delta
"""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1

MANDATORY_CONTRACTS: tuple[str, ...] = (
    "subsurface_bathymetry_and_geometry",
    "weather",
    "precipitation_and_runoff",
    "land_saturation_and_extent",
    "ocean_and_tidal_boundaries",
    "river_and_dam_boundaries",
    "water_quality_and_biology",
)

ALLOWED_STATUSES: frozenset[str] = frozenset({
    "wired",
    "partial",
    "fallback",
    "not_applicable",
})

BATHYMETRY_SUBDOMAINS: dict[str, frozenset[str]] = {
    "bays_and_sills": frozenset({"surveyed", "binned_dem", "parametric", "not_present_in_domain", "missing"}),
    "offshore_and_bars": frozenset({"surveyed", "shelf_model", "parametric", "not_present_in_domain", "missing"}),
    "rivers_and_canals": frozenset({
        "surveyed_sections",
        "mixed_surveyed_and_transferred",
        "gauge_rating_wide_channel",
        "parametric",
        "missing",
    }),
}

DEGRADED_BATHYMETRY_MODES: frozenset[str] = frozenset({
    "parametric",
    "missing",
    "gauge_rating_wide_channel",
    "mixed_surveyed_and_transferred",
})


@dataclass
class EnvironmentReport:
    """Validation and self-diagnosis report for one region's `environment.toml`."""

    region_id: str
    path: str
    valid: bool
    errors: list[str] = field(default_factory=list)
    advisories: list[str] = field(default_factory=list)
    contract_statuses: dict[str, str] = field(default_factory=dict)
    bathymetry_coverage: dict[str, str] = field(default_factory=dict)
    borrowed_section_share: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _require_nonempty_str(mapping: dict[str, Any], key: str, ctx: str, errors: list[str]) -> str:
    val = mapping.get(key)
    if not isinstance(val, str) or not val.strip():
        errors.append(f"{ctx}.{key} must be a non-empty string")
        return ""
    return val.strip()


def validate_environment_dict(
    data: dict[str, Any],
    *,
    expected_region_id: str | None = None,
    expected_timezone: str | None = None,
) -> tuple[list[str], list[str], dict[str, str], dict[str, str]]:
    """Validate parsed `environment.toml` dictionary against World-Contract v1."""
    errors: list[str] = []
    advisories: list[str] = []
    statuses: dict[str, str] = {}
    bathy_cov: dict[str, str] = {}

    wc = data.get("world_contract")
    if not isinstance(wc, dict):
        errors.append("[world_contract] table is required")
        wc = {}
    if wc.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"world_contract.schema_version must equal {SCHEMA_VERSION}")
    reg_id = _require_nonempty_str(wc, "region_id", "world_contract", errors)
    if expected_region_id and reg_id and reg_id != expected_region_id:
        errors.append(f"world_contract.region_id '{reg_id}' does not match region.toml id '{expected_region_id}'")
    _require_nonempty_str(wc, "region_name", "world_contract", errors)
    _require_nonempty_str(wc, "vertical_datum", "world_contract", errors)
    tz = _require_nonempty_str(wc, "timezone", "world_contract", errors)
    if expected_timezone and tz and tz != expected_timezone:
        errors.append(f"world_contract.timezone '{tz}' does not match region.toml timezone '{expected_timezone}'")
    horizon_h = wc.get("forecast_horizon_hours")
    if not isinstance(horizon_h, int) or horizon_h < 0:
        errors.append("world_contract.forecast_horizon_hours must be a non-negative integer")
        horizon_h = 0

    acc = data.get("accounting")
    if not isinstance(acc, dict):
        errors.append("[accounting] table is required")
    else:
        _require_nonempty_str(acc, "single_counted_runoff_rule", "accounting", errors)
        _require_nonempty_str(acc, "single_counted_storage_rule", "accounting", errors)
        if not isinstance(acc.get("direct_open_water_rain_separated"), bool):
            errors.append("accounting.direct_open_water_rain_separated must be a boolean")
        if not isinstance(acc.get("waterbody_four_questions_verified"), bool):
            errors.append("accounting.waterbody_four_questions_verified must be a boolean")

    contracts = data.get("contracts")
    if not isinstance(contracts, dict):
        errors.append("[contracts] table is required")
        return errors, advisories, statuses, bathy_cov

    for cname in MANDATORY_CONTRACTS:
        sec = contracts.get(cname)
        ctx = f"contracts.{cname}"
        if not isinstance(sec, dict):
            errors.append(f"[{ctx}] mandatory contract table is missing")
            continue
        st = sec.get("status")
        if st not in ALLOWED_STATUSES:
            errors.append(f"{ctx}.status must be one of {sorted(ALLOWED_STATUSES)}, got {st!r}")
            continue
        statuses[cname] = st

        if cname == "subsurface_bathymetry_and_geometry" and st == "not_applicable":
            errors.append(
                "contracts.subsurface_bathymetry_and_geometry.status cannot be 'not_applicable': "
                "every water model requires underwater bathymetry / river depth"
            )

        warn_msg = _require_nonempty_str(sec, "warning_if_missing", ctx, errors)
        if cname == "subsurface_bathymetry_and_geometry" and warn_msg:
            low = warn_msg.lower()
            if "won't be as good as you want" not in low and "cannot be as good" not in low and "can't be as good" not in low:
                errors.append(
                    "contracts.subsurface_bathymetry_and_geometry.warning_if_missing must explicitly state the "
                    "'the model won't be as good as you want' subsurface bathymetry degradation rule"
                )

        expects = sec.get("expects")
        if not isinstance(expects, list) or len(expects) == 0:
            errors.append(f"{ctx}.expects must be a non-empty list of expected physical input specifications")
        else:
            for idx, item in enumerate(expects):
                ictx = f"{ctx}.expects[{idx}]"
                if not isinstance(item, dict):
                    errors.append(f"{ictx} must be an inline table / dict")
                    continue
                _require_nonempty_str(item, "quantity", ictx, errors)
                _require_nonempty_str(item, "unit", ictx, errors)
                _require_nonempty_str(item, "datum_or_reference", ictx, errors)
                _require_nonempty_str(item, "description", ictx, errors)

        sources = sec.get("sources")
        if st in ("wired", "partial"):
            if not isinstance(sources, list) or len(sources) == 0:
                errors.append(f"{ctx}.sources must list at least one data source when status is '{st}'")
            else:
                max_src_horizon = 0
                has_horizon = False
                for idx, sitem in enumerate(sources):
                    sctx = f"{ctx}.sources[{idx}]"
                    if not isinstance(sitem, dict):
                        errors.append(f"{sctx} must be an inline table / dict")
                        continue
                    _require_nonempty_str(sitem, "provider", sctx, errors)
                    _require_nonempty_str(sitem, "dataset_or_adapter", sctx, errors)
                    if "horizon_hours_ahead" in sitem:
                        hh = sitem["horizon_hours_ahead"]
                        if not isinstance(hh, (int, float)) or hh < 0:
                            errors.append(f"{sctx}.horizon_hours_ahead must be >= 0")
                        else:
                            has_horizon = True
                            max_src_horizon = max(max_src_horizon, int(hh))
                if (
                    has_horizon
                    and horizon_h > 0
                    and max_src_horizon < horizon_h
                    and cname in ("weather", "precipitation_and_runoff", "ocean_and_tidal_boundaries")
                ):
                    advisories.append(
                        f"[{cname}] Forecast horizon gap: wired sources reach +{max_src_horizon}h ahead while "
                        f"region outlook spans +{horizon_h}h ({warn_msg})"
                    )
        elif not isinstance(sources, list):
            errors.append(f"{ctx}.sources must be a list (may be empty only for fallback/not_applicable)")

        if st in ("partial", "fallback") and warn_msg:
            advisories.append(f"[{cname} · status={st}] {warn_msg}")

        if cname == "subsurface_bathymetry_and_geometry":
            cov = sec.get("coverage")
            if not isinstance(cov, dict):
                errors.append(f"{ctx}.coverage table is required with keys {sorted(BATHYMETRY_SUBDOMAINS)}")
            else:
                for subk, allowed in BATHYMETRY_SUBDOMAINS.items():
                    sv = cov.get(subk)
                    if sv not in allowed:
                        errors.append(f"{ctx}.coverage.{subk} must be one of {sorted(allowed)}, got {sv!r}")
                    else:
                        bathy_cov[subk] = sv
                        if sv in DEGRADED_BATHYMETRY_MODES:
                            advisories.append(
                                f"[subsurface_bathymetry_and_geometry.{subk}={sv}] "
                                f"The model won't be as good as you want until {subk.replace('_', ' ')} has full "
                                f"surveyed subsurface bathymetry: {warn_msg}"
                            )

    return errors, advisories, statuses, bathy_cov


def diagnose_region_environment(region_dir: Path) -> EnvironmentReport:
    """Validate `region_dir/environment.toml` and cross-check regional geometry files."""
    region_dir = Path(region_dir)
    env_path = region_dir / "environment.toml"
    reg_path = region_dir / "region.toml"
    expected_id: str | None = region_dir.name
    expected_tz: str | None = None

    if reg_path.exists():
        reg_cfg = tomllib.loads(reg_path.read_text(encoding="utf-8"))
        expected_id = reg_cfg.get("id", expected_id)
        expected_tz = reg_cfg.get("timezone")

    if not env_path.exists():
        return EnvironmentReport(
            region_id=expected_id or region_dir.name,
            path=str(env_path),
            valid=False,
            errors=[f"Missing mandatory environment.toml at {env_path}"],
        )

    raw = tomllib.loads(env_path.read_text(encoding="utf-8"))
    errors, advisories, statuses, bathy_cov = validate_environment_dict(
        raw,
        expected_region_id=expected_id,
        expected_timezone=expected_tz,
    )

    # Cross-check network cross-section provenance (`sections_from` borrowed reaches vs surveyed bathymetry)
    borrowed_share: float | None = None
    tidal_toml = region_dir / "tidal.toml"
    if tidal_toml.exists():
        tcfg = tomllib.loads(tidal_toml.read_text(encoding="utf-8"))
        chs = tcfg.get("channels", [])
        if chs:
            n_borrowed = sum(1 for c in chs if "sections_from" in c)
            borrowed_share = round(n_borrowed / len(chs), 4)
            if n_borrowed > 0:
                if bathy_cov.get("rivers_and_canals") == "surveyed_sections":
                    errors.append(
                        f"tidal.toml has {n_borrowed}/{len(chs)} channels using 'sections_from', so "
                        "coverage.rivers_and_canals must be 'mixed_surveyed_and_transferred' rather than 'surveyed_sections'"
                    )
                advisories.append(
                    f"[geometry cross-check] {n_borrowed}/{len(chs)} network channels ({100.0 * borrowed_share:.1f}%) "
                    "transfer cross-sections via 'sections_from'; replace with local bathymetric soundings where available."
                )

    return EnvironmentReport(
        region_id=expected_id or region_dir.name,
        path=str(env_path),
        valid=(len(errors) == 0),
        errors=errors,
        advisories=advisories,
        contract_statuses=statuses,
        bathymetry_coverage=bathy_cov,
        borrowed_section_share=borrowed_share,
    )


def diagnose_all_regions(regions_root: Path) -> list[EnvironmentReport]:
    """Validate every region folder under `regions_root` that contains a `region.toml`."""
    reports: list[EnvironmentReport] = []
    for sub in sorted(Path(regions_root).iterdir()):
        if sub.is_dir() and (sub / "region.toml").exists():
            reports.append(diagnose_region_environment(sub))
    return reports


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate Sturgeon environment.toml World Contracts")
    ap.add_argument("target", nargs="?", default=None, help="Path to a region directory (e.g. regions/sf-bay-delta)")
    ap.add_argument("--all", action="store_true", help="Validate all regions under regions/")
    ap.add_argument("--regions-root", default=None, help="Override path to regions/ root")
    ap.add_argument("--json", action="store_true", help="Emit JSON report")
    args = ap.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[2]
    regions_root = Path(args.regions_root) if args.regions_root else (repo_root / "regions")

    if args.all or args.target is None:
        reports = diagnose_all_regions(regions_root)
    else:
        reports = [diagnose_region_environment(Path(args.target))]

    if args.json:
        print(json.dumps([r.to_dict() for r in reports], indent=2))
    else:
        for r in reports:
            mark = "PASS" if r.valid else "FAIL"
            print(f"[{mark}] {r.region_id} ({r.path})")
            for err in r.errors:
                print(f"   ERROR: {err}")
            for adv in r.advisories:
                print(f"   ADVISORY: {adv}")

    return 0 if all(r.valid for r in reports) else 1


if __name__ == "__main__":
    sys.exit(main())
