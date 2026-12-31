"""Sealed histories must precede the forecast and agree with the original digest."""
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.bay_thermal_receipts_20261231 import sealed as s  # noqa: E402


def proof(rows):
    encoded = s.json.dumps({"unit": "degC", "rows": rows}).encode()
    return {"origin": 200, "captured_at": 210, "unit": "degC", "relation": None,
            "schema": 1, "history_sha256": s.hashlib.sha256(encoded).hexdigest(),
            "history_zlib_hex": s.zlib.compress(encoded).hex(), "history_count": len(rows)}


def test_seal_and_no_reuse_of_current_cycle():
    receipt = proof([[180, 11.4, None, 204]])
    assert s.observations(receipt, 211, 212)[1] == [11.4]
    for pub, cutoff in [(209, 212), (211, 211), (220, 212)]:
        with pytest.raises(ValueError):
            s.observations(receipt, pub, cutoff)
    receipt["history_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="digest"):
        s.observations(receipt, 211, 212)


@pytest.mark.parametrize("rows", [[[201, 11.4, None, 205]], [[180, 11.4, None, 211]],
                                  [[180, 11.4, None, 208], [180, 11.5, None, 209]]])
def test_invalid_histories(rows):
    with pytest.raises(ValueError):
        s.observations(proof(rows), 211, 212)
