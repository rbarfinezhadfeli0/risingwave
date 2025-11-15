# Documentation: bench_merge_iter.rs

## File Metadata
- **Path:** `src/storage/benches/bench_merge_iter.rs`
- **Type:** .rs
- **Size:** 5327 characters, 157 lines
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

use std::cell::RefCell;
use std::collections::BTreeMap;
use std::sync::Arc;

use bytes::Bytes;
use criterion::{BenchmarkId, Criterion, criterion_group, criterion_main};
use futures::executor::block_on;
use risingwave_hummock_sdk::key::TableKey;
use risingwave_storage::compaction_catalog_manager::CompactionCatalogAgent;
use risingwave_storage::hummock::iterator::{
    Forward, HummockIterator, HummockIteratorUnion, MergeIterator,
    NonPkPrefixSkipWatermarkIterator, NonPkPrefixSkipWatermarkState, PkPrefixSkipWatermarkIterator,
    PkPrefixSkipWatermarkState,
};
use risingwave_storage::hummock::shared_buffer::shared_buffer_batch::{
    SharedBufferBatch, SharedBufferBatchIterator, SharedBufferValue,
};

fn gen_interleave_shared_buffer_batch_iter(
    batch_size: usize,
    batch_count: usize,
) -> Vec<SharedBufferBatchIterator<Forward>> {
    let mut iterators = Vec::new();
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
        let batch = SharedBufferBatch::for_test(batch_data, 2333, Default::default());
        iterators.push(batch.into_forward_iter());
    }
    iterators
}

#[allow(clippy::type_complexity)]
fn gen_interleave_shared_buffer_batch_enum_iter(
    batch_size: usize,
    batch_count: usize,
) -> Vec<
    HummockIteratorUnion<
        Forward,
        SharedBufferBatchIterator<Forward>,
        SharedBufferBatchIterator<Forward>,
        SharedBufferBatchIterator<Forward>,
        SharedBufferBatchIterator<Forward>,
    >,
> {
    let mut iterators = Vec::new();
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
        let batch = SharedBufferBatch::for_test(batch_data, 2333, Default::default());
        match i % 4 {
            0 => iterators.push(HummockIteratorUnion::First(batch.into_forward_iter())),
            1 => iterators.push(HummockIteratorUnion::Second(batch.into_forward_iter())),
            2 => iterators.push(HummockIteratorUnion::Third(batch.into_forward_iter())),
            3 => iterators.push(HummockIteratorUnion::Fourth(batch.into_forward_iter())),
            _ => unreachable!(),
        };
    }
    iterators
}

fn run_iter<I: HummockIterator<Direction = Forward>>(iter_ref: &RefCell<I>, total_count: usize) {
    let mut iter = iter_ref.borrow_mut();
    block_on(iter.rewind()).unwrap();
    let mut count = 0;
    while iter.is_valid() {
        count += 1;
        block_on(iter.next()).unwrap();
    }
    assert_eq!(total_count, count);
}

fn criterion_benchmark(c: &mut Criterion) {
    let merge_iter = RefCell::new(MergeIterator::new(gen_interleave_shared_buffer_batch_iter(
        10000, 100,
    )));
    c.bench_with_input(
        BenchmarkId::new("bench-merge-iter", "unordered"),
        &merge_iter,
        |b, iter_ref| {
            b.iter(|| {
                run_iter(iter_ref, 100 * 10000);
            });
        },
    );

    let combine_iter = {
        let iter = PkPrefixSkipWatermarkIterator::new(
            MergeIterator::new(gen_interleave_shared_buffer_batch_iter(10000, 100)),
            PkPrefixSkipWatermarkState::new(BTreeMap::new()),
        );

        NonPkPrefixSkipWatermarkIterator::new(
            iter,
            NonPkPrefixSkipWatermarkState::new(
                BTreeMap::new(),
                Arc::new(CompactionCatalogAgent::dummy()),
            ),
        )
    };

    let merge_iter = RefCell::new(combine_iter);
    c.bench_with_input(
        BenchmarkId::new("bench-merge-iter-skip-empty-watermark", "unordered"),
        &merge_iter,
        |b, iter_ref| {
            b.iter(|| {
                run_iter(iter_ref, 100 * 10000);
            });
        },
    );

    let merge_iter = RefCell::new(MergeIterator::new(
        gen_interleave_shared_buffer_batch_enum_iter(10000, 100),
    ));
    c.bench_with_input(
        BenchmarkId::new("bench-enum-merge-iter", "unordered"),
        &merge_iter,
        |b, iter_ref| {
            b.iter(|| {
                run_iter(iter_ref, 100 * 10000);
            });
        },
    );
}

criterion_group!(benches, criterion_benchmark);
criterion_main!(benches);

```

## High-Level Overview

This file (`bench_merge_iter.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 157
- Total characters: 5327
- Identifiers found: 57

### Extracted Identifiers

The following 57 identifiers were extracted from this file:

- `BenchmarkId`
- `CompactionCatalogAgent`
- `First`
- `Fourth`
- `HummockIterator`
- `HummockIteratorUnion`
- `Insert`
- `MergeIterator`
- `NonPkPrefixSkipWatermarkIterator`
- `NonPkPrefixSkipWatermarkState`
- `PkPrefixSkipWatermarkIterator`
- `PkPrefixSkipWatermarkState`
- `RefCell`
- `RisingWave`
- `Second`
- `SharedBufferBatch`
- `SharedBufferBatchIterator`
- `SharedBufferValue`
- `TableKey`
- `Third`
- `allow`
- `as_bytes`
- `assert_eq`
- `batch_count`
- `batch_data`
- `batch_size`
- `bench_with_input`
- `block_on`
- `borrow_mut`
- `combine_iter`
- `compaction_catalog_manager`
- `copy_from_slice`
- `criterion_benchmark`
- `criterion_group`
- `criterion_main`
- `default`
- `dummy`
- `for_test`
- `gen_interleave_shared_buffer_batch_enum_iter`
- `gen_interleave_shared_buffer_batch_iter`
- `into_forward_iter`
- `is_valid`
- `iter`
- `iter_ref`
- `merge_iter`
- `new`
- `next`
- `push`
- `rewind`
- `risingwave_hummock_sdk`

_(... and 7 more)_

## Code Structure

### Functions/Methods (4 found)

- `gen_interleave_shared_buffer_batch_iter()`
- `gen_interleave_shared_buffer_batch_enum_iter()`
- `run_iter()`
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
