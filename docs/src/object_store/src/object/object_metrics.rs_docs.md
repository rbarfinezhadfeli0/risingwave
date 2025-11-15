# Documentation: object_metrics.rs

## File Metadata
- **Path:** `src/object_store/src/object/object_metrics.rs`
- **Type:** .rs
- **Size:** 3991 characters, 115 lines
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

use std::sync::LazyLock;

use prometheus::core::{AtomicU64, GenericCounter, GenericCounterVec};
use prometheus::{
    HistogramVec, Registry, exponential_buckets, histogram_opts,
    register_histogram_vec_with_registry, register_int_counter_vec_with_registry,
    register_int_counter_with_registry,
};
use risingwave_common::monitor::GLOBAL_METRICS_REGISTRY;

pub static GLOBAL_OBJECT_STORE_METRICS: LazyLock<ObjectStoreMetrics> =
    LazyLock::new(|| ObjectStoreMetrics::new(&GLOBAL_METRICS_REGISTRY));

#[derive(Clone)]
pub struct ObjectStoreMetrics {
    pub write_bytes: GenericCounter<AtomicU64>,
    pub read_bytes: GenericCounter<AtomicU64>,
    pub operation_latency: HistogramVec,
    pub operation_size: HistogramVec,
    pub failure_count: GenericCounterVec<AtomicU64>,
    pub request_retry_count: GenericCounterVec<AtomicU64>,
}

impl ObjectStoreMetrics {
    fn new(registry: &Registry) -> Self {
        let read_bytes = register_int_counter_with_registry!(
            "object_store_read_bytes",
            "Total bytes of requests read from object store",
            registry
        )
        .unwrap();
        let write_bytes = register_int_counter_with_registry!(
            "object_store_write_bytes",
            "Total bytes of requests read from object store",
            registry
        )
        .unwrap();

        let latency_opts = histogram_opts!(
            "object_store_operation_latency",
            "Total latency of operation on object store",
            exponential_buckets(0.001, 2.0, 22).unwrap(), // max 209s
        );
        let operation_latency =
            register_histogram_vec_with_registry!(latency_opts, &["media_type", "type"], registry)
                .unwrap();
        let mut buckets = vec![];
        for i in 0..4 {
            buckets.push((4096 << (i * 2)) as f64);
        }
        for i in 0..4 {
            buckets.push((4096 << (i + 10)) as f64);
        }
        let mut step = *buckets.last().unwrap(); // 32MB
        for _ in 0..4 {
            let base = *buckets.last().unwrap() + step;
            for i in 0..4 {
                buckets.push(base + step * i as f64);
            }
            step *= 2.0;
        }
        let bytes_opts = histogram_opts!(
            "object_store_operation_bytes",
            "Size of operation result on object store",
            buckets, // max 1952MB
        );
        let operation_size =
            register_histogram_vec_with_registry!(bytes_opts, &["type"], registry).unwrap();

        let failure_count = register_int_counter_vec_with_registry!(
            "object_store_failure_count",
            "The number of failures of object store operations",
            &["type"],
            registry
        )
        .unwrap();

        let request_retry_count = register_int_counter_vec_with_registry!(
            "object_store_request_retry_count",
            "The number of retry times of object store request",
            &["type"],
            registry
        )
        .unwrap();

        Self {
            write_bytes,
            read_bytes,
            operation_latency,
            operation_size,
            failure_count,
            request_retry_count,
        }
    }

    /// Creates a new `HummockStateStoreMetrics` instance used in tests or other places.
    pub fn unused() -> Self {
        GLOBAL_OBJECT_STORE_METRICS.clone()
    }
}

```

## High-Level Overview

This file (`object_metrics.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 115
- Total characters: 3991
- Identifiers found: 35

### Extracted Identifiers

The following 35 identifiers were extracted from this file:

- `GenericCounter`
- `GenericCounterVec`
- `HistogramVec`
- `HummockStateStoreMetrics`
- `LazyLock`
- `ObjectStoreMetrics`
- `RisingWave`
- `bytes_opts`
- `clone`
- `derive`
- `exponential_buckets`
- `failure_count`
- `histogram_opts`
- `last`
- `latency_opts`
- `media_type`
- `new`
- `object_store_failure_count`
- `object_store_operation_bytes`
- `object_store_operation_latency`
- `object_store_read_bytes`
- `object_store_request_retry_count`
- `object_store_write_bytes`
- `operation_latency`
- `operation_size`
- `push`
- `read_bytes`
- `register_histogram_vec_with_registry`
- `register_int_counter_vec_with_registry`
- `register_int_counter_with_registry`
- `request_retry_count`
- `risingwave_common`
- `unused`
- `unwrap`
- `write_bytes`

## Code Structure

### Functions/Methods (2 found)

- `new()`
- `unused()`

### Types/Classes (1 found)

- `ObjectStoreMetrics`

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
