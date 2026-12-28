"""Check available reference against the exact source used to fit the tributaries."""
from pathlib import Path
import json
import sys
from junctions import digest, APR, HERE

name="tributary_measurements.json"
source,=(Path(sys.argv[1])/"research/river-components-20261204/jobs").glob("*/input/inputs/data/"+name)
expected=json.loads(APR.read_bytes())["inputs"][name]
assert digest(source)==expected
copy=Path("sections_original.json")
assert not copy.exists()
copy.write_bytes(source.read_bytes())
assert digest(copy)==digest(source)==expected
old=json.loads(copy.read_bytes())
local=json.loads((HERE.parent/"river_budget/inputs"/name).read_bytes())
print(expected, sorted(k for k in set(old).union(local) if old.get(k)!=local.get(k)))
for k,v in old["stations"].items():
    other=local["stations"][k]
    print(k,sorted(n for n in set(v).union(other) if v.get(n)!=other.get(n)))
    assert v["measurements"]==other["measurements"]
