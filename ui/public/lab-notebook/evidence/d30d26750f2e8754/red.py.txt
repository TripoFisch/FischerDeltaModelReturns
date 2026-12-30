"""Seven earlier ordinary-flow red-band windows. No later red observations."""

import logging, sys
from inputs import HERE, read
from metadata import document
from pixels import selected, window


def choices():
    metadata = read(HERE / "first-images.json")
    for day, item in selected("first").items():
        if day not in metadata["used"] or metadata["receipt"][day]["group"] != "low":
            continue
        asset = item["assets"]["B04"]
        assert asset["gsd"] == 10 and asset["eo:bands"][0]["common_name"] == "red"
        root, _ = document(item, "product")
        offsets = {
            e.attrib["band_id"]: float(e.text)
            for e in root.iter()
            if e.tag.split("}")[-1] == "BOA_ADD_OFFSET"
        }
        if offsets:
            assert offsets["3"] == offsets["2"]
        yield day, item


if __name__ == "__main__":
    assert "fetch" in sys.argv
    logging.disable(logging.CRITICAL)
    for d, item in choices():
        try:
            window(item, "B04")
            print(d, "ok", flush=True)
        except (OSError, AssertionError, RuntimeError, ValueError, KeyError) as exc:
            print(d, type(exc).__name__, getattr(exc, "code", None), flush=True)
            break
