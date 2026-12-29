"""Partition records without re-rounding floating point results."""

from pathlib import Path
from contextlib import ExitStack
import hashlib, sys

here = Path(__file__).resolve().parent
for label in sys.argv[1:]:
    name = here / (label + "-errors.csv")
    with name.open("rb") as f, ExitStack() as stack:
        head = next(f)
        h = {}
        seen = None
        for row in f:
            group = row.split(b",")[0].decode("ascii")
            if group != seen:
                assert group not in h and group.isalnum()
                h[group] = stack.enter_context(
                    (here / f"{group}-{label}-errors.csv").open("wb")
                )
                h[group].write(head)
                seen = group
            h[group].write(row)
    print(name.name, hashlib.sha256(name.read_bytes()).hexdigest())
