"""Summarize the unmodified comparator and the flagged historical contributions only."""

import hashlib
import json

from audit41 import against, line, raw, table


def main():
    for path in ("pulse", "pulse-label"):
        for item in raw(path + ".sha256").decode().splitlines():
            digest, name = item.split()
            assert digest == hashlib.sha256(raw(name)).hexdigest()
    cases = json.loads(raw("inputs.json"))["cases"]
    events = json.loads(raw("pulse.json"))
    tested = json.loads(raw("pulse-check.json"))
    marked = {(c, d, s, b): v for c, d, s, b, *v in tested["rows"]}
    order = tested["order"]
    print("Event controls", *order)
    for cut in ("actual", "week"):
        sample = {k: v for k, v in events.items() if k.endswith("-" + cut)}
        print(
            "flags",
            cut,
            sum(x["sites"] for x in sample.values()),
            sum(len(x["counts"]) for x in sample.values()),
            sum(sum(x["counts"].values()) for x in sample.values()),
        )
        peaks = sorted(
            ((p["max"][0], k, p) for k, x in sample.items() for p in x["peaks"]),
            key=lambda p: p[0],
            reverse=True,
        )
        for score, key, p in peaks[:10]:
            print(
                "peak",
                key,
                p["site"],
                p["pair_open"],
                p["pair_end"],
                p["support"],
                p["pulse_near"],
                p["swing_over_typical"],
                *p["max"],
            )
        print(
            "largest",
            cut,
            *[max(p["max"][i] for score, key, p in peaks) for i in range(5)],
        )
    origin = {(r["case"], r["station"], r["band"]): r for r in table("scores")}
    rows = table("gaps")
    extra = ["mix_" + k for k in order]
    touched = 0
    for r in rows:
        key = r["case"], r["cut"], r["station"], r["band"]
        correction = marked.get(key)
        if correction:
            touched += 1
        for i, prefix in enumerate(("", "mix_")):
            if not r[prefix + "joined"]:
                continue
            old = float(r[prefix + "joined"])
            result = (
                correction[i]
                if correction
                else [old, old, old, old, float(r[prefix + "tri"])]
            )
            assert abs(result[0] - old) < 1e-5
            r.update({prefix + k: v for k, v in zip(order, result, strict=True)})
        if r["mix_joined"]:
            og = origin[key[0], key[2], key[3]]
            r.update(qual=og["qual"], core=og["core"])
    assert len(marked) == touched
    for cut in ("actual", "week"):
        for group in ("early", "calendar", "recent"):
            for band in ("five", "whole" if cut == "actual" else "week"):
                q = [
                    r
                    for r in rows
                    if r["cut"] == cut
                    and cases[r["case"]]["group"] == group
                    and r["band"] == band
                ]
                label = [cut, group, band]
                line(["pulse", *label], q, order)
                line(["port", *label], [r for r in q if r["station"] == "PCT"], order)
                against(label, q, order[1:], "joined")
                if group == "recent" and cut == "actual":
                    line(["mix", *label], q, extra)
                    for sub in ("seven", "core"):
                        qual = [
                            r
                            for r in q
                            if r["qual"] and (sub == "seven" or r["core"] == "1")
                        ]
                        line(["QUAL", sub, band], qual, ["qual", *extra])
                        against([sub, band], qual, extra, "qual")


if __name__ == "__main__":
    main()
