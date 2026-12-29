"""Identity comparison to an exact same-source control captured for station-profile tests."""
import inspect
import sys
import node197_cases as test


def run(c,arm):
    assert c in ("sep03","oct18","nov19") and arm=="nbase"
    assert test.ts.trace(c,"pbase")["valid"]
    src=inspect.getsource(test.main)
    old='branch="itwin" if split else "icurr"'
    assert src.count(old)==1
    out={}
    exec(compile(src.replace(old,'branch="pbase"'),"<repeated-undivided>","exec"),vars(test),out)
    out["main"](c,arm)


if __name__=="__main__":run(*sys.argv[1:])
