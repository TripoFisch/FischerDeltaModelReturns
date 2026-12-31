"""Exercise real version handoffs, canal derivation, dependent fields and private ledger.

This is an offline calibration of the publishing path using the frozen fields.
There are no new observations in the disposable empty store and no activation.
"""
from pathlib import Path
import argparse
import json
import shutil
from unittest.mock import patch
import sqlite3
from time import perf_counter

from fdmr_runner import publish
from fdmr_runner.region import load_region
from fdmr_runner.native import stage
from fdmr_store import Store

from audit import epoch, read, require, save, sha


def publish_trial(region, source, where, report, check, currents):
    where.mkdir(mode=0o700)
    directory = where/"cycle"
    donor = where/"issuer"
    own = source/"versions/ours"
    alternative = read(own/"index.json")
    idx = read(source/"index.json")
    # Reconstruct the writer's in-memory state before the reader alias exists.
    idx["cycle"] = idx["now"]
    idx.pop("version")
    idx.pop("versions")
    net = next(e for e in alternative["reaches"] if e["id"]=="delta")
    shutil.copytree(own/"delta",donor/"delta")
    (donor/"geometry").mkdir()
    shutil.copyfile(own/"geometry/delta.json",donor/"geometry/delta.json")
    save(donor/"reach.json",net)
    if (own/"shadow.json").exists():
        shutil.copyfile(own/"shadow.json",donor/"shadow.json")
    shutil.copytree(source,directory,ignore=shutil.ignore_patterns("versions"))
    original = {str(p.relative_to(directory)):sha(p.read_bytes()) for p in directory.rglob("*") if p.is_file()}
    (where/"store").mkdir()
    store = Store(where/"store/fdmr.sqlite")
    ledger = where/"store/private.sqlite"
    problems = []
    start = perf_counter()
    options = {"version_currents": True} if currents else {}
    with patch("time.time", return_value=epoch(idx["created"])):
        publish.publish_versions(load_region(region),region,directory,idx,{"ours":[donor]},store,problems,ledger,**options)
    print("Elapsed",round(perf_counter()-start,2),"s",flush=True)
    require(not problems,str(problems)[:330])
    for key,old in original.items():
        require(sha((directory/key).read_bytes())==old,"default changed in place")
    idx["cycle"]=read(source/"index.json")["cycle"]
    save(directory/"index.json",idx)
    actual = read(directory/"versions/ours/index.json")
    require(actual["status"]=="ok",str(actual.get("problems","unspecified failure"))[:330])
    corrected = {r["id"] for r in actual["reaches"] if "exchange_increment" in r}
    expected = {"bay","coast"} if currents else set()
    require(corrected == expected, "wrong dependent version set")
    for v in actual["versions"]["list"]:
        require(set(v["own"]) == {"delta","canals"} | expected, "version dependencies")
        for key in expected:
            require(v["layers"][key] == ["u","v"], "version layer scope")
    print("Corrected",corrected,"owned",actual["versions"]["list"][-1]["own"],flush=True)
    with sqlite3.connect(ledger) as db:
        ledgers = dict(db.execute("SELECT kind,count(*) FROM predictions GROUP BY kind"))
        forecast = db.execute("SELECT cycle, kind, point, t, value, source FROM predictions ORDER BY 1,2,3,4").fetchall()
    result = dict(source_count=len(original), controlled=sorted(corrected), ledger_rows=ledgers,
                  ledger_values=sha(json.dumps(forecast).encode()), status=actual["status"],
                  corrected_meta=[r["exchange_increment"] for r in actual["reaches"] if "exchange_increment" in r],
                  declared=actual["versions"]["list"][-1]["own"])
    if check:
        ready = where/"staged"
        stage(directory,ready,link_unchanged=True)
        for p in directory.rglob("*"):
            if p.is_file():
                q = ready/p.relative_to(directory)
                if p.name == "index.json":
                    metadata = read(q)
                    require(metadata.pop("native_fields")["mode"]=="prescribed", "unexpected correction in stage")
                    require(metadata==read(p), "native index mutation")
                else:
                    require(p.read_bytes()==q.read_bytes(), "native file mutation")
        result["native_stage"] = "prescribed receipts only"
    save(report,result)
    print(result["ledger_rows"],"native",check,flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    for field in ("region","source","where","report"):
        ap.add_argument(field,type=Path)
    ap.add_argument("--native",action="store_true")
    ap.add_argument("--currents",action="store_true")
    args=ap.parse_args()
    publish_trial(args.region,args.source,args.where,args.report,args.native,args.currents)
