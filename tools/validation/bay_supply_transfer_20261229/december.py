"""Challenge fixed donor choices on a different set of short December starts."""
from collections import Counter, defaultdict
from math import fsum, sqrt
from statistics import median, mean
import sys

from supply import HERE, VAL, fetch, save, digest, STAMP


ROOT = VAL / "scorecard_20261225"
sys.path.insert(0, str(ROOT / "thirtyfirst"))
import audit


PSU = {"FFFC1", "RYEC1"}
METHODS = ("neighbors", "persistence", "through")
MOTION = sys.argv[1:] == ["motion"]
PREFIX = "motion" if MOTION else "december"
if MOTION:
    METHODS = ("excursion", "travel", "confirmation")
LONG = ("first", "late", "gap", "evening")
FULL = "6-119"


def reading_score(rows, unique, applied):
    repeats = Counter(r["reading"] for r in rows)
    weight = [1 / repeats[r["reading"]] if unique else 1 for r in rows]
    den = fsum(weight)
    assert abs(den - (len(repeats) if unique else len(rows))) < 1e-8
    control = [float(r["promoted"]) for r in rows]
    meter = [float(r["observed"]) for r in rows]
    def score(sequence):
        return sqrt(fsum(w*(p-y)**2 for w,p,y in zip(weight,sequence,meter,strict=True))/den)
    paired = dict(n=len(rows), distinct=len(repeats), issues=len(set(r["issue"] for r in rows)),
                  prior=score(control), dsm2=score([float(r["dsm2"]) for r in rows]),
                  last=score([float(r["last"]) for r in rows]) if all(r["last"] for r in rows) else None)
    for method, value in applied.items():
        paired[method] = score([max(0., p-value) for p in control])
    return paired


def compare(rows, method):
    shifts = [r for r in rows if r["adjusted"][method] != 0]
    scores = {}
    if not rows:
        return {"sites":0}
    for key in ("prior", method):
        values = [v[key] for v in rows]
        scores[key] = dict(mean=mean(values), median=median(values),
                           dsm2=sum(v[key] < v["dsm2"] for v in rows),
                           last=sum(v["last"] is not None and v[key]<v["last"] for v in rows))
    return dict(sites=len(rows), last=sum(v["last"] is not None for v in rows),
                adjusted=len(shifts), gains=sum(v[method]<v["prior"] for v in shifts),
                veto=sum(v[method]>1.05*v["prior"] for v in shifts), **scores)


def challenge():
    p = {k: HERE / (k + "-frozen.json") for k in METHODS}
    frozen = {k:fetch(v) for k,v in p.items()}
    for k, trial in frozen.items():
        assert trial["method"] == k
        assert trial["windows"]["december"]["past"] == ["nov02","nov19"]
        assert all(t + 86400 <= STAMP["december"]
                   for t in trial["windows"]["december"]["stamps"].values())
        assert trial["channels"] == frozen[METHODS[0]]["channels"]
    channels = frozen[METHODS[0]]["channels"]
    shifts = {s: {k:f["windows"]["december"]["adjustments"][s]["shift"]
                  for k,f in frozen.items()} for s in channels}
    # Neither group support nor the December observations select the November offsets.
    groups = audit.read()
    sources = {str(q.relative_to(VAL)):digest(q) for folder in ("thirtieth","thirtyfirst")
               for name in ("matched.csv.gz","inventory.json") for q in [ROOT/folder/name]}
    out = dict(raw=sources, sealed={k:digest(v) for k,v in p.items()}, shifts=shifts)
    entries = [r for group in groups.values() for r in group]
    assert len(entries) == 78448
    clocks = {k:[int(r[k]) for r in entries] for k in ("reading","issue","published")}
    out["ranges"] = {k:(min(ts),max(ts)) for k,ts in clocks.items()}
    assert min(min(v) for v in clocks.values()) >= STAMP["december"]
    assert {r["station"] for r in entries} >= PSU
    channels_seen = defaultdict(set)
    for r in entries:
        channels_seen[r["station"]].add(int(r["channel"]))
    out["channel"] = {s: sorted(v) for s,v in channels_seen.items()}
    watch = {s for s,v in channels_seen.items() if s not in PSU and v == {channels.get(s)}}
    unmapped = set(channels_seen)-watch-PSU
    out.update(matched=sorted(watch),unmapped=sorted(unmapped),psu=sorted(PSU))
    trial = {s: shifts[s] if s in watch else dict.fromkeys(METHODS,0.) for s in channels_seen}
    clips = {k:Counter(r["station"] for r in entries if float(r["promoted"]) < trial[r["station"]][k])
             for k in METHODS}
    out["negative"] = clips
    assessments = {}
    detail = []
    lost = {k:[] for k in METHODS}
    short = []
    decisions = {k:dict(no_negative=not clips[k], improved=True, no_loss=True, transfer=False,
                        competitor=True) for k in METHODS}
    for g, records in groups.items():
        for clock in ("lead", "elapsed"):
            for a,b in audit.BANDS:
                band = str(a)+"-"+str(b-1)
                group = defaultdict(list)
                for r in records:
                    if a <= float(r[clock]) < b:
                        group[r["station"]].append(r)
                eligible = []
                for s in channels_seen:
                    obs = group[s]
                    issues = {r["issue"] for r in obs}
                    if len(obs) >= 24 and len(issues)>=2:
                        eligible.append(s)
                    else:
                        short.append([g,clock,band,s,len(obs),len(issues)])
                for measure in ("rows", "unique"):
                    code = "/".join([g,clock,measure,band])
                    scores = []
                    for s in eligible:
                        values = reading_score(group[s], measure=="unique", trial[s])
                        item = dict(panel=code, site=s, adjusted=trial[s], **values)
                        scores.append(item)
                        detail.append(item)
                        for k in METHODS:
                            if item[k] > 1.05*item["prior"]:
                                lost[k].append(dict(panel=code, site=s, prior=item["prior"],
                                                    trial=item[k], ratio=item[k]/item["prior"]))
                    parts = dict(ec=set(channels_seen)-PSU, matched=watch, outside=unmapped, psu=PSU)
                    ass = assessments[code] = {}
                    for label, names in parts.items():
                        selected = [r for r in scores if r["site"] in names]
                        ass[label] = {k:compare(selected,k) for k in METHODS}
                    for k in METHODS:
                        ec = ass["ec"][k]
                        if g in LONG and band == FULL:
                            assert ec["sites"] > 0
                            z = decisions[k]
                            z["transfer"] |= ec["adjusted"]>0
                            z["improved"] &= all(ec[k][x] < ec["prior"][x] for x in ("mean","median"))
                            z["competitor"] &= all(ec[k][x] >= ec["prior"][x] for x in ("last","dsm2"))
                    if g in LONG and measure=="rows" and clock=="lead" and band == FULL:
                        print(g, "sites",ec["sites"], "last",ec["last"],
                              *[(j,round(v["mean"],3),v["dsm2"],v["last"])
                                for j,v in [("prior",ec["prior"])] + [(k,ass["ec"][k][k]) for k in METHODS]])
    for k in METHODS:
        lost[k].sort(key=lambda r:-r["ratio"])
        decisions[k]["no_loss"] = not lost[k]
        decisions[k]["pass_all"] = all(decisions[k].values())
        print(k, decisions[k], "regressions", len(lost[k]), lost[k][:1])
    print("negative",clips,"ranges",out["ranges"],"not mapped",sorted(unmapped),"n sites",len(watch))
    save(PREFIX+"-input",out)
    save(PREFIX+"-report",dict(decision=decisions, losses=lost, tables=assessments))
    save(PREFIX+"-stations",dict(scores=detail,short_columns=["start","clock","lead","site","n","issues"],short=short))


if __name__ == "__main__":
    challenge()
