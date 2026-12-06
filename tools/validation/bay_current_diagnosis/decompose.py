"""Fixed-support descriptive error decomposition; no fitted predictions or scoring fix."""

from pathlib import Path
import argparse, json, hashlib
import numpy as np


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write(p, d):
    Path(p).write_text(json.dumps(d, indent=2, allow_nan=False) + "\n")


def vector(v):
    return [float(v.real), float(v.imag)]


def basic(o, m):
    e = m - o
    return {
        "pairs": len(o),
        "vector_mse_m2s2": float(np.mean(abs(e) ** 2)),
        "vector_rmse_mps": float(np.sqrt(np.mean(abs(e) ** 2))),
        "zero_rmse_mps": float(np.sqrt(np.mean(abs(o) ** 2))),
        "bias_east_north_mps": vector(e.mean()),
        "observed_mean_east_north_mps": vector(o.mean()),
        "model_mean_east_north_mps": vector(m.mean()),
        "observed_rms_speed_mps": float(np.sqrt(np.mean(abs(o) ** 2))),
        "model_rms_speed_mps": float(np.sqrt(np.mean(abs(m) ** 2))),
        "observed_centered_rms_mps": float(np.sqrt(np.mean(abs(o - o.mean()) ** 2))),
        "model_centered_rms_mps": float(np.sqrt(np.mean(abs(m - m.mean()) ** 2))),
    }


def decompose(t, o, m, periods):
    angles = (
        np.asarray(t)[:, None]
        * 2
        * np.pi
        / np.asarray(list(periods.values()))[None, :]
        / 3600
    )
    x = np.column_stack(
        [
            z
            for j in range(len(periods))
            for z in [np.cos(angles[:, j]), np.sin(angles[:, j])]
        ]
    )
    x -= x.mean(axis=0)
    e = m - o
    coef, _, rank, _ = np.linalg.lstsq(x, e - e.mean(), rcond=None)
    modeled = x @ coef
    remaining = e - e.mean() - modeled
    pieces = [
        float(abs(e.mean()) ** 2),
        float(np.mean(abs(modeled) ** 2)),
        float(np.mean(abs(remaining) ** 2)),
    ]
    result = {
        "rank": int(rank),
        "condition_number": float(np.linalg.cond(x)),
        "mean_mse": pieces[0],
        "astronomical_mse": pieces[1],
        "remaining_mse": pieces[2],
        "identity_error": float(sum(pieces) - np.mean(abs(e) ** 2)),
        "constituents": {},
    }
    oc = np.linalg.lstsq(x, o - o.mean(), rcond=None)[0]
    mc = np.linalg.lstsq(x, m - m.mean(), rcond=None)[0]
    for j, key in enumerate(periods):

        def phasor(c):
            return np.array(
                [
                    c[2 * j].real - 1j * c[2 * j + 1].real,
                    c[2 * j].imag - 1j * c[2 * j + 1].imag,
                ]
            )

        a, b = phasor(oc), phasor(mc)
        cross = np.sum(b * np.conj(a))
        oa = float(np.linalg.norm(a) / np.sqrt(2))
        ma = float(np.linalg.norm(b) / np.sqrt(2))
        result["constituents"][key] = {
            "observation_phasor_east_north": list(map(vector, a)),
            "model_phasor_east_north": list(map(vector, b)),
            "observed_vector_amplitude_rms_mps": oa,
            "model_vector_amplitude_rms_mps": ma,
            "amplitude_ratio": ma / oa if oa > 1e-12 else None,
            "cross_phase_degrees": float(np.angle(cross, deg=True))
            if abs(cross) > 1e-12
            else None,
        }
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    plan = json.loads(a.plan.read_text())
    root = Path(plan["inputs"]["pairs_root"])
    assert sha(root / "results.json") == plan["inputs"]["results_sha256"]
    old = json.loads((root / "results.json").read_text())
    for record in old["pair_files"]:
        assert sha(root / "pairs" / record["file"]) == record["sha256"]
    with np.load(root / "pairs/locations.npz") as z:
        data = {k: z[k] for k in z.files}
    chunks = []
    for path in sorted((root / "pairs").glob("hours-*.npz")):
        with np.load(path) as z:
            chunks.append({k: z[k] for k in z.files})
    data.update({k: np.concatenate([z[k] for z in chunks]) for k in chunks[0]})
    assert data["mask"].sum() == 66760
    fields = plan["branches"]
    periods = plan["period_hours"]
    t = data["t"] - data["t"][0]
    rows = []
    for j in range(len(data["lon"])):
        keep = data["mask"][:, j]
        n = int(keep.sum())
        row = {
            k: (bool(data[k][j]) if k == "gate_inside" else float(data[k][j]))
            for k in ["lon", "lat", "gate_inside"]
        }
        row.update(
            cell=j,
            radar_flat_index=int(data["radar_flat_index"][j]),
            pairs=n,
            branches={},
        )
        if n:
            o = data["observation"][keep, j]
            for branch in fields:
                m = data["model_" + branch][keep, j]
                score = basic(o, m)
                if n >= 168:
                    fit = decompose(t[keep], o, m, periods)
                    assert fit["rank"] == 8 and abs(fit["identity_error"]) < 1e-12
                    score["harmonics"] = fit
                row["branches"][branch] = score
        rows.append(row)
    panels = {}
    for panel in plan["panels"]:
        box = plan["boxes"].get(
            "near_Gate" if panel.startswith("near_Gate") else panel,
            [-90, 90, -180, 180],
        )
        s, n, w, e = box
        loc = (
            (data["lat"] >= s)
            & (data["lat"] <= n)
            & (data["lon"] >= w)
            & (data["lon"] <= e)
        )
        if panel == "near_Gate_inside":
            loc &= data["gate_inside"]
        elif panel == "near_Gate_outside":
            loc &= ~data["gate_inside"]
        panels[panel] = {}
        for name, (first, last) in [
            ("all", (0, 336)),
            *[(f"B{i + 1}", b) for i, b in enumerate(plan["blocks"])],
        ]:
            mask = data["mask"].copy()
            mask[:first] = False
            mask[last:] = False
            mask &= loc[None, :]
            summary = {
                "pairs": int(mask.sum()),
                "cells": int(mask.any(axis=0).sum()),
                "hours": int(mask.any(axis=1).sum()),
                "branches": {},
            }
            if mask.any():
                for branch in fields:
                    summary["branches"][branch] = basic(
                        data["observation"][mask], data["model_" + branch][mask]
                    )
            panels[panel][name] = summary
        for branch in fields:
            selected = [
                r
                for r in rows
                if loc[r["cell"]] and "harmonics" in r["branches"].get(branch, {})
            ]
            weights = np.array([r["pairs"] for r in selected])
            den = weights.sum()
            if den:
                sums = {
                    k: float(
                        sum(
                            r["pairs"] * r["branches"][branch]["harmonics"][k]
                            for r in selected
                        )
                        / den
                    )
                    for k in ["mean_mse", "astronomical_mse", "remaining_mse"]
                }
                sums.update(pairs=int(den), cells=len(selected))
                panels[panel]["all"]["branches"][branch]["orthogonal_decomposition"] = (
                    sums
                )
    result = {
        "plan_sha256": sha(a.plan),
        "source_sha256": sha(__file__),
        "paired_results_sha256": sha(root / "results.json"),
        "scope": plan["limits"],
        "panels": panels,
        "cells": rows,
    }
    write(a.out / "results.json", result)
    write(
        a.out / "identity.json",
        {
            "plan": plan,
            "input_pairs": old["pair_files"],
            "results_sha256": sha(a.out / "results.json"),
        },
    )
    print(json.dumps(panels["near_Gate_inside"]["all"], indent=2))


if __name__ == "__main__":
    main()
