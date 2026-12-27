"""Choose nonoverlapping midnight starts solely from measurement and input coverage."""

from collections import Counter
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

from season_cases import HERE, LEADS, LINKS, anchor, bulletins, checked, instant, read, save, travel, utc

DAY = travel.DAY
CANDIDATES = range(instant("2026-06-01T00:00Z"), instant("2026-11-17T00:00Z"), DAY)


def schedule(info, drivers):
    spans = []
    for key, ref in info["receipts"].items():
        if key.startswith("hml"):
            query = parse_qs(urlsplit(ref["url"]).query)
            spans.append((instant(query["sts"][0]), instant(query["ets"][0])))
    values = {t: (q, stamp) for t, q, stamp in info["gauge"]["hours"]}
    attempted, kept = [], []
    causes = Counter()
    for start in CANDIDATES:
        lost = []
        covered = any(a <= start-DAY and start < b for a, b in spans)
        if not covered:
            lost.append("bulletin request gap")
        h = [int(start+i in values) for i in LEADS]
        per_day = [sum(h[j:j+4]) for j in range(0, len(h), 4)]
        if sum(h) < 51 or min(per_day) < 2 or per_day[-1] < 3:
            lost.append("measured targets")
        anchors = {str(lag): anchor(values, start, lag) for lag in (2, 6)}
        if not all(anchors.values()):
            lost.append("last version")
        clocks = {}
        if covered:
            for lid in LINKS:
                for age in (1, 6):
                    result = travel.select(drivers, lid, start, age)
                    clocks[f"{lid}-{age}"] = result[0] if result else None
                    if not result:
                        lost.append(f"{lid}-{age}")
        valid = not lost
        if valid and kept and start-kept[-1] < 14*DAY:
            lost.append("overlap")
        if not lost:
            kept.append(start)
        attempted.append(dict(origin=start, date=utc(start)[:10], per_day=per_day, covered=covered,
                              anchors=anchors, issues=clocks, valid=valid, excluded=lost))
        causes.update(lost)
    first = sum(t < instant("2026-09-01T00:00Z") for t in kept)
    counts = [first, len(kept)-first]
    return dict(checked=attempted, causes=dict(causes), selected=kept, counts=counts,
                supported=len(kept) >= 8 and min(counts) >= 3)


if __name__ == "__main__":
    info = read(HERE/"support.json")
    out = HERE/"windows.json"
    if len(sys.argv) == 2:
        folder = Path(sys.argv[1])
        assert checked(folder, "fetch.jsonl") == info["receipts"]
        forecasts = bulletins(folder, info["receipts"], CANDIDATES)
        save(out, dict(issued=forecasts, screen=schedule(info, forecasts)))
    result = read(out)
    screen = schedule(info, result["issued"])
    assert screen == result["screen"]
    print(len(result["issued"]), screen["counts"], screen["causes"], screen["supported"])
    for mode in ("covered", "valid"):
        rows = [r for r in screen["checked"] if r[mode]]
        print(mode, len(rows), sum(sum(x["per_day"]) == 56 for x in rows))
    print([(r["date"], sum(r["per_day"])) for r in screen["checked"] if not r["excluded"]])
