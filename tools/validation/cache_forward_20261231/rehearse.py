"""Only the registered 30 December dry run. Rehearsals cannot be scored."""
from pathlib import Path
import os
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from seal import LEDGER, TEST_ISSUE, TEST_PUB, digest, earlier, forecasts, read, require, seal, sha
from score_cache import checked


def main(file, prior, dest):
    os.umask(0o077)
    require(dest.name=="cache-rehearsal" and not dest.exists(), "Historical rehearsal only")
    expected = read(HERE.parent/"cache_issues_20261231/inventory.json")
    require(sha(file) == expected["ledgerSHA256"], "Not the frozen historic ledger")
    req = dict(issue=TEST_ISSUE, published=TEST_PUB)
    body, info = forecasts(file, req, digest({LEDGER:expected["ledgerSHA256"]}), earlier(prior), True)
    require(len(body)==6 and not info["missing"], "Coverage changed")
    seal(body, info, dest)
    try:
        checked(dest, read(dest/"receipt.json")["sha256"])
    except ValueError as exc:
        require("rehearsals" in str(exc), "Unexpected rejection")
    else:
        raise ValueError("Rehearsal should be ineligible")


if __name__ == "__main__":
    main(*(Path(p) for p in sys.argv[1:]))
