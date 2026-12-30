"""Select only official published release wheels using ordered platform tags."""

import sys
import json
from urllib.request import Request, urlopen
from packaging.tags import sys_tags
from packaging.utils import parse_wheel_filename
from sources216 import CACHE, read

PINS = {"laspy": "2.6.1", "lazrs": "0.7.0"}


def candidates():
    tags = list(sys_tags())
    for package, version in PINS.items():
        path = CACHE / f"{package}-{version}.json"
        url = "https://pypi.org/pypi/" + package + "/" + version + "/json"
        if not path.exists():
            assert "fetch" in sys.argv
            with urlopen(Request(url), timeout=15) as f:
                assert f.url == url
                b = f.read(2000000)
            assert len(b) < 2000000
            data = json.loads(b)
            assert data["info"]["version"] == version
            with path.open("xb") as out:
                out.write(b)
        options = []
        for row in read(path)["urls"]:
            if row["packagetype"] != "bdist_wheel" or row["yanked"]:
                continue
            name, v, build, spec = parse_wheel_filename(row["filename"])
            assert name == package and str(v) == version
            score = [tags.index(t) for t in spec if t in tags]
            if score:
                options.append((min(score), row))
        assert options
        winner = min(options, key=lambda t: t[0])[1]
        assert (
            winner["url"].startswith("https://files.pythonhosted.org/packages/")
            and winner["size"] < 5000000
        )
        yield package, winner


if __name__ == "__main__":
    print(sys.version)
    for pkg, row in candidates():
        print(pkg, row["filename"], row["size"], row["digests"]["sha256"])
