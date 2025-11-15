# Documentation: lib.rs

## File Metadata
- **Path:** `src/stream/src/lib.rs`
- **Type:** .rs
- **Size:** 4293 characters, 130 lines
- **Language:** RS

## Original Source

```rs
// Copyright 2025 RisingWave Labs
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

#![allow(clippy::derive_partial_eq_without_eq)]
#![feature(iterator_try_collect)]
#![feature(trait_alias)]
#![feature(type_alias_impl_trait)]
#![feature(more_qualified_paths)]
#![feature(let_chains)]
#![feature(coroutines)]
#![feature(iter_from_coroutine)]
#![feature(proc_macro_hygiene)]
#![feature(stmt_expr_attributes)]
#![feature(allocator_api)]
#![feature(map_try_insert)]
#![feature(never_type)]
#![feature(btreemap_alloc)]
#![feature(error_generic_member_access)]
#![feature(btree_extract_if)]
#![feature(iter_order_by)]
#![feature(exact_size_is_empty)]
#![feature(impl_trait_in_assoc_type)]
#![feature(test)]
#![feature(btree_cursors)]
#![feature(assert_matches)]
#![feature(try_blocks)]
#![feature(result_flattening)] // required by `capture_context`

use std::sync::Arc;

use risingwave_common::config::StreamingConfig;

#[macro_use]
extern crate tracing;

pub mod cache;
pub mod common;
pub mod error;
pub mod executor;
mod from_proto;
pub mod task;
pub mod telemetry;

#[cfg(test)]
risingwave_expr_impl::enable!();

tokio::task_local! {
    pub(crate) static CONFIG: Arc<StreamingConfig>;
}

mod config {
    use risingwave_common::config::default;

    pub(crate) fn chunk_size() -> usize {
        let res = crate::CONFIG.try_with(|config| config.developer.chunk_size);
        if res.is_err() && cfg!(not(test)) {
            tracing::warn!("streaming CONFIG is not set, which is probably a bug")
        }
        res.unwrap_or_else(|_| default::developer::stream_chunk_size())
    }
}

mod consistency {
    //! This module contains global variables and methods to access the stream consistency settings.

    use std::sync::LazyLock;

    use risingwave_common::config::default;
    use risingwave_common::util::env_var::env_var_is_true;

    static INSANE_MODE: LazyLock<bool> =
        LazyLock::new(|| env_var_is_true("RW_UNSAFE_ENABLE_INSANE_MODE"));

    /// Check if the insane mode is enabled.
    pub(crate) fn insane() -> bool {
        *INSANE_MODE
    }

    /// Check if strict consistency is required.
    pub(crate) fn enable_strict_consistency() -> bool {
        let res = crate::CONFIG.try_with(|config| config.unsafe_enable_strict_consistency);
        if res.is_err() && cfg!(not(test)) {
            tracing::warn!("streaming CONFIG is not set, which is probably a bug");
        }
        res.unwrap_or_else(|_| default::streaming::unsafe_enable_strict_consistency())
    }

    /// Log an error message for breaking consistency. Must only be called in non-strict mode.
    /// The log message will be suppressed if it is called too frequently.
    macro_rules! consistency_error {
        ($($arg:tt)*) => {
            debug_assert!(!crate::consistency::enable_strict_consistency());

            use std::sync::LazyLock;
            use risingwave_common::log::LogSuppresser;

            static LOG_SUPPERSSER: LazyLock<LogSuppresser> = LazyLock::new(LogSuppresser::default);
            if let Ok(suppressed_count) = LOG_SUPPERSSER.check() {
                tracing::error!(suppressed_count, $($arg)*);
            }
        };
    }
    pub(crate) use consistency_error;

    /// Log an error message for breaking consistency, then panic if strict consistency is required.
    /// The log message will be suppressed if it is called too frequently.
    macro_rules! consistency_panic {
        ($($arg:tt)*) => {
            if crate::consistency::enable_strict_consistency() {
                tracing::error!($($arg)*);
                panic!("inconsistency happened, see error log for details");
            } else {
                crate::consistency::consistency_error!($($arg)*);
            }
        };
    }
    pub(crate) use consistency_panic;
}

```

## High-Level Overview

This file (`lib.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 130
- Total characters: 4293
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `LazyLock`
- `LogSuppresser`
- `RisingWave`
- `StreamingConfig`
- `allocator_api`
- `allow`
- `assert_matches`
- `btree_cursors`
- `btree_extract_if`
- `btreemap_alloc`
- `capture_context`
- `cfg`
- `check`
- `chunk_size`
- `consistency_error`
- `consistency_panic`
- `debug_assert`
- `derive_partial_eq_without_eq`
- `enable_strict_consistency`
- `env_var`
- `env_var_is_true`
- `error_generic_member_access`
- `exact_size_is_empty`
- `feature`
- `from_proto`
- `impl_trait_in_assoc_type`
- `insane`
- `is_err`
- `iter_from_coroutine`
- `iter_order_by`
- `iterator_try_collect`
- `let_chains`
- `macro_rules`
- `macro_use`
- `map_try_insert`
- `more_qualified_paths`
- `never_type`
- `new`
- `not`
- `proc_macro_hygiene`
- `pub`
- `result_flattening`
- `risingwave_common`
- `risingwave_expr_impl`
- `stmt_expr_attributes`
- `stream_chunk_size`
- `suppressed_count`
- `task_local`
- `trait_alias`
- `try_blocks`

_(... and 4 more)_

## Code Structure

### Functions/Methods (3 found)

- `chunk_size()`
- `insane()`
- `enable_strict_consistency()`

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
