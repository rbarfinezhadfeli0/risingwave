# Documentation: hash_join.rs

## File Metadata
- **Path:** `src/batch/executors/benches/hash_join.rs`
- **Type:** .rs
- **Size:** 3351 characters, 108 lines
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

pub mod utils;

use criterion::{Criterion, criterion_group, criterion_main};
use risingwave_batch::monitor::BatchSpillMetrics;
use risingwave_batch::task::ShutdownToken;
use risingwave_batch_executors::executor::test_utils::{MockExecutor, gen_projected_data};
use risingwave_batch_executors::executor::{BoxedExecutor, JoinType};
use risingwave_batch_executors::hash_join::HashJoinExecutor;
use risingwave_common::catalog::schema_test_utils::field_n;
use risingwave_common::memory::MemoryContext;
use risingwave_common::types::DataType;
use risingwave_common::{enable_jemalloc, hash};
use risingwave_expr::expr::build_from_pretty;
use utils::bench_join;

enable_jemalloc!();

fn create_hash_join_executor(
    join_type: JoinType,
    with_cond: bool,
    left_chunk_size: usize,
    left_chunk_num: usize,
    right_chunk_size: usize,
    right_chunk_num: usize,
) -> BoxedExecutor {
    const CHUNK_SIZE: usize = 1024;

    let left_input = gen_projected_data(
        left_chunk_size,
        left_chunk_num,
        build_from_pretty("(modulus:int8 $0:int8 123:int8)"),
    );
    let right_input = gen_projected_data(
        right_chunk_size,
        right_chunk_num,
        build_from_pretty("(modulus:int8 $0:int8 456:int8)"),
    );

    let mut left_child = Box::new(MockExecutor::new(field_n::<1>(DataType::Int64)));
    left_input.into_iter().for_each(|c| left_child.add(c));

    let mut right_child = Box::new(MockExecutor::new(field_n::<1>(DataType::Int64)));
    right_input.into_iter().for_each(|c| right_child.add(c));

    let output_indices = match join_type {
        JoinType::LeftSemi | JoinType::LeftAnti => vec![0],
        JoinType::RightSemi | JoinType::RightAnti => vec![0],
        _ => vec![0, 1],
    };

    let cond = with_cond.then(|| build_from_pretty("(greater_than:int8 $0:int8 100:int8)").into());

    Box::new(HashJoinExecutor::<hash::Key64>::new(
        join_type,
        output_indices,
        left_child,
        right_child,
        vec![0],
        vec![0],
        vec![false],
        cond,
        "HashJoinExecutor".into(),
        CHUNK_SIZE,
        None,
        None,
        BatchSpillMetrics::for_test(),
        ShutdownToken::empty(),
        MemoryContext::none(),
    ))
}

fn bench_hash_join(c: &mut Criterion) {
    let with_conds = vec![false, true];
    let join_types = vec![
        JoinType::Inner,
        JoinType::LeftOuter,
        JoinType::LeftSemi,
        JoinType::LeftAnti,
        JoinType::RightOuter,
        JoinType::RightSemi,
        JoinType::RightAnti,
    ];
    bench_join(
        c,
        "HashJoinExecutor",
        with_conds,
        join_types,
        create_hash_join_executor,
    );
}

criterion_group!(benches, bench_hash_join);
criterion_main!(benches);

```

## High-Level Overview

This file (`hash_join.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 108
- Total characters: 3351
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `BatchSpillMetrics`
- `BoxedExecutor`
- `DataType`
- `HashJoinExecutor`
- `JoinType`
- `LeftAnti`
- `LeftOuter`
- `LeftSemi`
- `MemoryContext`
- `MockExecutor`
- `RightAnti`
- `RightOuter`
- `RightSemi`
- `RisingWave`
- `ShutdownToken`
- `add`
- `bench_hash_join`
- `bench_join`
- `build_from_pretty`
- `create_hash_join_executor`
- `criterion_group`
- `criterion_main`
- `empty`
- `enable_jemalloc`
- `field_n`
- `for_each`
- `for_test`
- `gen_projected_data`
- `greater_than`
- `hash_join`
- `into`
- `into_iter`
- `join_type`
- `join_types`
- `left_child`
- `left_chunk_num`
- `left_chunk_size`
- `left_input`
- `new`
- `none`
- `output_indices`
- `right_child`
- `right_chunk_num`
- `right_chunk_size`
- `right_input`
- `risingwave_batch`
- `risingwave_batch_executors`
- `risingwave_common`
- `risingwave_expr`
- `schema_test_utils`

_(... and 4 more)_

## Code Structure

### Functions/Methods (2 found)

- `create_hash_join_executor()`
- `bench_hash_join()`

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
