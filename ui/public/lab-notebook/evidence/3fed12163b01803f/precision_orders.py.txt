"""Magnitude, timing and reporting precision on the same daily changes."""

import numpy as np

from issued_orders import OPEN
from orders_source import read, save
from score_orders import collect, fields
from seal_orders import check
from state_orders import metrics


def arrivals(actual, guess, threshold):
    valid = np.isfinite(actual) & np.isfinite(guess)
    measured = (actual >= threshold) & valid
    warned = (guess >= threshold) & valid
    lead = []
    for a, b in zip(measured, warned, strict=True):
        if a.any() and b.any():
            lead.append(int(np.argmax(b) - np.argmax(a)))
    return {
        "hits": int((warned & measured).sum()),
        "misses": int((measured & ~warned).sum()),
        "false_alarms": int((warned & ~measured).sum()),
        "first_arrival_days": lead,
    }


def run(groups):
    fit = read("fit")
    q = collect(groups, fit, read("choices")["anticipation"]["method"])
    obs, paths = fields(q, "KWK20")
    x = np.array([v["x"]["latest"]["KWK20"] for v in q.values()])[:, None]

    def changes(values):
        return np.diff(np.hstack((x, values)), axis=1)

    actual = changes(obs)
    out = {}
    for name, p in paths.items():
        guess = changes(p)
        record = {}
        for segment, j in (("all", 0), ("interior", 1)):
            a, b = actual[:, j:], guess[:, j:]
            ok = np.isfinite(a) & np.isfinite(b)
            details = {"daily_errors": metrics(b - a)}
            for key, sign, th in (
                ("rise", 1, fit["rise_p99"]),
                ("fall", -1, fit["drop_p99"]),
            ):
                cases = {
                    "exact": th,
                    "four_decimals": round(th, 4),
                    "whole": round(th),
                    "low": 0.95 * th,
                    "high": 1.05 * th,
                }
                result = {k: arrivals(sign * a, sign * b, u) for k, u in cases.items()}
                for k, f in (("gauge_low", 0.95), ("gauge_high", 1.05)):
                    result[k] = arrivals(sign * a * f, sign * b, th)
                details[key] = result
                details["steady_" + key] = int(
                    (ok & (abs(a) < th) & (abs(b) < th)).sum()
                )
            record[segment] = details
        out[name] = record
    for n in ("hold", "draw7", "risk_blend", "balance_advance"):
        v = out[n]["all"]
        print(
            n,
            round(v["daily_errors"]["rmse"], 2),
            [
                (k, r["hits"], r["misses"], r["false_alarms"])
                for k, r in v["rise"].items()
            ][:5],
        )
    return out


if __name__ == "__main__":
    check()
    for label, groups in (("development", OPEN), ("challenge", ("new",))):
        save("precision-" + label, run(groups))
