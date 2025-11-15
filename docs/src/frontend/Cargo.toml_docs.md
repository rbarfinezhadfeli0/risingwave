# Documentation: Cargo.toml

## File Metadata
- **Path:** `src/frontend/Cargo.toml`
- **Type:** .toml
- **Size:** 3280 characters, 117 lines
- **Language:** TOML

## Original Source

```toml
[package]
name = "risingwave_frontend"
version = { workspace = true }
edition = { workspace = true }
homepage = { workspace = true }
keywords = { workspace = true }
license = { workspace = true }
repository = { workspace = true }
# See more keys and their definitions at https://doc.rust-lang.org/cargo/reference/manifest.html

[dependencies]
anyhow = "1"
arc-swap = { workspace = true }
async-recursion = "1.1.0"
async-trait = "0.1"
auto_enums = { workspace = true }
auto_impl = "1"
axum = { workspace = true }
base64 = "0.22"
bk-tree = "0.5.0"
bytes = "1"
chrono = { workspace = true }
clap = { workspace = true }
downcast-rs = "2.0"
dyn-clone = "1.0.14"
easy-ext = "1"
educe = "0.6"
either = "1"
enum-as-inner = "0.6"
fancy-regex = "0.14.0"
fixedbitset = "0.5"
futures = { version = "0.3", default-features = false, features = ["alloc"] }
futures-async-stream = { workspace = true }
iana-time-zone = "0.1"
iceberg = { workspace = true }
itertools = { workspace = true }
jsonbb = { workspace = true }
linkme = { workspace = true }
maplit = "1"
md5 = "0.7.0"
memcomparable = "0.2"
mysql_async = { version = "0.34", default-features = false, features = [
    "default",
] }
num-integer = "0.1"
parking_lot = { workspace = true }
parse-display = "0.10"
paste = "1"
petgraph = "0.8"
pgwire = { path = "../utils/pgwire" }
pin-project-lite = { workspace = true }
postgres-types = { version = "0.2.6" }
pretty-xmlish = "0.1.13"
pretty_assertions = "1"
prometheus = { version = "0.14", features = ["process"] }
prost = { workspace = true }
quick-xml = { version = "0.37", features = ["serialize"] }
rand = { version = "0.9", features = ["small_rng"] }
risingwave_batch = { workspace = true }
risingwave_common = { workspace = true }
risingwave_common_heap_profiling = { workspace = true }
risingwave_common_service = { workspace = true }
risingwave_connector = { workspace = true }
risingwave_dml = { workspace = true }
risingwave_expr = { workspace = true }
risingwave_frontend_macro = { path = "macro" }
risingwave_hummock_sdk = { workspace = true }
risingwave_pb = { workspace = true }
risingwave_rpc_client = { workspace = true }
risingwave_sqlparser = { workspace = true }
risingwave_storage = { workspace = true }
risingwave_variables = { workspace = true }
rw_futures_util = { workspace = true }
serde = { version = "1", features = ["derive"] }
serde_json = "1"
serde_yaml = "0.9"
sha2 = "0.10.7"
smallvec = { workspace = true, features = ["serde"] }
speedate = "0.15.0"
tempfile = "3"
thiserror = "2"
thiserror-ext = { workspace = true }
tokio = { version = "0.2", package = "madsim-tokio", features = [
    "rt",
    "rt-multi-thread",
    "sync",
    "macros",
    "time",
    "signal",
    "fs",
] }
tokio-postgres = "0.7"
tokio-stream = { workspace = true }
tonic = { workspace = true }
tower = { version = "0.5", features = ["util", "load-shed"] }
tower-http = { version = "0.6", features = [
  "add-extension",
  "cors",
  "compression-gzip",
] }
tracing = "0.1"
url = "2.5.0"
uuid = "1"

[target.'cfg(not(madsim))'.dependencies]
workspace-hack = { path = "../workspace-hack" }

[dev-dependencies]
assert_matches = "1"
expect-test = "1"
risingwave_batch_executors = { workspace = true }
risingwave_expr_impl = { workspace = true }
tempfile = "3"

[lints]
workspace = true

```

## High-Level Overview

This file (`Cargo.toml`) is part of the RisingWave repository.

### TOML Configuration

This is a TOML configuration file. TOML is a minimal configuration file format.

## Detailed Analysis

### File Statistics
- Total lines: 117
- Total characters: 3280
- Identifiers found: 29

### Extracted Identifiers

The following 29 identifiers were extracted from this file:

- `assert_matches`
- `auto_enums`
- `auto_impl`
- `cfg`
- `mysql_async`
- `not`
- `parking_lot`
- `pretty_assertions`
- `risingwave_batch`
- `risingwave_batch_executors`
- `risingwave_common`
- `risingwave_common_heap_profiling`
- `risingwave_common_service`
- `risingwave_connector`
- `risingwave_dml`
- `risingwave_expr`
- `risingwave_expr_impl`
- `risingwave_frontend`
- `risingwave_frontend_macro`
- `risingwave_hummock_sdk`
- `risingwave_pb`
- `risingwave_rpc_client`
- `risingwave_sqlparser`
- `risingwave_storage`
- `risingwave_variables`
- `rw_futures_util`
- `serde_json`
- `serde_yaml`
- `small_rng`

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
