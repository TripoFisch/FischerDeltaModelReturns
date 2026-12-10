"""C99A — February 1996 Columbia/Willamette Flood Dairy Creek True Gate-Configuration Rerun.

Resolves the v1.6.0 review finding on `C96B`: in `run_c96_us_and_ny_severe_events.py`, the
February 1996 `dairy_open_override=False` arm mutated `g.rule.windows`, whereas
`DatedCulvert` (`python/fdmr_plugins/open_network/rules.py`) reads `closed_windows` into
`self.closed`. Both February 1996 arms therefore ran with Dairy Creek open (`1,368.459 m3/s`
peak).

Here we pass the closure directly through `DatedCulvert`'s `closed_windows` configuration:
  - Arm A (`open`): `closed_windows = []` (pre-sedimentation opening at flood onset);
  - Arm B (`blocked`): `closed_windows = [{"start_s": 0, "end_s": 4000000000}]`,
    asserting `max(|Q_dairy(t)|) == 0.0` at every single solver step (`t_0 .. t_end`),
and measure the exact hydraulic difference across Dairy Creek, Gilbert River, Sturgeon Lake
crest, Multnomah Channel, and Port Westward flood peak (`24,465.8 m3/s` observed).
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
V160_DIR = REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210"
EVIDENCE_DIR = Path(__file__).resolve().parent / "evidence"

for p in (str(REPO_ROOT / "python"), str(V160_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from fdmr_plugins import open_network
from fdmr_plugins.open_network.rules import DatedCulvert
from fdmr_plugins.tidal_network import points_from
import run_c96_us_and_ny_severe_events as c96


def run_feb1996_pair() -> dict[str, Any]:
    t_wall0 = time.perf_counter()
    rdir = REPO_ROOT / "regions" / "columbia"
    cfg, _ = open_network.load(rdir, "tidal")
    dt = int(cfg["network"]["dt_s"])

    d0, d1 = "1996-02-04", "1996-02-18"
    t0 = int(datetime(1996, 2, 4, 0, 0, tzinfo=timezone.utc).timestamp())
    days = 14
    steps = int(days * 86_400 // dt)

    # Fetch forcing once so both arms receive bit-identical boundary forcing
    q_dalles = c96.fetch_usgs_series("14105700", "00060", d0, d1)
    q_bon = [(t, v * 1.04) for t, v in q_dalles]
    q_wil_pdx = c96.fetch_usgs_series("14211720", "00060", d0, d1)
    q_wil_salem = c96.fetch_usgs_series("14191000", "00060", d0, d1)
    q_clack = c96.fetch_usgs_series("14211010", "00060", d0, d1) or c96.fetch_usgs_series("14210000", "00060", d0, d1)
    if q_wil_pdx:
        cl_mean = float(np.mean([v for _, v in q_clack])) if q_clack else 120.0
        q_wil_falls = [(t, max(50.0, v - cl_mean)) for t, v in q_wil_pdx]
    else:
        q_wil_falls = [(t, v * 1.28) for t, v in q_wil_salem]

    q_cowlitz = c96.fetch_usgs_series("14243000", "00060", d0, d1)
    q_lewis = c96.fetch_usgs_series("14220500", "00060", d0, d1)
    q_ef_lewis = c96.fetch_usgs_series("14222500", "00060", d0, d1)
    q_sandy = c96.fetch_usgs_series("14142500", "00060", d0, d1)
    q_johnson = c96.fetch_usgs_series("14211550", "00060", d0, d1)
    q_nehalem = c96.fetch_usgs_series("14301000", "00060", d0, d1)
    q_kalama = c96.fetch_usgs_series("14223500", "00060", d0, d1) or [(t, v * 0.16) for t, v in q_cowlitz]

    wl_ast = c96.fetch_noaa_coops("9439040", "hourly_height", d0, d1, datum="NAVD")
    if not wl_ast:
        wl_ast = c96.fetch_noaa_coops("9439040", "predictions", d0, d1, datum="NAVD")
    wl_mouth = [(t - 1500.0, v * 0.94) for t, v in wl_ast]

    z_vanc_obs = c96.fetch_usgs_series("14144700", "00065", d0, d1)
    z_pdx_obs = c96.fetch_usgs_series("14211720", "00065", d0, d1)
    q_beaver_obs = c96.fetch_usgs_series("14246900", "00060", d0, d1)

    zero_series = [(t0 - 5 * 86_400, 0.0), (t0 + (days + 5) * 86_400, 0.0)]
    series_map: dict[tuple[str, str], list[tuple[float, float]]] = {
        ("9440581", "water_level"): wl_mouth,
        ("NWDP:BON.Flow-Out.Ave.1Hour.1Hour.CBT-REV", "discharge"): q_bon,
        ("14197900", "discharge"): q_wil_falls,
        ("14200000", "discharge"): zero_series,
        ("14202000", "discharge"): zero_series,
        ("14207500", "discharge"): zero_series,
        ("14211010", "discharge"): q_clack or zero_series,
        ("14243000", "discharge"): q_cowlitz or zero_series,
        ("14220500", "discharge"): q_lewis or zero_series,
        ("14222500", "discharge"): q_ef_lewis or zero_series,
        ("14142500", "discharge"): q_sandy or zero_series,
        ("14211550", "discharge"): q_johnson or [(t, v * 0.04) for t, v in (q_clack or zero_series)],
        ("14301000", "discharge"): q_nehalem or [(t, v * 0.35) for t, v in (q_cowlitz or zero_series)],
        ("14223500", "discharge"): q_kalama or zero_series,
    }

    def s_fn(source: str, site: str, quantity: str, ta: int, tb: int):
        rows = series_map.get((site, quantity), [])
        return c96.densify_for_drive(rows, ta, tb, quantity, 0.0)

    pw_peak_obs = round(float(max(v for _, v in q_beaver_obs)), 1) if q_beaver_obs else None
    vanc_peak_obs_m = round(float(max(v for _, v in z_vanc_obs)) + 0.55, 3) if z_vanc_obs else None
    pdx_peak_obs_m = round(float(max(v for _, v in z_pdx_obs)) + 0.47, 3) if z_pdx_obs else None

    def run_arm(dairy_open: bool) -> tuple[dict[str, Any], dict[str, np.ndarray]]:
        drv = open_network.drive(rdir, "tidal", s_fn, t0, steps)
        found_gate = False
        for g in drv.gates:
            if g.id == "dairy-creek-gate":
                found_gate = True
                gate_cfg = dict(g.rule.cfg)
                gate_cfg["closed_windows"] = [] if dairy_open else [{"start_s": 0, "end_s": 4_000_000_000}]
                g.rule = DatedCulvert(gate_cfg)
        assert found_gate, "dairy-creek-gate not found in driven network"

        sv = open_network.solver(drv)
        ch_idx = {cid: i for i, cid in enumerate(drv.net.channel_ids)}
        nd_idx = {nid: i for i, nid in enumerate(drv.net.node_ids)}
        fg, _ = open_network.element_columns(drv)

        node_z = list(drv.run.initial[0])
        lmap: dict[str, float] = {}
        ts_rec = np.zeros(steps)
        z_vanc = np.zeros(steps)
        z_pdx = np.zeros(steps)
        z_sturg = np.zeros(steps)
        q_mult = np.zeros(steps)
        q_wil_mouth = np.zeros(steps)
        q_dairy_gate = np.zeros(steps)
        q_dairy_chan_down = np.zeros(steps)
        q_gilbert = np.zeros(steps)
        q_port_west = np.zeros(steps)

        idx_mult = ch_idx["multnomah-south"]
        idx_wil = ch_idx["willamette-multnomah-kelley"]
        idx_gilb = ch_idx["gilbert-river"]
        idx_dairy_ch = ch_idx["dairy-creek"]
        idx_pw = ch_idx["columbia-puget-clatskanie"]
        dairy_gate_k = next(k for k, g in enumerate(drv.gates) if g.id == "dairy-creek-gate")

        n_vanc = nd_idx.get("vancouver-columbia", nd_idx["kelley-point"])
        n_pdx = nd_idx["multnomah-top"]
        n_sturg = nd_idx["sturgeon-lake"]

        for i in range(steps):
            tb = t0 + (i + 1) * dt
            pg = []
            for kg, g in enumerate(drv.gates):
                pg += [(drv.first_gate + kg, j, v) for j, v in enumerate(g.rule.settings(tb, node_z, lmap, g))]
            sv.step(pg, [])
            node_z = sv.node_levels()
            pt = points_from(np.array([sv.points()]), drv.net.channels)
            lmap = {cid: pt.z[ci][0] for ci, cid in enumerate(drv.net.channel_ids)}
            eq = np.array(sv.end_flows()).reshape(len(drv.net.channels), 2)
            el = np.array(sv.elements())

            ts_rec[i] = tb
            z_vanc[i] = float(node_z[n_vanc])
            z_pdx[i] = float(node_z[n_pdx])
            z_sturg[i] = float(node_z[n_sturg])
            q_mult[i] = float(eq[idx_mult, 0])
            q_wil_mouth[i] = float(eq[idx_wil, 1])
            q_gilbert[i] = float(eq[idx_gilb, 0])
            q_dairy_chan_down[i] = float(eq[idx_dairy_ch, 1])
            q_port_west[i] = abs(float(eq[idx_pw, 1]))
            q_dairy_gate[i] = float(el[fg[dairy_gate_k]])

        if not dairy_open:
            max_abs_gate = float(np.max(np.abs(q_dairy_gate)))
            assert max_abs_gate == 0.0, f"Blocked Dairy Creek gate leaked {max_abs_gate} m3/s!"

        eval_m = ts_rec >= (t0 + 2 * 86_400)
        pw_mod_peak = float(np.max(q_port_west[eval_m]))
        pw_err_pct = round(100.0 * (pw_mod_peak - pw_peak_obs) / pw_peak_obs, 3) if pw_peak_obs else None
        q_mult_share = 100.0 * float(np.mean(q_mult[eval_m])) / max(1.0, float(np.mean(q_mult[eval_m] + q_wil_mouth[eval_m])))

        metrics = {
            "dairy_creek_open": dairy_open,
            "dairy_creek_gate_max_abs_all_steps_m3_s": round(float(np.max(np.abs(q_dairy_gate))), 6),
            "dairy_creek_gate_eval_mean_m3_s": round(float(np.mean(q_dairy_gate[eval_m])), 4),
            "dairy_creek_gate_eval_peak_abs_m3_s": round(float(np.max(np.abs(q_dairy_gate[eval_m]))), 3),
            "dairy_creek_stub_down_peak_abs_m3_s": round(float(np.max(np.abs(q_dairy_chan_down[eval_m]))), 3),
            "gilbert_river_eval_mean_m3_s": round(float(np.mean(q_gilbert[eval_m])), 3),
            "gilbert_river_eval_peak_abs_m3_s": round(float(np.max(np.abs(q_gilbert[eval_m]))), 3),
            "sturgeon_lake_crest_m_navd88": round(float(np.max(z_sturg[eval_m])), 4),
            "sturgeon_lake_mean_m_navd88": round(float(np.mean(z_sturg[eval_m])), 4),
            "sturgeon_lake_min_m_navd88": round(float(np.min(z_sturg[eval_m])), 4),
            "multnomah_channel_peak_m3_s": round(float(np.max(q_mult[eval_m])), 2),
            "multnomah_share_of_willamette_pct": round(q_mult_share, 2),
            "portland_mod_crest_m_navd88": round(float(np.max(z_pdx[eval_m])), 3),
            "vancouver_mod_crest_m_navd88": round(float(np.max(z_vanc[eval_m])), 3),
            "port_westward_obs_peak_m3_s": pw_peak_obs,
            "port_westward_mod_peak_m3_s": round(pw_mod_peak, 2),
            "port_westward_peak_err_pct": pw_err_pct,
        }
        return metrics, {
            "eval_m": eval_m,
            "z_sturg": z_sturg,
            "q_gilbert": q_gilbert,
            "q_port_west": q_port_west,
            "q_mult": q_mult,
        }

    open_m, open_s = run_arm(True)
    blocked_m, blocked_s = run_arm(False)
    em = open_s["eval_m"]

    diff_summary = {
        "blocked_gate_zero_every_step_verified": blocked_m["dairy_creek_gate_max_abs_all_steps_m3_s"] == 0.0,
        "dairy_creek_peak_change_m3_s": round(blocked_m["dairy_creek_gate_eval_peak_abs_m3_s"] - open_m["dairy_creek_gate_eval_peak_abs_m3_s"], 3),
        "sturgeon_lake_crest_blocked_minus_open_m": round(blocked_m["sturgeon_lake_crest_m_navd88"] - open_m["sturgeon_lake_crest_m_navd88"], 4),
        "sturgeon_lake_max_hourly_diff_m": round(float(np.max(np.abs(blocked_s["z_sturg"][em] - open_s["z_sturg"][em]))), 4),
        "sturgeon_lake_rms_diff_m": round(float(np.sqrt(np.mean((blocked_s["z_sturg"][em] - open_s["z_sturg"][em]) ** 2))), 4),
        "gilbert_river_peak_blocked_minus_open_m3_s": round(blocked_m["gilbert_river_eval_peak_abs_m3_s"] - open_m["gilbert_river_eval_peak_abs_m3_s"], 3),
        "gilbert_river_rms_diff_m3_s": round(float(np.sqrt(np.mean((blocked_s["q_gilbert"][em] - open_s["q_gilbert"][em]) ** 2))), 3),
        "multnomah_peak_blocked_minus_open_m3_s": round(blocked_m["multnomah_channel_peak_m3_s"] - open_m["multnomah_channel_peak_m3_s"], 2),
        "port_westward_peak_blocked_minus_open_m3_s": round(blocked_m["port_westward_mod_peak_m3_s"] - open_m["port_westward_mod_peak_m3_s"], 2),
        "port_westward_rms_diff_m3_s": round(float(np.sqrt(np.mean((blocked_s["q_port_west"][em] - open_s["q_port_west"][em]) ** 2))), 2),
    }

    return {
        "experiment": "C99A_Feb1996_Dairy_Creek_True_Gate_Configuration_Comparison",
        "window_utc": f"{d0}..{d1}",
        "observed_peaks": {
            "port_westward_14246900_m3_s": pw_peak_obs,
            "vancouver_14144700_m_navd88": vanc_peak_obs_m,
            "portland_14211720_m_navd88": pdx_peak_obs_m,
        },
        "arm_open_pre_sedimentation": open_m,
        "arm_blocked_closed_windows_config": blocked_m,
        "sensitivity_blocked_minus_open": diff_summary,
        "elapsed_s": round(time.perf_counter() - t_wall0, 2),
    }


def main() -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    res = run_feb1996_pair()
    out_p = EVIDENCE_DIR / "c99a_dairy_creek_feb1996_true_closure.json"
    out_p.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
