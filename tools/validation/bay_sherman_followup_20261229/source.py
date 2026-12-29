"""Verify the registered inputs. Never modify an input archive."""

import json
import os
from hashlib import sha256
from pathlib import Path

ST = Path(os.environ["ST"])
HERE = Path(__file__).resolve().parent
DATA = ST / "evidence"
WATER = ST.parent / "bay"
OUT = ST / "out"
assert ST.name == "sherman" and Path.cwd() == HERE
CASES = ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19")


def digest(p):
    return sha256(Path(p).read_bytes()).hexdigest()


def read(name):
    return json.loads((DATA / name).read_bytes())


def verify(scope):
    m = Path(scope + ".sha256")
    for line in m.read_text().splitlines():
        value, p = line.split("  ")
        assert p == Path(p).name and digest(p) == value, p
    source = json.loads(Path("inputs.json").read_bytes())
    for p, h in source["public_inputs"].items():
        assert digest(DATA / Path(p).name) == h, p
    for p, h in source["water"].items():
        assert digest(WATER / p) == h, p
    return digest(m)


def finish(name, q):
    h = verify(name)
    with Path(name + ".json").open("x") as fp:
        fp.write(
            json.dumps(
                {"identity": h, **q},
                indent=1,
                allow_nan=False,
                default=lambda x: x.item(),
            )
            + "\n"
        )


def earlier(name):
    q = json.loads(Path(name + ".json").read_bytes())
    assert q["identity"] == verify(name)
    return q
