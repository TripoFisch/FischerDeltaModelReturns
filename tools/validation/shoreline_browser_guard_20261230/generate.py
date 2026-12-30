"""Install only the four walk-tested edits after a matching walk replay."""

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REPLAY = HERE.with_name("shoreline_pool_replay_20261230")
REFERENCE = HERE.with_name("shoreline_bank_filter_20261230")
ACCEPTED = ("columbia", "ny-harbor", "rhine-meuse", "sf-bay-delta")


def generate(work: Path, dest: Path):
    receipts = json.loads((REPLAY / "receipt.json").read_bytes())
    safety = json.loads((REFERENCE / "safety.json").read_bytes())
    independent = json.loads((REPLAY / "independent.json").read_bytes())
    index = {}
    files = {}
    for region in ACCEPTED:
        receipt = receipts[region]
        for run in receipt["runs"].values():
            for row in run["rows"]:
                assert row["moves"][1] > row["moves"][0]
                assert row["stuck"][1] == row["dry"][1] == 0
        assert not any(t["outside"] for t in independent[region]["new_paths"])
        path = work / (region + ".json")
        raw = path.read_bytes()
        edit = json.loads(raw)
        assert [edit[k] for k in ("source", "target")] == [
            receipt[k] for k in ("source", "target")
        ]
        assert len(raw) == receipt["bytes"]
        assert (
            hashlib.sha256((work / (region + ".packet")).read_bytes()).hexdigest()
            == edit["target"]
        )
        index[region] = {
            "edges": safety[region]["candidates"]["raw"]["edges"],
            "source": edit["source"],
            "target": edit["target"],
        }
        files[region] = raw
    assets = dest / "banks"
    assets.mkdir(parents=True, exist_ok=True)
    for region, raw in files.items():
        (assets / (region + ".json")).write_bytes(raw)
    (dest / "bankManifest.json").write_text(json.dumps(index, indent=2) + "\n")


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path(sys.argv[2]))
