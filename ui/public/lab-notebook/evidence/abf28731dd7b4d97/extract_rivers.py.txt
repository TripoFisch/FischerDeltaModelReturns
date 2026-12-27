"""Collect Green and Passaic's verification pairs from the ledger with read-only connections."""

import argparse
from contextlib import closing
import json
import math
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
FIELD = ROOT / "tools/validation/field_outlook_20261227"
sys.path[:0] = [str(FIELD), str(ROOT / "python")]
import replay  # noqa: E402
from fdmr_runner import contest  # noqa: E402


def station(store, region, reach, site):
    trials = json.loads((FIELD / "trials.json").read_bytes())
    assert trials["end"] == replay.score.END
    saved = trials["regions"][region]["sites"][f"{reach}/usgs/{site}"]
    expected = {r["issue"]: r for r in saved}
    path = store / "ledger" / (region + ".sqlite")
    starts = {}

    def take(cycles, matches, _):
        with closing(contest._read_only(path)) as db:
            for (issue, target, loc, observed), pair in matches.get("live", {}).items():
                if issue not in expected or loc[:4] != (reach, "usgs", site, "discharge"):
                    continue
                if (
                    not pair
                    or pair.baseline_kind != "captured_before_publication"
                    or pair.persistence is None
                ):
                    continue
                ref = expected[issue]
                assert pair.cycle.published == ref["published"] and loc[6] == "m3/s"
                day = replay.score.day_number(target - ref["published"])
                if not (1 <= day <= 14 and ref["published"] < observed <= replay.score.END):
                    continue
                if issue not in starts:
                    _, _, digest = replay.history(db, pair, loc)
                    assert digest == ref["history"]
                    starts[issue] = dict(
                        issue=issue,
                        origin=pair.cycle.origin,
                        published=ref["published"],
                        history=digest,
                        held=pair.persistence,
                        pairs=[],
                    )
                assert starts[issue]["held"] == pair.persistence
                starts[issue]["pairs"].append([target, observed, pair.model, pair.observation])
        return []

    with patch.object(contest, "_variant_comparisons", take):
        contest.build(path, store / "fdmr.sqlite", replay.score.END)
    assert len(expected) == (2 if region == "puget-sound" else 4) and starts.keys() == expected.keys()
    for key, row in starts.items():
        row["pairs"].sort()
        assert len({r[0] for r in row["pairs"]}) == len(row["pairs"])
        for (lo, hi), ref in zip(trials["bands"], expected[key]["bands"], strict=True):
            group = [r for r in row["pairs"] if lo <= replay.score.day_number(r[0] - row["published"]) <= hi]
            assert len(group) == ref["n"]
            for control in ("held", "published"):
                squares = math.fsum(
                    ((r[2] if control == "published" else row["held"]) - r[3]) ** 2 for r in group
                )
                assert math.isclose(squares, ref["squares"][control], rel_tol=1e-10)
    return dict(
        cutoff=trials["end"],
        units="m3/s",
        station="USGS " + site,
        columns=["target", "observed_at", "issued_model", "measured"],
        starts=[starts[k] for k in sorted(starts)],
    )


def collect(store):
    return {
        "AUBW1": station(store, "puget-sound", "green", "12113000"),
        "PINN4": station(store, "ny-harbor", "passaic", "01381900"),
        "LTFN4": station(store, "ny-harbor", "passaic", "01389500"),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    with args.destination.open("x", encoding="utf8", newline="\n") as out:
        json.dump(collect(args.store), out, allow_nan=False, separators=(",", ":"))
        out.write("\n")
