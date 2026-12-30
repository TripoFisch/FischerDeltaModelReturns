"""Versioned local evidence and tightly scoped public source retrieval."""

from pathlib import Path
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.parse import urlsplit
from urllib.error import HTTPError
from time import sleep
import hashlib, json, sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "hope216_channels_20261230"
ORIGINAL = HERE.parent / "hope216_geometry_20261230"
assert len(sys.argv) >= 6 and __debug__
CACHE = Path(sys.argv[5])
ARCHIVE = Path(sys.argv[1]).parent
assert CACHE.is_dir() and not CACHE.resolve().is_relative_to(HERE.parents[2])
assert CACHE.resolve() not in {Path(t).resolve() for t in sys.argv[1:5]}
sys.path.insert(0, str(PREVIOUS))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def prior(key):
    path = PREVIOUS / (key + ".json")
    assert sha(path) == read(PREVIOUS / "checks.json")["results"][path.name]
    return read(path)


def emit(result, name):
    path = HERE / (name + ".json")
    data = json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if path.is_file():
        assert data == path.read_text()
    else:
        with path.open("x") as stream:
            stream.write(data)


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def public(
    uri,
    filename,
    limit=900000,
    hosts=("gis.water.ca.gov", "data.cnra.ca.gov"),
    raw=False,
):
    assert "/" not in filename and "\\" not in filename
    parsed = urlsplit(uri)
    assert (
        parsed.scheme == "https"
        and parsed.netloc in hosts
        and not any(
            x in uri.lower() for x in ("&sig=", "token=", "key=", "credential=")
        )
    )
    path = CACHE / filename
    if not path.exists():
        assert "fetch" in sys.argv
        sleep(0.8)
        req = Request(uri, headers={"User-Agent": "Sturgeon hydrology field study"})
        with build_opener(NoRedirects).open(req, timeout=22) as result:
            assert result.url == uri
            body = result.read(limit)
        assert len(body) < limit and b"&sig=" not in body.lower()
        if not raw:
            obj = json.loads(body)
            assert not (
                isinstance(obj, dict)
                and (obj.get("error") or obj.get("success") is False)
            )
        with path.open("xb") as stream:
            stream.write(body)
    return (path.read_bytes() if raw else read(path)), dict(
        url=uri, sha256=sha(path), bytes=path.stat().st_size
    )


def catalog(items, hosts=("gis.water.ca.gov", "data.cnra.ca.gov")):
    for file, url in items:
        try:
            response, proof = public(url, file, 1800000, hosts)
            print(file, proof["bytes"], flush=True)
            yield file, response, proof
        except HTTPError as exc:
            print(file, "HTTP", exc.code, flush=True)
            if exc.code in (401, 403, 429):
                break
        except (ValueError, OSError, AssertionError, KeyError) as exc:
            print(file, type(exc).__name__, flush=True)
