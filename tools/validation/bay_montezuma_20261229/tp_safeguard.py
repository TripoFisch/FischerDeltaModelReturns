"""Keep dry-channel stops visible as terminal failures in the study record."""
import importlib
import sys
from marsh import HERE,save,sha


def main(name,c,arm):
    assert name in ("tp_demand","tp_storage","tp_intake")
    driver=importlib.import_module(name)
    target=HERE/(c+"-"+arm+"-dry.json")
    if target.exists():
        print("Already rejected", c, arm,flush=True)
        return
    try:
        if name=="tp_demand":
            driver.dynamic(c,arm)
        elif name=="tp_storage":
            driver.main(c,arm)
        else:
            driver.trial(c,arm)
    except ValueError as e:
        if " ran dry at point " not in str(e):
            raise
        save(target.name,dict(case=c,arm=arm,driver=name,source=sha(HERE/(name+".py")),
                              failed=str(e),score=None,decision="reject dry channel"))
        print("Rejected", c, arm, e,flush=True)


if __name__=="__main__":
    main(*sys.argv[1:])
