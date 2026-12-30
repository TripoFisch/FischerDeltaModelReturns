import json
import sys
from pathlib import Path

import clock_transition as study
import numpy as np
from grade_veto import score

HERE = Path(__file__).resolve().parent

if __name__ == "__main__":
    score(Path(sys.argv[1]), HERE, study)
    forecasts = json.loads((HERE / "receipts.json").read_bytes())
    for k in ("continuous", "midpoint", *study.NAMES):
        v = [x for r in forecasts.values() for x in r["steps"].get(k, [])]
        print("launch", k, len(v), round(float(np.mean(v)), 4), round(max(v), 4))
