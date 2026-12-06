"""Offline regression for the deployed Vite shared-chunk layout; no network."""
import json
from pathlib import Path
import unittest

import verify_regional as verify

COMMIT = "4" * 40
REVISION = "coverage-20261206-1"


class FixtureCapture:
    def __init__(self, *, corrupt=False, direct=True):
        entry = b'import{x as y}from"./timeline-ab12.js";y();' if direct else b"const noImports=1;"
        chunk = b'const revision="coverage-20261206-1";export{revision as x};'
        release = {"schema": 1, "main_verification": {"source_commit": COMMIT}, "files": {
            "assets/main-cd34.js": verify.sha(entry), "assets/timeline-ab12.js": verify.sha(chunk)}}
        self.bodies = {
            "sample/.release.json": json.dumps(release).encode(),
            "sample/": b'<script type="module" src="./assets/main-cd34.js"></script>',
            "sample/assets/main-cd34.js": entry,
            "sample/assets/timeline-ab12.js": chunk + (b"corruption" if corrupt else b""),
        }
        self.paths = []

    def get(self, path, limit):
        self.paths.append(path)
        data = self.bodies[path]
        verify.require(len(data) <= limit, "fixture exceeds bound")
        return data, {}

    def check(self, name, condition, detail=None):
        verify.require(condition, name)


class ViewerChunks(unittest.TestCase):
    def test_direct_shared_chunk_with_exact_manifest_hash(self):
        fixture = FixtureCapture()
        result = verify.verify_viewer(fixture, "sample", COMMIT, REVISION)
        self.assertEqual(len(fixture.paths), 4)
        self.assertTrue(result["checked_direct_chunks"][0]["contains_revision"])
        self.assertEqual(result["entry_sha256"], verify.sha(fixture.bodies["sample/assets/main-cd34.js"]))

    def test_token_does_not_override_corrupt_chunk_hash(self):
        with self.assertRaisesRegex(ValueError, "imported JavaScript exact build bytes"):
            verify.verify_viewer(FixtureCapture(corrupt=True), "sample", COMMIT, REVISION)

    def test_unimported_manifest_chunk_cannot_supply_token(self):
        fixture = FixtureCapture(direct=False)
        with self.assertRaisesRegex(ValueError, "stable basemap query token"):
            verify.verify_viewer(fixture, "sample", COMMIT, REVISION)
        self.assertEqual(len(fixture.paths), 3)


class NamedFields(unittest.TestCase):
    """Actual retained network headers place depth before ri_e; index reverses them."""
    def run_fields(self, *, units=None, change_index=None):
        root = Path(__file__).parent / "full-live-01"
        index = json.loads((root / "raw/15.json").read_bytes())
        reach = next(r for r in index["reaches"] if r["id"] == "tidal")
        reach["time"]["days"] = ["2026-11-24"]
        if change_index:
            reach["quality_fields"] = change_index
        geo = json.loads((root / "raw/17.json").read_bytes())
        receipt = json.loads((root / "receipt.json").read_bytes())
        class Headers:
            def get(self, path, limit, byte_range):
                i = 18 if path.endswith(".quality.fdf") else 17
                row = receipt["requests"][i]
                raw = (root / row["raw"]).read_bytes()
                if units and path.endswith(".quality.fdf"):
                    raw = raw.replace(b"psu", units)
                return raw, {"range_total": row["range_total"]}

            def check(self, name, condition, detail=None):
                verify.require(condition, name)
        return verify.verify_fields(Headers(), "test/", index, reach, geo)

    def test_actual_named_descriptor_order_is_valid(self):
        self.assertEqual(len(self.run_fields()), 2)

    def test_wrong_units_rejected(self):
        with self.assertRaisesRegex(ValueError, "shape and fields"):
            self.run_fields(units=b"ppt")

    def test_missing_extra_duplicate_names_rejected(self):
        for fields in (["salinity", "depth"], ["salinity", "depth", "ri_e", "temperature"],
                       ["salinity", "depth", "ri_e", "depth"]):
            with self.subTest(fields=fields), self.assertRaisesRegex(ValueError, "shape and fields"):
                self.run_fields(change_index=fields)


if __name__ == "__main__":
    unittest.main()
