"""Sign persistence across disjoint intervals and movement on individual forecasts."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import sqrt
from statistics import mean
import json

from december import audit, PSU
from supply import STAMP, RAW, HERE, digest, save, fetch


TAGS = ("neighbors", "persistence", "through", "excursion", "travel", "confirmation")
CUTS = {"intervening": STAMP["nov19"] + 360 * 3600, "embargo": STAMP["nov19"] + 672 * 3600}


def decide(error, offset):
    if not offset:
        return "unchanged"
    if not error:
        return "initially_exact"
    if error*offset < 0:
        return "wrong_direction"
    new = error-offset
    if abs(new)==abs(error):
        return "tie"
    if new*error<0:
        return "harmful_crossing" if abs(new)>abs(error) else "useful_crossing"
    return "same_side_gain" if new else "exact"


def changes(c):
    harm = c["wrong_direction"] + c["harmful_crossing"] + c["initially_exact"]
    gain = c["same_side_gain"] + c["useful_crossing"] + c["exact"]
    changed = sum(c.values())-c["unchanged"]
    assert changed == gain+harm+c["tie"]
    return dict(changed=changed, gain=gain, harm=harm, counts=dict(c))


def direction(before, after):
    if before is None or after is None:
        return "missing"
    if before==0 or after==0:
        return "zero"
    return "same" if before*after>0 else "reversed"


def vertices(groups, cutoff, watch, last):
    # No concentration or mismatch is inspected to select a branch.
    pool = defaultdict(list)
    raw = Counter()
    for rows in groups.values():
        for r in rows:
            code = r["station"]
            if code not in watch:
                continue
            if min(int(r[k]) for k in ("issue","published")) < cutoff:
                continue
            dt = int(r["reading"])
            assert dt>int(r["published"]) and 6<=int(r["lead"])<=119
            pool[code,dt].append(r)
            raw[code] += 1
    chosen = defaultdict(list)
    conflicts = Counter()
    mapping = []
    for (s,t), observations in sorted(pool.items()):
        def key(item):
            d = -1 if last else 1
            return d*int(item["published"]),d*int(item["issue"]),item["start"]
        best = min(observations,key=key)
        chosen[s].append(best)
        mapping.append([s,t,*[best[k] for k in ("issue","published","lead","start")]])
        if len(set(float(r["observed"]) for r in observations))>1:
            conflicts[s] += 1
    proof = dict(rows=sum(raw.values()), distinct=len(mapping), raw=raw,
                 distinct_time_value_changes=conflicts,
                 keys_sha256=sha256(json.dumps(mapping, separators=(",",":")).encode()).hexdigest())
    return chosen, proof


def measure(panel, obs, prior, trials, all_sites):
    detail = {}
    comparisons = {name: Counter() for name in ("old_to_new","old_to_late","new_to_late","all_three")}
    tallies = {k:dict(stations=Counter(), readings=Counter()) for k in TAGS}
    for s in sorted(all_sites):
        rows = obs[s]
        issues = {int(r["issue"]) for r in rows}
        n = len(rows)
        assert n==len({r["reading"] for r in rows})
        item = detail[s] = dict(n=n, issues=len(issues), eligible=n>=24 and len(issues)>=2)
        if not item["eligible"]:
            continue
        err = [float(r["promoted"])-float(r["observed"]) for r in rows]
        z = mean(err)
        old, new = [prior[c][s] for c in ("nov02","nov19")]
        present = old is not None and new is not None
        links = dict(old_to_new=direction(old,new), old_to_late=direction(old,z) if present else "missing",
                     new_to_late=direction(new,z))
        links["all_three"] = "same" if links["old_to_new"] == links["new_to_late"] == "same" else (
                              "missing" if not present else "reversal_or_zero")
        for k,v in links.items():
            comparisons[k][v]+=1
        item.update(bounds=[min(issues),max(issues)], earliest_reading=min(int(r["reading"]) for r in rows),
                    latest_reading=max(int(r["reading"]) for r in rows),
                    nov02=old,nov19=new,december=z,rms=sqrt(mean(x*x for x in err)),sign=links,methods={})
        for name in TAGS:
            delta = trials[name][s]["shift"]
            assert all(float(r["promoted"])>=delta for r in rows)
            station = decide(z,delta)
            counts = Counter(decide(e,delta) for e in err)
            tallies[name]["stations"][station]+=1
            tallies[name]["readings"].update(counts)
            if not delta:
                continue
            item["methods"][name] = dict(offset=delta, mean=z-delta, station=station,
                                         rms=sqrt(mean((e-delta)**2 for e in err)), reading=changes(counts))
    result = {name:{k:changes(v) for k,v in values.items()} for name,values in tallies.items()}
    signs = comparisons["old_to_late" if panel=="intervening" else "new_to_late"]
    valid = sum(signs.values())-signs["missing"]
    for score in result.values():
        reading = score["readings"]
        score["lead"] = (2*signs["same"]>valid and 2*reading["harm"]<reading["changed"])
    return dict(comparisons=comparisons, methods=result),detail


def main():
    bases = [HERE/(k+"-input.json") for k in ("december","motion")]
    paired = [fetch(v) for v in bases]
    watch = set(paired[0]["matched"])
    assert len(watch)==22 and not watch.intersection(PSU)
    assert watch==set(paired[1]["matched"])
    frozen = {}
    for k in TAGS:
        p = HERE / (k+"-frozen.json")
        assert digest(p) in [v["sealed"].get(k) for v in paired]
        frozen[k]=fetch(p)["windows"]["december"]["adjustments"]
    labels = fetch(HERE/"neighbors-frozen.json")["station"]
    scores = fetch(RAW)
    earlier={c:{labels[s]: r["prior"]["bias"] if r["eligible"] and r["n"]>=24 else None
                for s,r in scores[c]["whole"].items()} for c in ("nov02","nov19")}
    assert STAMP["nov02"]+336*3600 < STAMP["nov19"]
    groups = audit.read()
    out = dict(frozen={v.name:digest(v) for v in bases}, earlier=digest(RAW), panels={}, passes={})
    results = {}
    for panel,cutoff in CUTS.items():
        for order in ("latest","earliest"):
            key = panel+"/"+order
            obs,proof = vertices(groups,cutoff,watch,order=="latest")
            check,detail = measure(panel,obs,earlier,frozen,watch)
            out["panels"][key] = dict(cutoff=cutoff,selection=proof,**check)
            results[key]=detail
            print(key,proof["distinct"],dict(check["comparisons"]["old_to_late"]),
                  dict(check["comparisons"]["new_to_late"]),dict(check["comparisons"]["all_three"]),
                  check["methods"]["neighbors"]["readings"])
    for name in TAGS:
        out["passes"][name] = all(x["methods"][name]["lead"] for x in out["panels"].values())
    save("direction-report",out)
    save("direction-stations",results)
    print("lead",out["passes"])


if __name__ == "__main__":
    main()
