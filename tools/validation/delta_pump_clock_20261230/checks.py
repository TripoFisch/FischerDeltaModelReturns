"""Check saved synthetic and development outcomes without private inputs."""

import json
from itertools import product
from pathlib import Path


def read(key):
    return json.loads(Path(__file__).with_name(key + ".json").read_bytes())


a = read("before")
b = read("after")
assert len(a) == len(b) == 24
pairs = product(
    (0.6, 0.75, 1.0), ("steady", "first", "pulse", "opposed"), ("float32", "float64")
)
for x, y, case in zip(a, b, pairs, strict=True):
    for z in x, y:
        assert (z["theta"], z["case"], z["precision"]) == case
    if case[0] == 1 or case[1] == "steady":
        assert x == y
    else:
        assert y["peak_rate"] < min(y["right_error"], y["equal_error"])
        assert y["peak_balance"] < x["peak_balance"]
        assert y["tracer_peak"] < x["tracer_peak"]
    single = case[2] == "float32"
    assert y["peak_rate"] < (1e-7 if single else 1e-12)
    assert max(y["peak_balance"], y["initial_error"]) < (0.02 if single else 1e-6)
    assert y["tracer_peak"] < 3e-5 and y["tracer_budget"] < 2e-8

for precision in ("float32", "float64"):
    for key in (
        "peak_rate",
        "peak_balance",
        "initial_error",
        "tracer_peak",
        "tracer_budget",
    ):
        print(
            precision,
            key,
            *(
                format(max(v[key] for v in data if v["precision"] == precision), ".6g")
                for data in (a, b)
            ),
        )

for date in ("10-18", "11-02", "11-19"):
    day = read(date)
    for name in ("constant", "pulse"):
        d = day[name]
        old, new = d["original"], d["weighted"]
        assert d["largest_change"] > 0 and d["largest_other_change"] == 0
        assert (
            old["num_quarters"]
            == new["num_quarters"]
            == (1328 if date == "11-19" else 1344)
        )
        assert max(abs(r["balance"]) for r in (old, new)) < 1e-9
        if name == "constant":
            assert new["pool_rms"] < old["pool_rms"]
        print(
            date,
            name,
            *(
                format(x, ".6g")
                for x in (old["pool_rms"], new["pool_rms"], d["largest_change"])
            ),
        )
