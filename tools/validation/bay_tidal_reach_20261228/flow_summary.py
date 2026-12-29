import json

import numpy as np

from replay_tide import CASES, HERE, save


def summarize_flow():
    src = [json.loads((HERE / (c + "-drag.json")).read_text()) for c in CASES]
    out = {}
    for ch in ("106", "144", "310", "430"):
        result = out[ch] = {}
        for h in ("five", "full"):
            items = [s[ch][h] for s in src]
            result[h] = r = {
                "better": sum(x["won"] for x in items),
                "safe": sum(x["safe"] for x in items),
                "active": sum(x["estimate"]["applied"] for x in items),
                "hold": sum(x["hold"] is not None for x in items),
                "before": float(np.mean([x["before"]["error"]["rmse"] for x in items])),
                "after": float(np.mean([x["after"]["error"]["rmse"] for x in items])),
                "worst": max(x["ratios"]["rmse"] - 1 for x in items),
                "holdwins": sum(
                    x["after"]["error"]["rmse"] < x["hold"]["rmse"]
                    for x in items
                    if x["hold"]
                ),
                "movement": max(x["move"] for x in items),
            }
            print(
                ch,
                h,
                r["better"],
                r["safe"],
                r["active"],
                round(r["before"], 2),
                round(r["after"], 2),
                round(r["worst"] * 100, 2),
                r["holdwins"],
                round(r["movement"], 3),
            )
        result["eligible"] = all(
            result[k]["better"] > 3 and result[k]["safe"] == 6 for k in ("five", "full")
        )
    save("flow-effects.json", out)


if __name__ == "__main__":
    summarize_flow()
