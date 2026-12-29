"""Drop the auxiliary time vector from the water-only pulse reader."""
import json
import sys
from unittest.mock import patch

import bypass
from grant_inputs import HERE, digest
from grant_run import save
from intake import pulse


def water_only(raw, delay, offset, clean):
    assert raw["time"].ndim == 1
    water = {k: a for k, a in raw.items() if k != "time"}
    assert set(water) == {"grant", "old", "middle", "byron", "odm"}
    return pulse(water, delay, offset, clean)


if __name__ == "__main__":
    record = {k: digest(HERE / k) for k in ("rerun.py", "bypass-protocol.json")}
    if sys.argv[1] == "lock":
        assert not (HERE / "bypass.json").exists()
        save("driver", record)
    else:
        assert record == json.loads((HERE / "driver.json").read_text())
        with patch.object(bypass, "pulse", water_only):
            bypass.main()
