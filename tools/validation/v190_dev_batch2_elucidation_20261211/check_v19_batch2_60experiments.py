"""Strict RFC-8259 JSON & 60-item coverage checker for Sturgeon v1.9.0 Batch-2 (`C130`..`C144`)."""

from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
EVIDENCE_DIR = HERE / "evidence"

EXPECTED_RECEIPTS: tuple[str, ...] = (
    "c130_newark_18box_domain_arthur_kill_front_and_shooters.json",
    "c131_missouri_quadrature_and_duwamish_triple_passage.json",
    "c132_lake658_chaoborus_power_and_bivalve_burden.json",
    "c133_yolo_controlled_mallard_floc_age_expm_and_cov.json",
    "c134_carquinez_2x2_sac_travel_freq_and_3dye_pocket.json",
    "c135_rotterdam_lekhaven_2x2_unpinned_toe_maeslant_and_seiche.json",
    "c136_oil_within_spill_brier_ensembles_and_pah_fingerprints.json",
    "c137_atlas_stress_limiter_nonlinearity_flood_order_and_exact_decay.json",
    "c138_network_invariance_yjunction_shooters2d_and_wetdry300.json",
    "c139_missouri_hydraulic_k_fpt_crew_duwamish_ablation_and_pune_buffalo.json",
    "c140_layered_rest_compound_p1_wavespeeds_and_semi_implicit.json",
    "c141_sill_hydraulic_control_energy_audit_and_zero_water_salt_exchange.json",
    "c142_columbia_2d3d_drifters_mead_withdrawal_thermal_pulses_and_bar_rays.json",
    "c143_clock_leakage_extremes_wrong_physics_dimensionless_inverse_and_pareto.json",
    "c144_watershed_runoff_smap_gefs_landsat_snow_accounting_and_mallard.json",
)

EXPECTED_ITEMS: set[str] = (
    {f"Followup_#{i}" for i in range(1, 9)}
    | {f"Deep_#{i}" for i in range(1, 43)}
    | {f"Runoff_#{i}" for i in range(1, 11)}
)


def _assert_finite(obj: Any, path: str = "$") -> None:
    if isinstance(obj, float):
        if not math.isfinite(obj):
            raise ValueError(f"Non-finite float {obj!r} at {path}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _assert_finite(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for idx, v in enumerate(obj):
            _assert_finite(v, f"{path}[{idx}]")


def main() -> None:
    seen_items: dict[str, list[str]] = {}
    receipt_rows = []

    for fname in EXPECTED_RECEIPTS:
        fpath = EVIDENCE_DIR / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Missing Batch-2 receipt: {fpath}")
        raw = fpath.read_bytes()
        data = json.loads(
            raw.decode("utf-8"),
            parse_constant=lambda c: (_ for _ in ()).throw(ValueError(f"Forbidden JSON constant {c} in {fname}")),
        )
        _assert_finite(data, fname)
        items = data.get("batch2_items_covered", [])
        if not items:
            raise ValueError(f"{fname} declared empty batch2_items_covered")
        for it in items:
            seen_items.setdefault(it, []).append(fname)
        receipt_rows.append({
            "file": fname,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "elapsed_s": data.get("elapsed_s"),
            "items": items,
        })

    missing = sorted(EXPECTED_ITEMS - set(seen_items))
    extra = sorted(set(seen_items) - EXPECTED_ITEMS)
    if missing:
        raise AssertionError(f"Missing expected Batch-2 items: {missing}")
    if extra:
        raise AssertionError(f"Unexpected Batch-2 item IDs: {extra}")

    manifest = {
        "campaign": "v190_batch2_master_60experiment_manifest",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "receipt_count": len(receipt_rows),
        "unique_batch2_items_verified": len(seen_items),
        "expected_60_items_complete": True,
        "followups_verified": 8,
        "deep_elucidations_verified": 42,
        "watershed_runoff_verified": 10,
        "receipts": receipt_rows,
    }
    out_p = EVIDENCE_DIR / "v190_batch2_master_60experiment_manifest.json"
    out_p.write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(
        f"[VERIFIED] {len(receipt_rows)}/15 Batch-2 receipts, "
        f"{len(seen_items)}/60 unique items -> {out_p}"
    )


if __name__ == "__main__":
    main()
