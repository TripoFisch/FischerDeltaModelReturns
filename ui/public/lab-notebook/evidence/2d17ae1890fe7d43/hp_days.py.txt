"""Post-score audit. A measured date may support many separate forecasts."""

from collections import defaultdict
from datetime import UTC, datetime

import numpy as np

from hp_lock import complete
from hp_measures import quartiles
from hp_sources import DAY, save, source


def unique(y):
    f, _, obs, a = source(y)
    t = np.asarray(a["issues"])
    out = {}
    for j, cut in ((8, 17.5), (7, 20.5)):
        tag = "FRA" if j == 8 else "GRL"
        records = defaultdict(list)
        high = quartiles(j)[1] if j == 7 else None
        valid = np.isfinite(obs["temp"][:, j]) & np.isfinite(f["t_branch_blend"][:, j])
        if j == 7:
            valid &= np.isfinite(obs["flow"][:, 3])
            for q in ("mean", "hold", "prior"):
                valid &= np.isfinite(f["flow_" + q][:, 3])
        for i, d in np.argwhere(valid):
            ti = t[i] + (d + 1) * DAY
            temp = obs["temp"][i, j, d]
            actual = bool(temp > cut)
            clean = bool(obs["clean"][i, j, d])
            far = bool(temp > cut + 0.3)
            pred = bool(f["t_branch_blend"][i, j, d] > cut)
            if j == 7:
                actual &= bool(obs["flow"][i, 3, d] > high)
                clean &= bool(obs["clean_flow"][i, 3, d])
                far &= bool(obs["flow"][i, 3, d] > 1.05 * high)
                pred &= bool(f["flow_prior"][i, 3, d] > high)
            stamp = (temp, obs["flow"][i, 3, d] if j == 7 else None, actual, clean, far)
            if records[ti]:
                assert records[ti][0][0] == stamp
            records[ti].append((stamp, int(d + 1), pred))
        detail = []
        false = 0
        consecutive = best = 0
        earlier = None
        for ti, rows in sorted(records.items()):
            rows.sort(key=lambda r: r[1])
            _, _, hit, clean, far = rows[0][0]
            votes = [lead for _, lead, alert in rows if alert]
            if not hit:
                false += int(bool(votes))
                continue
            consecutive = consecutive + 1 if earlier == ti - DAY else 1
            earlier = ti
            best = max(best, consecutive)
            detail.append(
                {
                    "end_utc": datetime.fromtimestamp(int(ti), UTC).isoformat(),
                    "nearest": rows[0][1],
                    "earliest": rows[-1][1],
                    "issues": len(rows),
                    "hit_leads": votes,
                    "clean": clean,
                    "far": far,
                }
            )
        out[tag] = {
            "observed_days_with_support": len(records),
            "target_days": len(detail),
            "pairs": sum(r["issues"] for r in detail),
            "pair_hits": sum(len(r["hit_leads"]) for r in detail),
            "dates_ever_hit": sum(bool(r["hit_leads"]) for r in detail),
            "near_hits": sum(r["nearest"] in r["hit_leads"] for r in detail),
            "early_hits": sum(r["earliest"] in r["hit_leads"] for r in detail),
            "clean_far": sum(r["clean"] and r["far"] for r in detail),
            "clean_far_missed": sum(
                r["clean"] and r["far"] and not r["hit_leads"] for r in detail
            ),
            "any_false_date": false,
            "longest_spell_days": best,
            "dates": detail,
        }
    return out


if __name__ == "__main__":
    complete()
    z = {str(y): unique(y) for y in (2024, 2026)}
    save("distinct", z)
    for year, x in z.items():
        for k, row in x.items():
            print(year, k, {label: v for label, v in row.items() if label != "dates"})
