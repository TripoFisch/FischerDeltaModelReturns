"""Byte check public reconstructions and retain identities, never private states."""
from pathlib import Path
import os
import sys

from summarize import HERE, CASES, OLD, receipt, read, store, loads, tags


def verify():
    names=["loading-records","loading-summary","memory-records","water-records","water-summary"]
    def fingerprints():
        return {name:receipt(HERE/(name+".json")) for name in names}

    original=fingerprints()
    sys.argv.append("--public")
    loads()
    tags()
    assert fingerprints()==original
    paths=[HERE/name for name in ("knockout.py","source_tag.py","summarize.py","pulse.py","verify.py")]
    scripts={p.name:receipt(p) for p in paths}
    record=read(HERE/"loading-records.json")
    sources=read(HERE/"water-records.json")
    stamp={}
    for c in CASES:
        if c not in record or c not in sources:continue
        assert all(v["times"]==record[c]["control"]["times"] for v in sources[c].values())
        assert all(v["run"]==v["base"] for k,v in record[c].items() if k=="control")
        if "RESEARCH" in os.environ:
            root=Path(os.environ["RESEARCH"])
            prior=read(root/"hypothesis"/c/(c+"-warm.json"))
            stamp[c]={k:prior[k] for k in ("origin","issue","end","package","water","state","truth")}
            assert sources[c]["incoming"]["issue"]==prior["origin"]
            assert sources[c]["incoming"]["end"]==prior["end"]
    if "RESEARCH" in os.environ:
        import warm
        from fdmr_plugins import transport
        packages={p.name:receipt(p) for p in [Path(warm.qd.__file__),Path(transport.__file__)]}
        study=OLD.parent
        inputs={str(p.relative_to(study)):receipt(p) for p in [
            study/"bay_tidal_reach_20261228/replay_tide.py",
            study/"bay_tidal_reach_20261228/research_start.py",
            study/"bay_reaches_20261229/station-clocks.csv",
            study/"bay_reaches_20261229/coupled.py",
            study/"bay_slough_physics_20261228/qual.py",
            study/"bay_hybrid_20261228/paired_review.py"]}
        store("receipts",dict(python=sys.version.split()[0],scripts=scripts,
                    results=original,warm=stamp,packages=packages,inputs=inputs))
    else:
        proof=read(HERE/"receipts.json")
        assert proof["results"]==original and proof["scripts"]==scripts
    print("Public summaries equivalent",len(names))


if __name__=="__main__":
    verify()
