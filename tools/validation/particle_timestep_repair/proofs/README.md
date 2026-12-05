# Combined implementation verification

The manifest binds 55 source files from the combined shoreline/storage repair.
The archive was extracted into a fresh directory and Cargo target on compute.
`verify_combined.py` is the executed, compute-specific launcher; its fixed paths
are provenance, not a general installer.

The retained log records formatting, strict Clippy and 227 passing Rust tests:
99 compute, 11 format and 117 math. The recorded service exited successfully,
used 131.109893 CPU seconds and peaked at 566,480,896 bytes, with a two-CPU,
6-GiB, zero-swap ceiling under the bounded research slice.

For portable reproduction, verify the source archive against the manifest,
extract into a fresh directory and target, then run `cargo fmt --all --check`,
`cargo clippy --locked --all-targets -- -D warnings` and
`cargo test --locked --release`. Offline mode needs previously cached crates.
Python, WebAssembly and notebook generation are additionally checked in the
repository CI. These are implementation checks, not field-skill measurements.
