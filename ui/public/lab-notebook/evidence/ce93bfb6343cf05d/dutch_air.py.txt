"""Bounded visual references. Use registered 10 m scenes for measurements."""

from aerial import SOURCES, ROOT, requests, Image, json, hashlib


def fetch():
    notes = {}
    for key, size in [("wildlife", "1210,912"), ("usgs", "1360,1024")]:
        url = SOURCES[key][0]
        box = "-121.6980,37.9950,-121.6640,38.0152"
        q = url + f"?bbox={box}&bboxSR=4326&imageSR=3857&size={size}&format=jpg&f=image"
        r = requests.get(q, timeout=60)
        r.raise_for_status()
        name = "marsh-" + key + ".jpg"
        p = ROOT / name
        assert r.content.startswith(b"\xff\xd8")
        p.write_bytes(r.content)
        assert Image.open(p).size == tuple(map(int, size.split(",")))
        notes[name] = dict(url=q, sha256=hashlib.sha256(r.content).hexdigest())
        (ROOT / "marsh-aerial.json").write_text(json.dumps(notes, indent=2) + "\n")


if __name__ == "__main__":
    fetch()
