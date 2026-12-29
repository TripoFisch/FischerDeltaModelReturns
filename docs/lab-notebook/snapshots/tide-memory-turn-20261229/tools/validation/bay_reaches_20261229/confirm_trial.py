"""Transfer the frozen instrument forecasts into two additional archive years."""

import gauge_source as service
import sys
from pathlib import Path

out = service.SCR / "confirmation"
out.mkdir(exist_ok=True)
original = service.HERE
dates = ["2018-04-01", "2018-09-01", "2023-04-01", "2023-09-01"]
manifest = original / "confirm-records.json"


def collect():
    service.starts = dates
    service.folder = out
    service.ledger = manifest
    service.collect()


def replay():
    import confidence as predictor
    import confidence_score as scorer
    import gauge_predict as readings
    from shutil import copyfile

    readings.folder = out
    readings.ledger = manifest
    for stage in (scorer, predictor):
        stage.starts = dates
        stage.folder = out
        stage.HERE = out
        stage.save = lambda k, x: (out / k).write_text(
            service.json.dumps(x, indent=1, default=lambda v: v.item()) + "\n"
        )
    predictor.algebra()
    predictor.predict()
    scorer.verify()
    for p in out.glob("confidence-*"):
        if p.is_file() and p.suffix in (".csv", ".json"):
            copyfile(p, original / p.name.replace("confidence-", "confirm-"))


if __name__ == "__main__":
    {"collect": collect, "run": replay}[sys.argv[1]]()
