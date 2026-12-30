"""Isolated reader wheels, verified before extraction. No environment install."""

from zipfile import ZipFile
import sys
from urllib.request import Request, urlopen
from sources216 import CACHE, digest
from wheels216 import candidates

PINS = {
    "laspy": "44c4d3c38fcef81cdb9201a0b98e5e4f09831c98d2ec1335b9ee59da16a37349",
    "lazrs": "43b2e49908e1781f3c3ace7456412e7656aa0a66c15c916423a102a594369000",
}


def ensure():
    destination = CACHE / "reader"
    destination.mkdir(exist_ok=True)
    for package, r in candidates():
        expected = PINS[package]
        assert r["digests"]["sha256"] == expected
        path = CACHE / r["filename"]
        if not path.exists():
            assert "fetch" in sys.argv
            with urlopen(Request(r["url"]), timeout=20) as f:
                assert f.url == r["url"]
                content = f.read(r["size"] + 1)
            assert len(content) == r["size"]
            with path.open("xb") as h:
                h.write(content)
        assert digest(path) == expected
        with ZipFile(path) as z:
            assert sum(a.file_size for a in z.infolist()) < 5000000
            for member in z.infolist():
                child = (destination / member.filename).resolve()
                assert child.is_relative_to(destination.resolve())
                if not child.exists():
                    z.extract(member, destination)
                if not member.is_dir():
                    assert child.read_bytes() == z.read(member)
    return destination


if __name__ == "__main__":
    assert __debug__
    ensure()
    for name, record in candidates():
        print(name, record["filename"], PINS[name])
