"""Compare published notebook revisions and both browser captures without requesting live data."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = "cbefe667bea525a1cdcd551303cfdfd1941287a6"
NEW = "c0992092dba56e9cf40cfc0ba4414fa82eaa43da"
BOOK = "ui/public/lab-notebook/"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def manifest(sha):
    body = git("show", sha+":"+BOOK+"manifest.json")
    entries = json.loads(body)["entries"]
    indexed = {row["id"]: row for row in entries}
    assert len(entries) == len(indexed)
    return indexed, hashlib.sha256(body).hexdigest()


def files(sha):
    rows = git("ls-tree", "-r", "-z", sha, "--", BOOK).decode().split("\0")
    return {row.split("\t", 1)[1][len(BOOK):]: row.split()[2] for row in rows if row}


def check():
    git("merge-base", "--is-ancestor", OLD, NEW)
    paths = git("diff", "--name-only", "-z", OLD, NEW).decode().split("\0")[:-1]
    assert all(name.startswith(("docs/", "tools/validation/", "python/tests/", BOOK))
               or name == "ui/public/references.json" for name in paths)
    prior, before = manifest(OLD)
    current, after = manifest(NEW)
    assert all(current[k] == v for k, v in prior.items())
    first, second = files(OLD), files(NEW)
    assert first.keys() <= second.keys()
    assert all(second[k] == v for k, v in first.items() if not k.endswith(".html") and k != "manifest.json")
    for row in current.values():
        for item in row["evidence"]:
            assert item["url"] in second
    result = dict(before=before, after=after, old_records=len(prior), new_records=len(current),
                  old_files=len(first), new_files=len(second), reports={})
    for browser in ("chrome", "msedge"):
        snapshot = json.loads((HERE/(browser+".json")).read_bytes())
        assert snapshot["browser"] == browser and len(snapshot["regions"]) == 9
        fish, water = Counter(), Counter()
        for region, rec in snapshot["regions"].items():
            field = rec["habitat"]
            assert sum(field.get("counts", {}).values()) == field["rows"]
            assert (field["rows"] == 0) == (region == "rhine-meuse")
            fish.update(field.get("counts", {}))
            water.update(rec["review"])
        result["reports"][browser] = dict(habitat=dict(fish), tables=dict(water))
    assert result["reports"]["chrome"] == result["reports"]["msedge"]
    return result


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
