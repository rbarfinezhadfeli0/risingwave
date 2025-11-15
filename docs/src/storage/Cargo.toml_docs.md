# Documentation: Cargo.toml

## File Metadata
- **Path:** `src/storage/Cargo.toml`
- **Type:** .toml
- **Size:** 3977 characters, 151 lines
- **Language:** TOML

## Original Source

```toml
[package]
name = "risingwave_storage"
version = { workspace = true }
edition = { workspace = true }
homepage = { workspace = true }
keywords = { workspace = true }
license = { workspace = true }
repository = { workspace = true }

[dependencies]
anyhow = "1"
arc-swap = { workspace = true }
async-trait = "0.1"
auto_enums = { workspace = true }
await-tree = { workspace = true }
bergloom-core = { git = "https://github.com/nimtable/BergLoom.git", rev = "88cafc208ee7a90d1f0c2a72078de05172801e73" }
bytes = { version = "1", features = ["serde"] }
dyn-clone = "1.0.14"
either = "1"
enum-as-inner = "0.6"
fail = "0.5"
foyer = { workspace = true }
futures = { version = "0.3", default-features = false, features = ["alloc"] }
futures-async-stream = { workspace = true }
hex = "0.4"
iceberg = { workspace = true }
itertools = { workspace = true }
libc = "0.2"
lz4 = "1.28.0"
memcomparable = "0.2"
mixtrics = { workspace = true }
moka = { version = "0.12.0", features = ["future", "sync"] }
more-asserts = "0.3"
num-integer = "0.1"
parking_lot = { workspace = true }
prometheus = { version = "0.14", features = ["process"] }
prost = { workspace = true }
rand = { workspace = true }
risingwave_backup = { workspace = true }
risingwave_common = { workspace = true }
risingwave_common_estimate_size = { workspace = true }
risingwave_common_service = { workspace = true }
risingwave_connector = { workspace = true }
risingwave_expr = { workspace = true }
risingwave_hummock_sdk = { workspace = true }
risingwave_hummock_trace = { workspace = true }
risingwave_object_store = { workspace = true }
risingwave_pb = { workspace = true }
risingwave_rpc_client = { workspace = true }
scopeguard = "1"
serde = { version = "1", features = ["derive"] }
serde_bytes = "0.11"
sled = "0.34.7"
spin = "0.10"
sync-point = { path = "../utils/sync-point" }
tempfile = "3"
thiserror = "2"
thiserror-ext = { workspace = true }
# tikv-client = { git = "https://github.com/tikv/client-rust", rev = "5714b2", optional = true }
tokio = { version = "0.2", package = "madsim-tokio", features = [
    "fs",
    "rt",
    "rt-multi-thread",
    "sync",
    "macros",
    "time",
    "signal",
] }
tokio-retry = "0.3"
tonic = { workspace = true }
tracing = "0.1"
xorf = "0.11.0"
xxhash-rust = { version = "0.8.7", features = ["xxh32", "xxh64"] }
zstd = { version = "0.13", default-features = false }

[target.'cfg(target_os = "linux")'.dependencies]
procfs = { version = "0.17", default-features = false }
libc = "0.2"
nix = { version = "0.30", features = ["fs", "mman"] }

[target.'cfg(target_os = "macos")'.dependencies]
darwin-libproc = { git = "https://github.com/risingwavelabs/darwin-libproc.git", rev = "a502be24bd0971463f5bcbfe035a248d8ba503b7" }
libc = "0.2.148"
mach2 = "0.4"

[target.'cfg(not(madsim))'.dependencies]
workspace-hack = { path = "../workspace-hack" }

[dev-dependencies]
bincode = "1"
criterion = { workspace = true, features = ["async_futures", "async_tokio"] }
expect-test = "1"
risingwave_hummock_sdk = { workspace = true, features = ["test"] }
risingwave_test_runner = { workspace = true }
uuid = { version = "1", features = ["v4"] }

[target.'cfg(target_os = "linux")'.dev-dependencies]
fiemap = "0.1.1"

[features]
# rocksdb-local = ["rocksdb"]
# tikv = ["tikv-client"]
test = ["risingwave_hummock_sdk/test"]
failpoints = ["fail/failpoints"]
hm-trace = []

[[bench]]
name = "bench_block_iter"
harness = false
# Enable debug if you want to generate flamegraph.
# debug = true

[[bench]]
name = "bench_block_cache"
harness = false

[[bench]]
name = "bench_merge_iter"
harness = false

[[bench]]
name = "bench_fs_operation"
harness = false

[[bench]]
name = "bench_compression"
harness = false

[[bench]]
name = "bench_compactor"
harness = false

[[bench]]
name = "bench_multi_builder"
harness = false

[[bench]]
name = "bench_row"
harness = false

[[bench]]
name = "bench_imm_compact"
harness = false

[[bench]]
name = "bench_table_watermarks"
harness = false

[lints]
workspace = true

```

## High-Level Overview

This file (`Cargo.toml`) is part of the RisingWave repository.

### TOML Configuration

This is a TOML configuration file. TOML is a minimal configuration file format.

## Detailed Analysis

### File Statistics
- Total lines: 151
- Total characters: 3977
- Identifiers found: 32

### Extracted Identifiers

The following 32 identifiers were extracted from this file:

- `BergLoom`
- `async_futures`
- `async_tokio`
- `auto_enums`
- `bench_block_cache`
- `bench_block_iter`
- `bench_compactor`
- `bench_compression`
- `bench_fs_operation`
- `bench_imm_compact`
- `bench_merge_iter`
- `bench_multi_builder`
- `bench_row`
- `bench_table_watermarks`
- `cfg`
- `not`
- `parking_lot`
- `risingwave_backup`
- `risingwave_common`
- `risingwave_common_estimate_size`
- `risingwave_common_service`
- `risingwave_connector`
- `risingwave_expr`
- `risingwave_hummock_sdk`
- `risingwave_hummock_trace`
- `risingwave_object_store`
- `risingwave_pb`
- `risingwave_rpc_client`
- `risingwave_storage`
- `risingwave_test_runner`
- `serde_bytes`
- `target_os`

## Code Structure


## Usage Notes

This file is part of the RisingWave distributed SQL database system. For specific usage:

1. Review the code comments within the source
2. Check related files in the same directory
3. Refer to the repository documentation

## Related Files

See the folder index for related files in the same directory.

## Testing

Refer to the repository's test suite for testing this component. Tests may be located in:
- `tests/` directory
- Inline tests (for Rust files: `#[cfg(test)]` modules)
- Separate test files following the language's conventions

---

*Generated by Repo Book Generator v1.0.0*
