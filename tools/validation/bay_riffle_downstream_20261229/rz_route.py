"""Carry one change in two physically separate branches without refitting."""

from unittest.mock import patch

import az_model
import numpy as np
from az_layout import same_copy
from bl_path import start_data
from bl_source import calendar
from cp_fit import ref
from forcing_source import DAY, normal
from of_models import route
from rc_kernel import convolve
from rr_energy import exposed
from rx_schedule import alternatives

from rz_flux import inlet


def inputs(y, mode):
    with patch.object(az_model, "subset", same_copy):
        fields, _, models, truth, valid, dates = calendar(y, "later", mode)
    take = slice(2, 98)
    f = {k: v[take] for k, v in fields.items()}
    base = {k: v[take] for k, v in models.items()}
    np.testing.assert_array_equal(base["base"][:, 5:8], f["branch"])
    np.testing.assert_array_equal(
        f["issue"][:, None] + DAY * np.arange(1, 15), dates[take]
    )
    return f, base, truth[take], valid[take], dates[take]


def branch(f, strict):
    (_src, _sink, q), share, ok = start_data(f, strict)
    low = f["TFB20"] + f["ORF20"]
    ok &= ((low > 0) & (f["TFB20"] >= 0) & (f["ORF20"] >= 0))[:, None]
    x = np.where(low > 0, low, 1.0)
    g = 1 - exposed(x)
    return q, share, ok, g, f["ORF20"] / x


def additions(y, f, mode):
    h = np.stack([f["FRA"], f["ORF25"], f["TFB20"], f["ORF20"]], axis=-1)
    patterns = alternatives(y, {"history": h[:, None, :], "start": f["issue"]})
    selected = {
        "three": patterns["bounded_early_3"],
        "seven": patterns["bounded_early_7"],
        "step": patterns["step"],
        "target": patterns["target"],
    }
    paths = {}
    totals = {}
    for strict in (False, True):
        q, share, ok, keep, ratio = branch(f, strict)
        totals["strict" if strict else "main"] = {
            "launches": ok[:, 0].sum(),
            "support": ok.sum(),
        }

        def bound(a, valid=ok):
            return np.where(valid, a, 0.0)

        for key, inflow in selected.items():
            if strict and key != "three":
                continue
            change = np.where(ok, inflow, 0.0)
            main = (keep * (1 - share))[:, None] * change
            prefix = "strict_" if strict else ""
            paths[prefix + key] = main
            for model in ("one", "two"):
                delayed = bound(share[:, None] * convolve(inlet(q, model), change))
                paths[prefix + key + "_" + model] = main + delayed
                if strict:
                    continue
                paths[key + "_stored_" + model] = delayed
                if key == "three" and model == "two":
                    for suffix, vol in (("small", 0.8), ("large", 1.2)):
                        paths[suffix] = main + bound(
                            share[:, None] * convolve(inlet(q / vol, model), change)
                        )
            if strict:
                continue
            paths[key + "_fraction"] = bound(main * ratio[:, None])
            paths[key + "_reverse"] = -main
    before = f["branch"][:, 0] - f["FTA"][:, None]
    t = f["issue"]
    basis = normal(t[:, None] + DAY * np.arange(1, 15)) - normal(t[:, None])
    smooth = basis @ np.asarray(ref(mode)["annual"])[5]
    for k in ("three", "three_two", "seven_two", "target_two"):
        v = paths[k]
        for suffix, pred in (("past", before), ("annual", smooth)):
            residual = np.maximum(0, v - np.maximum(0, pred)) + np.minimum(
                0, v - np.minimum(0, pred)
            )
            paths[k + "_" + suffix] = np.where(np.isfinite(residual), residual, 0.0)
        paths[k + "_cold"] = np.minimum(0, paths[k + "_past"])
    for v in paths.values():
        assert np.isfinite(v).all()
    return paths, totals


def build(y, mode):
    fields, pred, truth, valid, dates = inputs(y, mode)
    paths, totals = additions(y, fields, mode)
    changes = {}
    for k, v in paths.items():
        z = pred["base"].copy()
        z[:, 5:8] = route(fields, v, "half")
        np.testing.assert_array_equal(np.isfinite(z), np.isfinite(pred["base"]))
        pred[k] = z
        changes[k] = {
            "changed": (abs(v) > 1e-9).sum(),
            "maximum": abs(v).max(),
            "average": v.mean(),
        }
    totals["deltas"] = changes
    if mode == "main":
        empty = fields | {"TAB272": fields["TAB272"] * 0.0}
        fallback, _ = additions(y, empty, mode)
        for path in fallback.values():
            np.testing.assert_array_equal(path, 0.0)
    return pred, truth, valid, dates, totals
