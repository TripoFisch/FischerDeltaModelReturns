"""Replay the captured public release checks offline, without a checkout or network."""

import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tarfile
import tempfile
from urllib.parse import urljoin

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def contained(root, relative):
    path = (root / relative).resolve()
    require(path.is_relative_to(root.resolve()), "path escapes evidence root")
    return path


def verify_manifest():
    manifest = json.loads((HERE / "manifest.json").read_bytes())
    names = [row["path"] for row in manifest["files"]]
    require(len(names) == len(set(names)), "duplicate manifest path")
    for row in manifest["files"]:
        raw = contained(HERE, row["path"]).read_bytes()
        require(
            len(raw) == row["bytes"] and sha(raw) == row["sha256"],
            "changed evidence: " + row["path"],
        )
    return manifest


def integrity(folder):
    receipt = json.loads((folder / "receipt.json").read_bytes())
    for row in receipt["requests"]:
        if "raw" not in row:
            require("error" in row, "unexplained missing response")
            continue
        raw = contained(folder, row["raw"]).read_bytes()
        require(
            sha(raw) == row["sha256"] and len(raw) == row["bytes"],
            "changed captured response",
        )
    return receipt


class Replay:
    """Serve exactly the recorded requests; there is no network client."""

    def __init__(self, folder, receipt, base):
        self.folder, self.receipt, self.base = folder, receipt, base
        self.position = 0
        self.checks = []

    def get(self, path, limit, byte_range=None):
        require(self.position < len(self.receipt["requests"]), "extra replay request")
        row = self.receipt["requests"][self.position]
        self.position += 1
        require(row["url"] == urljoin(self.base, path), "request order or URL changed")
        require(
            row["requested_range"] == (list(byte_range) if byte_range else None),
            "range changed",
        )
        raw = contained(self.folder, row["raw"]).read_bytes()
        require(len(raw) <= limit, "response exceeds requested bound")
        headers = {k.lower(): v for k, v in row["headers"].items()}
        require(
            headers.get("content-encoding", "identity") == "identity",
            "encoded captured response",
        )
        if byte_range:
            match = re.fullmatch(
                r"bytes (\d+)-(\d+)/(\d+)", headers.get("content-range", "")
            )
            require(
                match is not None and row["status"] == 206, "invalid range response"
            )
            first, last, total = map(int, match.groups())
            require(
                first == byte_range[0]
                and last == min(byte_range[1], total - 1)
                and len(raw) == last - first + 1
                and total == row["range_total"],
                "range extent mismatch",
            )
        else:
            require(row["status"] == 200, "invalid complete response")
        return raw, row

    def check(self, name, condition, detail=None):
        self.checks.append({"name": name, "passed": bool(condition), "detail": detail})
        require(condition, name)


def main():
    manifest = verify_manifest()
    evidence = HERE / "evidence"
    source = evidence / "verify_regional.py"
    spec = importlib.util.spec_from_file_location("frozen_regional_verifier", source)
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    captures = {}
    with tempfile.TemporaryDirectory(prefix="sturgeon-regional-replay-") as temporary:
        root = Path(temporary)
        for name in [
            "full-live-01",
            "full-live-02",
            "phase1-live-01",
            "phase1-live-02",
        ]:
            with tarfile.open(evidence / (name + ".tar.gz")) as archive:
                archive.extractall(root, filter="data")
            captures[name] = integrity(root / name)
        receipt = captures["full-live-02"]
        require(
            manifest["source_commit"] == receipt["source_commit"],
            "manifest and captured release differ",
        )
        require(
            receipt["passed"] is True
            and receipt["helper_sha256"] == sha(source.read_bytes()),
            "wrong verifier source",
        )
        refs_raw = (evidence / "http-range-references.json").read_bytes()
        require(sha(refs_raw) == receipt["reference_sha256"], "changed map reference")
        expected_raw = (evidence / "installed-model-versions.json").read_bytes()
        require(
            sha(expected_raw) == receipt["expected_model_versions_sha256"],
            "changed installed fingerprint",
        )
        points_raw = (evidence / "geometry-field-audit.json").read_bytes()
        require(
            sha(points_raw)
            == receipt["source_hashes"][
                "tools/validation/regional_domain_repair/evidence/geometry-field-audit.json"
            ],
            "changed point controls",
        )
        replay = Replay(root / "full-live-02", receipt, verifier.BASE)
        viewers = {
            r: verifier.verify_viewer(
                replay, r, receipt["source_commit"], receipt["cache_revision"]
            )
            for r in verifier.REGIONS
        }
        regions = {
            r: verifier.verify_region(
                replay,
                r,
                receipt,
                json.loads(points_raw)["point_checks"],
                json.loads(expected_raw),
                verifier.timestamp(receipt["published_after"]),
            )
            for r in verifier.REGIONS
        }
        verifier.verify_basemaps(replay, json.loads(refs_raw))
        require(
            viewers == receipt["viewers"] and regions == receipt["regions"],
            "recomputed regional summary changed",
        )
        require(replay.checks == receipt["checks"], "recomputed checks changed")
        require(
            replay.position == receipt["request_count"] == len(receipt["requests"]),
            "unused capture",
        )
        require(
            sum(r["bytes"] for r in receipt["requests"]) == receipt["captured_bytes"],
            "byte total changed",
        )
        nightly = json.loads((evidence / "nightly-failure-20261206.json").read_bytes())
        require(
            nightly["hindcast"] is None and nightly["steps"][0]["ok"] is False,
            "nightly failure was hidden",
        )
        require(
            any(
                "display water names a reach absent" in line
                for line in nightly["steps"][0]["tail"]
            ),
            "wrong nightly failure",
        )
        return {
            "source_commit": manifest["source_commit"],
            "offline": True,
            "requests_replayed": replay.position,
            "checks_reproduced": len(replay.checks),
            "captured_bytes": receipt["captured_bytes"],
            "attempts_retained": {
                name: {"passed": r["passed"], "requests": len(r["requests"])}
                for name, r in captures.items()
            },
            "nightly_hindcast": "retained failure; repaired separately in PR266, not claimed successful by this capture",
        }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
