"""Bounded public GET verification. Offline by default; --live needs a deployed main SHA.

Checks publication contracts and sampled field headers, not forecast skill, all
field values, full remote PMTiles hashes, browser rendering or frame rate.
"""
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import subprocess
import tarfile
import urllib.parse
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODEL = ROOT / "work/FischerDeltaModelReturns"
REFERENCES = ROOT / "outputs/basemap-coverage-20261206/receipts/http-range-references.json"
REFERENCE_SHA = "7f32e5f5dd3ac1a44616c8248dda99b121ab49ab2f48be4cb842f969b4327f2e"
EVIDENCE = MODEL / "tools/validation/regional_domain_repair/evidence"
BASE = "https://tripofisch.com/sturgeon/"
REGIONS = {"rhine-meuse": ["tidal", "sea"], "columbia": ["tidal"]}
PREFIXES = {"rhine-meuse": "rhine-meuse", "columbia": "columbia", "sf-bay-delta": "bay-delta"}
MOUTHS = {"nieuwe-waterweg-mouth", "hartelkanaal", "ws-vlissingen-terneuzen"}
EXPECTED_UNITS = {"flow_up": "m3/s", "flow_down": "m3/s", "area": "m2", "level": "m",
                  "u": "m/s", "v": "m/s", "salinity": "psu", "depth": "m", "ri_e": "1",
                  "temperature": "degC"}
MAX_REQUESTS = 70
MAX_TOTAL_BYTES = 30_000_000
MAX_BODY_BYTES = 7_900_000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(parsed.tzinfo is not None, "timestamp requires an explicit timezone")
    return parsed


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=MODEL)


def parse_fdf(raw):
    """Parse only the bounded header; compute expected complete file length."""
    at = 0

    def read(fmt):
        nonlocal at
        n = struct.calcsize("<" + fmt)
        require(at + n <= len(raw), "truncated FDF header")
        value = struct.unpack_from("<" + fmt, raw, at)
        at += n
        return value[0] if len(value) == 1 else value

    def string():
        nonlocal at
        n = read("H")
        require(n <= 512 and at + n <= len(raw), "invalid FDF string")
        value = raw[at:at + n].decode("utf-8")
        at += n
        return value

    require(read("4s") == b"FDF1", "FDF magic mismatch")
    major, minor = read("HH")
    require(major in (1, 2) and minor == 0, "unsupported FDF version")
    reach = string()
    dims, elements, layers, steps, t0, step_s, count = read("BIIIqIH")
    require(dims in (1, 2, 3) and elements > 0 and layers > 0 and steps > 0 and step_s > 0,
            "invalid FDF shape/time")
    require(count <= 64, "unexpected FDF descriptor count")
    fields = []
    for _ in range(count):
        name, unit = string(), string()
        encoding, scale, offset = read("Bdd")
        require(encoding in (0, 1) and math.isfinite(scale) and math.isfinite(offset),
                "invalid FDF encoding")
        fields.append(dict(name=name, unit=unit, encoding=encoding, scale=scale, offset=offset))
    names = [f["name"] for f in fields]
    require(len(names) == len(set(names)), "duplicate FDF field")
    size = at + elements * layers * steps * sum(4 if f["encoding"] == 0 else 2 for f in fields)
    return dict(version=[major, minor], reach=reach, dims=dims, elements=elements, layers=layers,
                steps=steps, t0=t0, step_s=step_s, fields=fields, header_bytes=at, file_bytes=size)


def in_mesh(geo, lon, lat):
    """Independent orientation test on the serialized geographic triangles."""
    def cross(a, b, p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    for triangle in geo["triangles"]:
        points = [(geo["lon"][i], geo["lat"][i]) for i in triangle]
        signs = [cross(points[i], points[(i + 1) % 3], (lon, lat)) for i in range(3)]
        if all(v >= -1e-12 for v in signs) or all(v <= 1e-12 for v in signs):
            return True
    return False


def selected_days(days, current):
    require(days and days == sorted(set(days)), "invalid published day list")
    for day in days:
        require(re.fullmatch(r"\d{4}-\d{2}-\d{2}", day), "unsafe day path")
    nearest = min(days, key=lambda d: abs((datetime.fromisoformat(d) - datetime.fromisoformat(current[:10])).days))
    return sorted({days[0], nearest, days[-1]})


def same_bounds(encoded, expected):
    # PMTiles encodes integer ten-millionths; the staged SF north edge truncates
    # 40.98 to 40.9799999. Exact header byte/hash agreement is checked separately.
    return len(encoded) == len(expected) == 4 and all(abs(a - b) <= 1.01e-7 for a, b in zip(encoded, expected))


def prepare(commit=None):
    refs_raw = REFERENCES.read_bytes()
    require(sha(refs_raw) == REFERENCE_SHA, "staged range reference changed")
    refs = json.loads(refs_raw)
    paths = ["ui/src/ui/basemap.ts", "tools/validation/regional_domain_repair/evidence/geometry-field-audit.json"]
    paths += [f"regions/{r}/display_water.json" for r in REGIONS]
    sources = {}
    if commit:
        require(re.fullmatch("[0-9a-f]{40}", commit), "full main merge SHA required")
        require(git("rev-parse", "origin/main").decode().strip() == commit,
                "supplied commit must match locally fetched origin/main")
    for rel in paths:
        raw = (MODEL / rel).read_bytes()
        if commit:
            require(raw == git("show", commit + ":" + rel), "reviewed file differs from main: " + rel)
        sources[rel] = sha(raw)
    cache = re.search(r'BASEMAP_REVISION\s*=\s*"([^"]+)"', (MODEL / paths[0]).read_text()).group(1)
    require(cache == refs["cache_revision"], "cache revision differs from staged range references")
    points = json.loads((EVIDENCE / "geometry-field-audit.json").read_bytes())["point_checks"]
    return refs, dict(source_commit=commit, cache_revision=cache, source_hashes=sources,
                      reference_sha256=sha(refs_raw), helper_sha256=sha(Path(__file__).read_bytes())), points


class NoForeignRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        require(newurl.startswith(BASE), "refused redirect outside the public Sturgeon paths")
        return super().redirect_request(request, fp, code, msg, headers, newurl)


class Capture:
    def __init__(self, folder):
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=False)
        (folder / "raw").mkdir()
        self.requests = []
        self.checks = []
        self.bytes = 0
        self.opener = urllib.request.build_opener(NoForeignRedirect())

    def check(self, name, condition, detail=None):
        self.checks.append(dict(name=name, passed=bool(condition), detail=detail))
        require(condition, name)

    def get(self, path, limit=MAX_BODY_BYTES, byte_range=None):
        require(len(self.requests) < MAX_REQUESTS, "request budget exhausted")
        require(0 < limit <= MAX_BODY_BYTES, "invalid response limit")
        url = urllib.parse.urljoin(BASE, path)
        require(url.startswith(BASE), "refused out-of-scope URL")
        headers = {"Accept-Encoding": "identity", "Cache-Control": "no-cache",
                   "User-Agent": "Sturgeon-regional-release-verification/1"}
        if byte_range:
            headers["Range"] = f"bytes={byte_range[0]}-{byte_range[1]}"
        row = dict(url=url, requested_range=byte_range, requested_at=now())
        self.requests.append(row)
        try:
            with self.opener.open(urllib.request.Request(url, headers=headers), timeout=30) as response:
                data = response.read(min(limit, MAX_TOTAL_BYTES - self.bytes) + 1)
                self.bytes += len(data)
                row.update(received_at=now(), status=response.status, final_url=response.url,
                           headers=dict(response.headers.items()), bytes=len(data), sha256=sha(data))
                suffix = ".json" if path.split("?")[0].endswith(".json") and not byte_range else ".bin"
                raw_path = f"raw/{len(self.requests):02d}{suffix}"
                (self.folder / raw_path).write_bytes(data)
                row["raw"] = raw_path
                require(len(data) <= limit and self.bytes <= MAX_TOTAL_BYTES, "response byte budget exceeded")
                require(response.headers.get("Content-Encoding", "identity") == "identity", "unexpected content encoding")
                if byte_range:
                    require(response.status == 206, "byte range was not honored")
                    match = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", response.headers.get("Content-Range", ""))
                    require(match is not None, "invalid Content-Range")
                    start, end, total = map(int, match.groups())
                    require(start == byte_range[0] and end == min(byte_range[1], total - 1)
                            and len(data) == end - start + 1, "incorrect range boundaries/body length")
                    row["range_total"] = total
                else:
                    require(response.status == 200, "GET did not return200")
                return data, row
        except Exception as error:
            row.update(error=repr(error), finished_at=now())
            raise


def verify_viewer(capture, prefix, commit, revision):
    raw, _ = capture.get(prefix + "/.release.json", 2_000_000)
    release_sha = sha(raw)
    release = json.loads(raw)
    capture.check(prefix + " viewer main identity", release.get("schema") == 1 and
                  release.get("main_verification", {}).get("source_commit") == commit)
    raw, _ = capture.get(prefix + "/", 100_000)
    scripts = re.findall(r'<script\b[^>]*\bsrc="(\./assets/[^"<>]+\.js)"', raw.decode("utf-8"))
    require(len(scripts) == 1, "expected one local viewer entry script")
    script = scripts[0][2:]
    raw, _ = capture.get(prefix + "/" + script, 4_000_000)
    capture.check(prefix + " entry JavaScript exact build bytes", sha(raw) == release["files"][script])
    entry_sha = sha(raw)
    found_token = revision.encode() in raw
    chunks = []
    if not found_token:
        # Vite may move the map module into a statically imported shared chunk.
        # Resolve only direct, literal, local imports from the verified entry;
        # never search arbitrary manifest files or follow a remote module graph.
        imports = sorted(set(re.findall(rb'(?:from|import)\s*["\'](\./[A-Za-z0-9_-]+\.js)["\']', raw)))
        require(len(imports) <= 8, "direct entry chunk count exceeds bounded verifier scope")
        for imported in imports:
            chunk = "assets/" + imported.decode()[2:]
            require(chunk in release["files"], "imported entry chunk absent from release manifest")
            data, _ = capture.get(prefix + "/" + chunk, 4_000_000)
            actual = sha(data)
            capture.check(prefix + " imported JavaScript exact build bytes: " + chunk,
                          actual == release["files"][chunk])
            found_token = revision.encode() in data
            chunks.append(dict(path=chunk, sha256=actual, contains_revision=found_token))
            if found_token:
                break
    capture.check(prefix + " stable basemap query token", found_token)
    return dict(release_sha256=release_sha,
                source_commit=commit, entry_script=script, entry_sha256=entry_sha, checked_direct_chunks=chunks)


def verify_fields(capture, base, index, reach, geo):
    rid = reach["id"]
    axis = reach.get("time", index["time"])
    require(reach["elements"] == (len(geo["elements"]) if reach.get("network") else len(geo["lon"])),
            "index/geometry element count differs")
    selected = selected_days(axis["days"], index["cycle"])
    results = []
    for day in selected:
        for suffix, names in [("", reach["fields"]), (".quality", reach.get("quality_fields", []))]:
            if not names:
                continue
            raw, response = capture.get(base + rid + "/" + day + suffix + ".fdf", 4096, (0, 4095))
            header = parse_fdf(raw)
            expected_reach = rid + (":quality" if suffix else "")
            fields = {field["name"]: field["unit"] for field in header["fields"]}
            capture.check(f"{base}{rid} {day}{suffix} shape and fields",
                          header["reach"] == expected_reach and header["elements"] == reach["elements"]
                          and header["dims"] == reach["dims"] and header["layers"] == reach["layers"]
                          and len(names) == len(set(names)) and set(fields) == set(names)
                          and all(name in EXPECTED_UNITS and unit == EXPECTED_UNITS[name] for name, unit in fields.items()), header)
            capture.check(f"{rid} {day}{suffix} complete byte length",
                          header["file_bytes"] == response["range_total"])
            day0 = int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp())
            axis0 = int(datetime.fromisoformat(axis["start"].replace("Z", "+00:00")).timestamp())
            capture.check(f"{rid} {day}{suffix} UTC day and grid",
                          header["step_s"] == axis["step_s"] and header["t0"] >= axis0
                          and day0 <= header["t0"] < day0 + 86400
                          and header["t0"] + (header["steps"] - 1) * header["step_s"] < day0 + 86400
                          and (header["t0"] - axis0) % axis["step_s"] == 0)
            results.append(dict(day=day, suffix=suffix, **header))
    return results


def verify_region(capture, region, metadata, points, expected_versions, published_after):
    prefix = PREFIXES[region]
    base = prefix + "/data/" + region + "/current/"
    first, _ = capture.get(base + "index.json", 4_000_000)
    index = json.loads(first)
    capture.check(region + " format and region", index.get("format") == "fdmr-flow-field"
                  and index.get("format_version", [0])[0] == 1 and index.get("region") == region)
    capture.check(region + " publication after supplied deployment time",
                  timestamp(index["created"]) >= published_after, index.get("created"))
    identity = {k: index[k] for k in ("source_commit", "git_commit", "build_commit") if k in index}
    capture.check(region + " explicit commit identities if present",
                  all(value == metadata["source_commit"] for value in identity.values()), identity)
    if region in expected_versions:
        capture.check(region + " supplied installed model fingerprint", index.get("model_version") == expected_versions[region])
    capture.check(region + " declared display asset", index.get("display_water") == "display_water.json")
    raw, _ = capture.get(base + "display_water.json", 5_000_000)
    capture.check(region + " display asset exact main bytes", sha(raw) == metadata["source_hashes"][f"regions/{region}/display_water.json"])
    water = json.loads(raw)
    capture.check(region + " display-only contract", water.get("schema") == 1 and water.get("scope") == "display-only"
                  and set(water.get("reaches", [])) == set(REGIONS[region]))
    if region == "columbia":
        markers = water.get("unmodelled_connections", [])
        capture.check("Cowlitz measured boundary, upstream channel absent", any(
            m.get("reach") == "tidal" and abs(m.get("lon", 0) + 122.92713) < 1e-7
            and abs(m.get("lat", 0) - 46.09271) < 1e-7 for m in markers))
    else:
        joins = [j for j in index.get("handoffs", []) if j.get("from") == "tidal" and j.get("to") == "sea"]
        capture.check("Rhine unsupported interface", len(joins) == 1 and joins[0].get("support") == "unsupported"
                      and {u["channel"] for u in joins[0].get("unsupported", [])} == MOUTHS
                      and all(joins[0].get(key) == [] for key in ("owned", "cuts", "junctions")), joins)
        problem_text = json.dumps(index.get("problems", []))
        capture.check("Rhine degraded named mouths", index.get("status") == "degraded" and all(m in problem_text for m in MOUTHS))
    records = {}
    for rid in REGIONS[region]:
        reaches = [r for r in index["reaches"] if r["id"] == rid]
        require(len(reaches) == 1, "missing/duplicate target reach")
        raw, _ = capture.get(base + "geometry/" + rid + ".json", 2_000_000)
        geo = json.loads(raw)
        capture.check(region + " " + rid + " geometry identity", geo.get("reach") == rid and geo.get("dims") == reaches[0]["dims"])
        if rid == "sea":
            capture.check("corrected sea node and triangle counts", len(geo["lon"]) == 2013 and len(geo["triangles"]) == 3748)
            capture.check("corrected sea geometry arrays and indices", all(len(geo[key]) == 2013 and all(math.isfinite(v) for v in geo[key])
                          for key in ("lon", "lat", "x", "y", "depth_m")) and all(
                              len(t) == 3 and all(isinstance(i, int) and 0 <= i < 2013 for i in t) for t in geo["triangles"]))
            for point in points:
                actual = in_mesh(geo, point["lon"], point["lat"])
                capture.check("sea support: " + point["name"], actual == point["expected_provider_support"],
                              dict(point=point, actual_in_mesh=actual))
        records[rid] = dict(geometry_sha256=sha(raw), fields=verify_fields(capture, base, index, reaches[0], geo))
    last, _ = capture.get(base + "index.json", 4_000_000)
    capture.check(region + " current index stable throughout capture", first == last)
    return dict(cycle=index["cycle"], created=index.get("created"), publication_token=index.get("publication_token"),
                model_version=index.get("model_version"), explicit_commit_identity=identity,
                fingerprint_compared=region in expected_versions, reaches=records)


def verify_basemaps(capture, references):
    for item in references["regions"]:
        region = item["region"]
        path = PREFIXES[region] + f"/basemap/{region}.pmtiles?v=" + references["cache_revision"]
        for spec in item["ranges"]:
            raw, response = capture.get(path, spec["bytes"], (spec["start"], spec["end"]))
            capture.check(f"{region} PMTiles range {spec['start']}-{spec['end']}",
                          len(raw) == spec["bytes"] and sha(raw) == spec["sha256"]
                          and response["range_total"] == item["archive_bytes"])
            if spec["start"] == 0 and spec["end"] == 126:
                capture.check(region + " exact PMTiles header", raw == base64.b64decode(item["header_base64"]))
                bounds = [n / 1e7 for n in struct.unpack_from("<iiii", raw, 102)]
                capture.check(region + " PMTiles bounds and zoom", raw[:8] == b"PMTiles\x03"
                              and same_bounds(bounds, item["bounds"]) and raw[100] == item["minzoom"] and raw[101] == item["maxzoom"],
                              dict(encoded_bounds=bounds, staged_bounds=item["bounds"]))


def offline_checks(points):
    """Exercise parsers against retained actual publisher outputs; no network."""
    archive = EVIDENCE / "candidate-returned.tar.gz"
    checks = 0
    with tarfile.open(archive) as source:
        geometry = next(m for m in source.getmembers() if m.name.endswith("/geometry/sea.json"))
        geo = json.loads(source.extractfile(geometry).read())
        for point in points:
            require(in_mesh(geo, point["lon"], point["lat"]) == point["expected_provider_support"], point["name"])
            checks += 1
        for member in source.getmembers():
            if member.name.endswith(".fdf"):
                raw = source.extractfile(member).read(4096)
                header = parse_fdf(raw)
                require(header["file_bytes"] == member.size and header["elements"] == 2013, "offline FDF failed")
                checks += 1
    try:
        parse_fdf(b"FDF1")
    except ValueError:
        checks += 1
    else:
        raise AssertionError("truncated header accepted")
    require(selected_days(["2026-12-05", "2026-12-06", "2026-12-07"], "2026-12-06T08:00Z") ==
            ["2026-12-05", "2026-12-06", "2026-12-07"], "day selection")
    checks += 1
    references = json.loads(REFERENCES.read_bytes())
    for item in references["regions"]:
        raw = base64.b64decode(item["header_base64"])
        require(raw[:8] == b"PMTiles\x03" and len(raw) == 127 and sha(raw) == item["ranges"][0]["sha256"]
                and same_bounds([n / 1e7 for n in struct.unpack_from("<iiii", raw, 102)], item["bounds"])
                and raw[100] == item["minzoom"] and raw[101] == item["maxzoom"], "offline PMTiles header failed")
        checks += 1
    return dict(checks=checks, actual_candidate_archive_sha256=sha(archive.read_bytes()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--source-commit")
    parser.add_argument("--published-after", help="actual completed deployment timestamp with timezone")
    parser.add_argument("--output", type=Path, help="new receipt directory, required for live")
    parser.add_argument("--expected-model-versions", type=Path,
                        help="optional root-confirmed JSON mapping region to installed model_version object")
    args = parser.parse_args()
    if args.live and (not args.source_commit or not args.output or not args.published_after):
        parser.error("--live requires deployed --source-commit, --published-after and a new --output directory")
    refs, metadata, points = prepare(args.source_commit)
    checks = offline_checks(points)
    if not args.live:
        print(json.dumps(dict(mode="offline; no HTTP requests", **metadata, offline=checks), indent=2))
        return 0
    published_after = timestamp(args.published_after)
    capture = Capture(args.output)
    result = dict(schema=1, started_at=now(), published_after=args.published_after, **metadata, offline=checks, limits=dict(
        requests=MAX_REQUESTS, total_bytes=MAX_TOTAL_BYTES, response_bytes=MAX_BODY_BYTES),
        scope="public bytes, interface metadata, geometry and representative FDF headers; no browser/FPS or skill claim",
        limitations=["HTTP ranges are sampled; whole PMTiles SHA belongs to separate staged/activation receipts.",
                     "FDF bodies are not decoded; sampled header lengths and geometry counts are checked.",
                     "Cycle model_version fingerprints are not Git commits."])
    try:
        expected = json.loads(args.expected_model_versions.read_bytes()) if args.expected_model_versions else {}
        if args.expected_model_versions:
            result["expected_model_versions_sha256"] = sha(args.expected_model_versions.read_bytes())
        result["viewers"] = {r: verify_viewer(capture, r, args.source_commit, metadata["cache_revision"]) for r in REGIONS}
        result["regions"] = {r: verify_region(capture, r, metadata, points, expected, published_after) for r in REGIONS}
        verify_basemaps(capture, refs)
        result["passed"] = True
    except Exception as error:
        result.update(passed=False, error=repr(error))
    result.update(finished_at=now(), requests=capture.requests, checks=capture.checks,
                  request_count=len(capture.requests), captured_bytes=capture.bytes,
                  passed_checks=sum(c["passed"] for c in capture.checks))
    (args.output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result.get(k) for k in ("passed", "error", "request_count", "captured_bytes", "passed_checks")}, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
