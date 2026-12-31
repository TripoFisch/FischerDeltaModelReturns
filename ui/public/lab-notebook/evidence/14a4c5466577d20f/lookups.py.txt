"""One standalone synthetic timing. Select the Store under test with PYTHONPATH."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
from statistics import median
import time

import fdmr_store
from fdmr_store import Store, Value


def benchmark():
    n = 10000
    with closing(Store()) as db:
        values = [Value(j, float(j)) for j in range(1000)]
        for station in range(30):
            key = ("ndbc", str(station), "water_temperature")
            if hasattr(db, "put_rolling"):
                db.put_rolling(*key[:2], {key[2]: ("degC", values)})
            else:
                db.put_values(*key, "degC", values)

        probes = 0

        def trace(query):
            nonlocal probes
            probes += int("sqlite_master" in query)

        db._db.set_trace_callback(trace)
        for _ in range(n):
            assert db.latest(*key)[0] == 999
        db._db.set_trace_callback(None)
        times = []
        for _ in range(9):
            start = time.perf_counter_ns()
            for _ in range(n):
                db.latest(*key)
            times.append((time.perf_counter_ns()-start)/n/1000)
        return dict(store=hashlib.sha256(Path(fdmr_store.__file__).read_bytes()).hexdigest(),
                    lookups=n, schema_queries=probes, microseconds=times, median_us=median(times))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    print(json.dumps(benchmark()))
