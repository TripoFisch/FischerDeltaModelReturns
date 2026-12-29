"""Compare identical JSON key types and preserve the original stop."""

import json
from pathlib import Path
from unittest.mock import patch

import account
import budget
import supply

reader = account.dayflow


def keyed():
    rows, meta = reader()
    return rows, json.loads(json.dumps(meta, allow_nan=False))


if __name__ == "__main__":
    for line in Path("keyed.sha256").read_text().splitlines():
        digest, filename = line.split("  ", 1)
        assert account.sha(Path(filename)) == digest
    with patch.object(account, "dayflow", keyed):
        budget.main()
        supply.main()
