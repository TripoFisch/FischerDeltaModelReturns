"""Regional volume agreement, signed transport and two kinds of bank support."""

import numpy as np
from acquire import ensure
from audit import save
from corridor_flux import bundle, setup, simpson
from corridor_inputs import depth_groups, parser
from marsh_check import storage


def rms(x):
    return float(np.sqrt(np.mean(x * x)))


def rate(mismatch, area):
    return float(3600 * np.sqrt(np.sum(mismatch * mismatch / area) / len(mismatch) / np.sum(area)))


def summary(env, q):
    volume = {k: simpson(v) + q.source for k, v in q.net.items()}
    volume["issued_own_level"] = simpson(q.net["issued"]) + q.native
    volume["level_only"] = q.source
    out = {}

    def score(use):
        if not np.any(use):
            return None
        return {k: rate(m[:, use], env.area[use]) for k, m in volume.items()}

    def comparison(mask):
        before = volume["issued"][:, mask]
        after = volume["bounded"][:, mask]
        delta = np.sum(after**2 - before**2, axis=0)
        return {
            "cells_better": int(np.sum(delta < 0)),
            "cells_worse": int(np.sum(delta > 0)),
            "water_m3_s": {
                k: {
                    "net_rms": rms(value[:, mask].sum(1)),
                    "net_mean": float(value[:, mask].sum(1).mean()),
                    "cell_rms": rms(value[:, mask]),
                }
                for k, value in volume.items()
                if k in ("issued", "bounded", "closed")
            },
        }

    groups = depth_groups(env.kept)
    alternative = depth_groups(env.raw_bed)
    for name, selected in env.masks.items():
        loss = {}
        for group, mask in groups.items():
            m = mask & selected
            using = selected & alternative[group]
            loss[group] = {
                "cells": int(m.sum()),
                "supported": int((m & env.valid).sum()),
                "km2": float(env.area[m].sum() / 1e6),
                "offshore_km2": float(np.sum(env.o.area[m] - env.area[m]) / 1e6),
                "complete": score(m & env.valid),
                "clipped": score(m),
                "partial": score(m & ~env.valid),
                "source_bed": score(using),
                "source_cells": int(using.sum()),
                "comparison": comparison(m) if np.any(m) else None,
            }
        out[name] = loss
    return out


def interior(env, q):
    o = env.o
    records = {}
    for region, site in env.masks.items():
        inner = (abs(o.B).T @ site.astype(float) == 2) & env.s.covered
        if not np.any(inner):
            continue
        direct = q.flux["direct"][::2, inner]
        area = q.area[::2, inner]
        ensure(np.min(area) > 0, "unsupported wet interior")
        out = {}
        for key, values in q.flux.items():
            value = values[::2, inner]
            change = (value - direct) / area
            opposite = (
                (value * direct < 0) & (abs(value) > 0.10 * area) & (abs(direct) > 0.10 * area)
            )
            out[key] = {
                "discharge_rms_m3_s": rms(value - direct),
                "velocity_rms_m_s": rms(change),
                "velocity_area_rms_m_s": float(np.sqrt(np.average(change**2, weights=area))),
                "active_reversals": int(opposite.sum()),
                "large_changes": int(np.sum(abs(change) > 0.1 + 0.1 * abs(direct) / area)),
                "abs_discharge_m3_s": float(np.mean(abs(value).sum(1))),
            }
        records[region] = {"pairs": int(direct.size), "metrics": out}
    return records


def wall_stats(values, selected):
    if not np.any(selected):
        return None
    out = {}
    for key, raw in values.items():
        part = raw[:, selected]
        signed = simpson(part)
        gross = simpson(abs(part))
        out[key] = {
            "net_m3_s": float(signed.sum(1).mean()),
            "net_rms_m3_s": rms(signed.sum(1)),
            "gross_m3_s": float(gross.sum(1).mean()),
            "out_m3_s": float((gross + signed).sum(1).mean() / 2),
            "edge_rms_m3_s": rms(signed),
            "signed_volume_m3": float(signed.sum() * 3600),
        }
    return out


def banks(env, q):
    roles = q.roles
    wall = roles.wall
    b = q.bank
    wet = env.shore.bank[b.sector]
    length = env.o.L * env.s.coverage
    normals = {k: v * roles.out for k, v in q.flux.items()}
    result = {}
    for key, site in env.masks.items():
        use = wall.copy()
        use[wall] &= site[roles.owner[wall]]
        active = use & (length > 0)
        actual = wet & site[b.parent]
        by_type = {}
        for kind in sorted(set(roles.tag[active])):
            take = active & (roles.tag == kind)
            by_type[kind] = {
                "coverage_m": float(length[take].sum()),
                "diagnostic": wall_stats(
                    {k: normals[k] for k in ("issued", "bounded", "closed")}, take
                ),
            }
        result[key] = {
            "edges": int(use.sum()),
            "supported": int(active.sum()),
            "retained_m": float(env.o.L[use].sum()),
            "usable_m": float(length[use].sum()),
            "published": wall_stats(normals, active),
            "types": by_type,
            "original_segments": int(actual.sum()),
            "original_m": float(b.length[actual].sum()),
            "coincident_m": float(b.length[actual & b.on_edge].sum()),
            "original": wall_stats(q.side, actual),
        }
    return result


def study(env, q):
    return {
        "audit": {
            "cells": len(env.o.area),
            "degree_one": int(np.sum(env.o.degree == 1)),
            "publication_walls": int(q.roles.wall.sum()),
            "untyped": int(np.sum(q.roles.tag == "unknown")),
            "frames": len(env.cases),
            "intervals": len(q.source),
        },
        "water": summary(env, q),
        "interior": interior(env, q),
        "bank": banks(env, q),
        "storage": storage(env, q),
    }


if __name__ == "__main__":
    a = parser().parse_args()
    env = setup(a)
    save(a.out, study(env, bundle(env)))
