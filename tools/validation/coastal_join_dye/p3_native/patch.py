"""Apply an explicit cubic sampler only to a fresh isolated research checkout."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    source = args.source.resolve()
    here = Path(__file__).resolve().parent
    if (source / ".git").exists():
        raise ValueError(
            "Only a separate archived research checkout without .git may be patched"
        )
    before, diffs = {}, []

    def edit(name, changes):
        path = source / name
        old = path.read_text()
        value = old
        before[name] = sha(path)
        for find, replace in changes:
            if value.count(find) != 1:
                raise ValueError(
                    "Research patch source mismatch: " + name + " / " + find[:75]
                )
            value = value.replace(find, replace)
        path.write_text(value)
        diffs.extend(
            difflib.unified_diff(
                old.splitlines(True),
                value.splitlines(True),
                fromfile="a/" + name,
                tofile="b/" + name,
            )
        )

    edit(
        "crates/fdmr-compute/src/mesh/mod.rs",
        [
            ("mod transport;", "mod transport;\nmod cubic;"),
            (
                "    transport: Option<Vec<[f64; 2]>>,",
                "    transport: Option<Vec<[f64; 2]>>,\n    cubic: Option<cubic::Snapshot>,",
            ),
            (
                "    fields: Series,",
                "    fields: Series,\n    cubic: Option<cubic::CubicTransport>,",
            ),
            (
                "            fields: Series::default(),",
                "            fields: Series::default(),\n            cubic: None,",
            ),
            (
                "    pub fn load_day(&mut self, bytes: &[u8]) -> Result<(), FormatError> {",
                '    pub fn load_day(&mut self, bytes: &[u8]) -> Result<(), FormatError> {\n        if self.cubic.is_some() { return Err(FormatError::Invalid("load base fields before cubic transport".into())); }',
            ),
            (
                "    pub fn load_views(&mut self, bytes: &[u8]) -> Result<(), FormatError> {",
                '    pub fn load_views(&mut self, bytes: &[u8]) -> Result<(), FormatError> {\n        if self.cubic.is_some() { return Err(FormatError::Invalid("load depth views before cubic transport".into())); }',
            ),
            (
                "        if flow && self.fields.forget_before(t) {\n            self.net.invalidate();",
                "        if flow { if let Some(c) = self.cubic.as_mut() { c.forget_before(t); } }\n        if flow && self.fields.forget_before(t) {\n            self.net.invalidate();",
            ),
            (
                "    pub fn set_net_flow(&mut self, on: bool) {",
                '    /// # Panics\n    /// Research cubic transport cannot be used with tidally filtered display.\n    pub fn set_net_flow(&mut self, on: bool) {\n        assert!(!on || self.cubic.is_none(), "research cubic transport does not support tidally filtered display");',
            ),
            (
                '            transport: if fields.has("transport_psi_hi") {',
                '            cubic: match self.cubic.as_ref() { Some(c) => Some(c.snapshot(t)?), None => None },\n            transport: if fields.has("transport_psi_hi") {',
            ),
            (
                "        Sample { u, v, h, hx, hy }",
                "        let (mut u, mut v) = (u, v);\n        if let Some(q) = &now.cubic {\n            let q = cubic::at(&q[t], l);\n            if q[0] != 0.0 { u += q[0] / h; }\n            if q[1] != 0.0 { v += q[1] / h; }\n        }\n        Sample { u, v, h, hx, hy }",
            ),
            (
                "                    n\n                })",
                "                    if let Some(cubic) = &mut n.cubic {\n                        for cell in cubic { for q in cell { q[0] = -q[0]; q[1] = -q[1]; } }\n                    }\n                    n\n                })",
            ),
        ],
    )
    edit(
        "crates/fdmr-compute/src/mesh/geometry.rs",
        [
            (
                "                transport: None,",
                "                transport: None,\n                cubic: None,",
            )
        ],
    )
    edit(
        "crates/fdmr-compute/src/series.rs",
        [
            (
                "    fn transport_sample(&self, t: f64) -> Option<TransportSample<'_>> {",
                "    pub(crate) fn transport_at_indices<const N: usize>(&self, t: f64, nodes: [usize; N]) -> Option<[f64; N]> {\n        if nodes.iter().any(|&n| n >= self.elements) { return None; }\n        let sample = self.transport_sample(t)?;\n        Some(nodes.map(|n| sample.value(n)))\n    }\n\n    fn transport_sample(&self, t: f64) -> Option<TransportSample<'_>> {",
            ),
        ],
    )
    edit(
        "crates/fdmr-compute/src/mesh/adaptive.rs",
        [
            (
                "        if u.is_finite() && v.is_finite() {",
                "        if let Some(cubic) = self.cubic.as_ref() {\n            let q = cubic.sample(time, t, weights).ok_or(Unsupported::Missing)?;\n            if q[0] != 0.0 { u += q[0] / h; }\n            if q[1] != 0.0 { v += q[1] / h; }\n        }\n        if u.is_finite() && v.is_finite() {",
            ),
            (
                "        Ok(())\n    }\n\n    fn interior_walk(",
                "        if let Some(cubic) = self.cubic.as_ref() {\n            for time in [start, f64::midpoint(start, end), end] {\n                if !cubic.supported(triangle, time) { return Err(Unsupported::Missing); }\n            }\n        }\n        Ok(())\n    }\n\n    fn interior_walk(",
            ),
        ],
    )
    for local, name in [
        ("cubic.rs", "crates/fdmr-compute/src/mesh/cubic.rs"),
        ("tests.rs", "crates/fdmr-compute/src/mesh/cubic/tests.rs"),
    ]:
        path = source / name
        if path.exists():
            raise ValueError("Never overwrite an earlier research sampler")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((here / local).read_bytes())
        diffs.extend(
            difflib.unified_diff(
                [],
                path.read_text().splitlines(True),
                fromfile="/dev/null",
                tofile="b/" + name,
            )
        )
    (source / "cubic-research.patch").write_text("".join(diffs))
    (source / "cubic-patch-receipt.json").write_text(
        json.dumps(
            {
                "research_only": True,
                "patch_source_sha256": sha(__file__),
                "before": before,
                "after": {name: sha(source / name) for name in before},
                "new_sources": {
                    name: sha(source / name)
                    for name in [
                        "crates/fdmr-compute/src/mesh/cubic.rs",
                        "crates/fdmr-compute/src/mesh/cubic/tests.rs",
                    ]
                },
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
