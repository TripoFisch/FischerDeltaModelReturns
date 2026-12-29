"""Retain contradictory angles while preserving the original, stopped audit."""

import json
from pathlib import Path

import numpy as np

from laboratory import (
    AREA,
    D2,
    FLOOR,
    FRAMES,
    OPENING,
    STORE,
    G,
    crossplots,
    freeze,
    lock,
    objects,
    pdf,
    save,
    series,
    sha,
)


def decode():
    f = STORE / "cs29.pdf"
    r = json.loads(Path("receipt-cs29.json").read_text())
    assert sha(f) == r["sha256"] and freeze() == r["identity"]
    book = pdf.PdfDocument(f)
    traces = {}
    for n in (13, 14, 19, 20):
        for key, panel in series(objects(book, n), n):
            assert key not in traces
            traces[key] = panel
    assert len(traces) == 24
    fig6 = crossplots(objects(book, 15))
    book.close()
    out = {}
    for i in (0, 2, 4):
        for d in (0, 1):
            qh, rad, frac = traces[3 + d, i, d]
            qang, angle_rad, _ = traces[5, i, d]
            ak, k_rad, _ = traces[11, i, d]
            aw, w_rad, _ = traces[12, i, d]
            q, h = qh.T
            a, k, w = qang[:, 1], ak[:, 1], aw[:, 1]
            assert min(q) > 0 and min(np.diff(q)) > 0 and min(h) > 0
            dq = max(abs(q - qang[:, 0]))
            da = max(max(abs(a - ak[:, 0])), max(abs(a - aw[:, 0])))
            assert dq < rad[0]
            incompatible = (
                np.maximum(abs(a - ak[:, 0]), abs(a - aw[:, 0])) >= angle_rad[1]
            )
            assert np.where(incompatible)[0].tolist() == (
                [1, 2] if (i, d) == (2, 1) else []
            )
            v = (q / AREA) ** 2 / (2 * G)
            lo, hi = [
                (h + sign * (rad[1] + FLOOR))
                * 2
                * G
                / ((q - sign * rad[0]) / AREA) ** 2
                for sign in (-1, 1)
            ]
            miss = (k + k_rad[1] < lo) | (k - k_rad[1] > hi)
            loading = w * q**2 / (G * D2 * AREA)
            coherent = loading[~incompatible]
            audit = {
                "angle_conflicts": np.where(incompatible)[0].tolist(),
                "flow_marker_half_width_cfs": rad[0],
                "head_marker_half_width_ft": rad[1],
                "max_marker_center_fraction": frac,
                "angle_flow_check_max_cfs": dq,
                "weight_loss_angle_check_max_deg": da,
                "flow_check_ok": bool(dq < rad[0]),
                "angle_check_ok": bool(da < angle_rad[1]),
                "ratio_marker_half_width": k_rad[1],
                "loss_ratio_error_max": max(abs(h / v - k)),
                "loss_ratio_inconsistent_indices": np.where(miss)[0].tolist(),
                "max_fractional_weight_spread": np.ptp(coherent) / np.mean(coherent),
                "equal_arm_weight_head_median_ft": np.median(coherent),
                "reported_min_opening_head_ft": OPENING[i],
                "weight_ratio_marker_half_width": w_rad[1],
            }
            if (i, d) == (0, 1):
                diff = np.max(abs(qh - fig6), axis=0)
                audit["redundant_high_no_inserts_error_cfs_ft"] = diff.tolist()
                assert np.all(diff < rad)
            out[i, d] = {
                "flow": q,
                "system_head": h,
                "kinetic": v,
                "angle": a,
                "ratio": k,
                "weight": w,
                "weight_ft": loading,
                "checks": audit,
            }
    return out


def main():
    lock("vectors.sha256")
    identity = lock("angles.sha256")
    traces = decode()
    arrays = {
        f"{k}_{i}_{d}": v
        for (i, d), z in traces.items()
        for k, v in z.items()
        if k != "checks"
    }
    dest = STORE / "laboratory.npz"
    assert not dest.exists()
    np.savez_compressed(dest, **arrays)
    checks = {f"inserts_{i}_head_{d}": z["checks"] for (i, d), z in traces.items()}
    save(
        "vectors.json",
        {
            "identity": identity,
            "frames": FRAMES,
            "private": sha(dest),
            "pairs": sum(len(z["flow"]) for z in traces.values()),
            "gauge_allowance_ft": FLOOR,
            "independent": checks,
        },
    )
    print(
        "six series",
        len(traces),
        "ratio conflicts",
        sum(len(z["loss_ratio_inconsistent_indices"]) for z in checks.values()),
    )


if __name__ == "__main__":
    main()
