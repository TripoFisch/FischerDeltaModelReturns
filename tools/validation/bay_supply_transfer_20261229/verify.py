"""Run from the study folder with the prior public research archives available."""
from collections import Counter
from math import isclose, sqrt
from statistics import mean
import subprocess
import sys

from direction import TAGS, decide
from supply import HERE, VAL, HELD, digest, fetch, save, error, correction
from transit import transfer


def selftest():
    # The sign convention is forecast minus reading.
    e = [-3.,2.,9.]
    moments = dict(rmse=sqrt(mean(x*x for x in e)),bias=mean(e))
    for d in (0.,100.,-3.,3.):
        assert isclose(error(moments,d),sqrt(mean((x-d)**2 for x in e)))
    assert decide(3.,-2.) == "wrong_direction"
    assert decide(-2.,-3.) == "useful_crossing"
    assert decide(-2.,-5.) == "harmful_crossing"
    assert decide(4.,8.) == "tie"
    assert decide(4.,4.) == "exact"
    bias = lambda x: {"whole": {"bias":x}}
    signals = [bias(z) for z in (-2.,-3.,-10.,-4.)]
    assert correction("neighbors",signals)[0] == -2.
    assert correction("neighbors",signals[:-1]+[bias(1.)])[0] == 0.
    pair = [{"point":1., "span":0., "path_m":10.}, {"point":2., "span":25., "path_m":8.}]
    assert transfer("excursion", 3., pair)[0] == 0.
    assert transfer("confirmation", 3., pair)[0] == 1.
    assert transfer("confirmation", -3., pair)[0] == 0.


def run(*args):
    subprocess.run([sys.executable, "-B", *args], cwd=HERE, check=True,
                   stdout=subprocess.DEVNULL)


def reproduce():
    selftest()
    files = [method+"-"+suffix for method in TAGS for suffix in ("frozen", "pairs", "summary")]
    files.extend(group+"-"+suffix for group in ("december","motion") for suffix in ("input","report","stations"))
    files.extend(["through-paths","direction-stations","direction-report"])
    outputs = [HERE / (name+".json") for name in files]
    previous = {p.name:digest(p) for p in outputs if p.exists()}
    for k in TAGS:
        if k in ("neighbors","persistence","through"):
            run("supply.py","freeze",k)
        else:
            run("transit.py",k)
        run("supply.py",k)
    run("december.py")
    run("december.py","motion")
    run("direction.py")
    created = {p.name:digest(p) for p in outputs}
    assert all(created[k]==v for k,v in previous.items())
    dependencies = {}
    for method in TAGS:
        trial = fetch(HERE/(method+"-frozen.json"))
        dependencies.update(trial["hashes"])
        pairs = trial["pairs"]
        assert all(r["site"] != s and r["site"] not in HELD for s, row in pairs.items() for r in row)
        assert len(pairs) == 43
        for case, turn in trial["windows"].items():
            assert all(t+86400 <= turn["cutoff"] for t in turn["stamps"].values())
        rows = fetch(HERE/(method+"-pairs.json"))
        assert len([x for x in rows["regional"] if x["band"]=="whole"]) == 233
        assert len([x for x in rows["qual"] if x["band"]=="whole"]) == 21
    for group in ("december","motion"):
        dependencies.update(fetch(HERE/(group+"-input.json"))["raw"])
    for name in ["scorecard_20261225/thirtyfirst/audit.py"]:
        dependencies[name]=digest(VAL / name)
    for name, expected in dependencies.items():
        assert digest(VAL / name)==expected
    counts=Counter(v["routing"] for v in fetch(HERE/"through-paths.json").values())
    assert sum(counts.values())==43
    receipt = dict(python=sys.version.split()[0], inputs=dependencies, outputs=created, route_count=counts,
                   steps=[k for k in TAGS], verified=len(previous), scripts={
                       p.name:digest(p) for p in sorted(HERE.glob("*.py"))})
    save("verification",receipt)
    print("previous outputs reproduced",len(previous),"of",len(created),"inputs",len(dependencies), counts)


if __name__=="__main__":
    reproduce()
