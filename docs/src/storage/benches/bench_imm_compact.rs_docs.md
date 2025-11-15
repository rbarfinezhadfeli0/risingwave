# Documentation: bench_imm_compact.rs

## File Metadata
- **Path:** `src/storage/benches/bench_imm_compact.rs`
- **Type:** .rs
- **Size:** 3046 characters, 85 lines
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

use bytes::Bytes;
use criterion::async_executor::FuturesExecutor;
use criterion::{BenchmarkId, Criterion, criterion_group, criterion_main};
use risingwave_common::catalog::TableId;
use risingwave_hummock_sdk::key::TableKey;
use risingwave_storage::hummock::compactor::merge_imms_in_memory;
use risingwave_storage::hummock::shared_buffer::shared_buffer_batch::{
    SharedBufferBatch, SharedBufferValue,
};

fn gen_interleave_shared_buffer_batch(
    batch_size: usize,
    batch_count: usize,
    epoch: u64,
) -> Vec<SharedBufferBatch> {
    let mut batches = Vec::new();
    for i in 0..batch_count {
        let mut batch_data = vec![];
        for j in 0..batch_size {
            batch_data.push((
                TableKey(Bytes::copy_from_slice(
                    format!("test_key_{:08}", j * batch_count + i).as_bytes(),
                )),
                SharedBufferValue::Insert(Bytes::copy_from_slice("value".as_bytes())),
            ));
        }
        let batch = SharedBufferBatch::for_test(batch_data, epoch, Default::default());
        batches.push(batch);
    }
    batches.reverse();
    batches
}

fn criterion_benchmark(c: &mut Criterion) {
    let batches = gen_interleave_shared_buffer_batch(10000, 100, 100);
    c.bench_with_input(
        BenchmarkId::new("bench-imm-merge", "single-epoch"),
        &batches,
        |b, batches| {
            b.to_async(FuturesExecutor).iter(|| async {
                let imm = merge_imms_in_memory(TableId::default(), batches.clone(), None).await;
                assert_eq!(imm.key_count(), 10000 * 100);
                assert_eq!(imm.value_count(), 10000 * 100);
            })
        },
    );

    let mut later_batches = gen_interleave_shared_buffer_batch(2000, 100, 600);

    for i in 1..5 {
        let mut batches = gen_interleave_shared_buffer_batch(2000, 100, 600 - i * 100);
        batches.extend(later_batches);
        later_batches = batches;
    }

    c.bench_with_input(
        BenchmarkId::new("bench-imm-merge", "multi-epoch"),
        &later_batches,
        |b, batches| {
            b.to_async(FuturesExecutor).iter(|| async {
                let imm = merge_imms_in_memory(TableId::default(), batches.clone(), None).await;
                assert_eq!(imm.key_count(), 2000 * 100);
                assert_eq!(imm.value_count(), 2000 * 100 * 5);
            })
        },
    );
}

criterion_group!(benches, criterion_benchmark);
criterion_main!(benches);

```

## High-Level Overview

This file (`bench_imm_compact.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 85
- Total characters: 3046
- Identifiers found: 38

### Extracted Identifiers

The following 38 identifiers were extracted from this file:

- `BenchmarkId`
- `FuturesExecutor`
- `Insert`
- `RisingWave`
- `SharedBufferBatch`
- `SharedBufferValue`
- `TableId`
- `TableKey`
- `as_bytes`
- `assert_eq`
- `async_executor`
- `batch_count`
- `batch_data`
- `batch_size`
- `bench_with_input`
- `clone`
- `copy_from_slice`
- `criterion_benchmark`
- `criterion_group`
- `criterion_main`
- `default`
- `extend`
- `for_test`
- `gen_interleave_shared_buffer_batch`
- `iter`
- `key_count`
- `later_batches`
- `merge_imms_in_memory`
- `new`
- `push`
- `reverse`
- `risingwave_common`
- `risingwave_hummock_sdk`
- `risingwave_storage`
- `shared_buffer`
- `shared_buffer_batch`
- `to_async`
- `value_count`

## Code Structure

### Functions/Methods (2 found)

- `gen_interleave_shared_buffer_batch()`
- `criterion_benchmark()`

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
