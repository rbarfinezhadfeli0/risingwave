# Documentation: mod.rs

## File Metadata
- **Path:** `src/batch/executors/benches/utils/mod.rs`
- **Type:** .rs
- **Size:** 3076 characters, 86 lines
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

use criterion::{BatchSize, BenchmarkId, Criterion, black_box};
use futures::StreamExt;
use risingwave_batch_executors::test_utils::{MockExecutor, gen_data};
use risingwave_batch_executors::{BoxedExecutor, JoinType};
use risingwave_common::catalog::{Field, Schema};
use risingwave_common::types::DataType;
use tokio::runtime::Runtime;

pub fn bench_join(
    c: &mut Criterion,
    join_name: &str,
    with_conds: Vec<bool>,
    join_types: Vec<JoinType>,
    create_join_executor: fn(JoinType, bool, usize, usize, usize, usize) -> BoxedExecutor,
) {
    const LEFT_SIZE: usize = 2 * 1024;
    const RIGHT_SIZE: usize = 2 * 1024;
    let rt = Runtime::new().unwrap();
    for with_cond in with_conds {
        for join_type in join_types.clone() {
            for chunk_size in &[32, 128, 512, 1024] {
                c.bench_with_input(
                    BenchmarkId::new(
                        join_name,
                        format!("{}({:?})(join: {})", chunk_size, join_type, with_cond),
                    ),
                    chunk_size,
                    |b, &chunk_size| {
                        let left_chunk_num = LEFT_SIZE / chunk_size;
                        let right_chunk_num = RIGHT_SIZE / chunk_size;
                        b.to_async(&rt).iter_batched(
                            || {
                                create_join_executor(
                                    join_type,
                                    with_cond,
                                    chunk_size,
                                    left_chunk_num,
                                    chunk_size,
                                    right_chunk_num,
                                )
                            },
                            execute_executor,
                            BatchSize::SmallInput,
                        );
                    },
                );
            }
        }
    }
}

pub async fn execute_executor(executor: BoxedExecutor) {
    let mut stream = executor.execute();
    while let Some(ret) = stream.next().await {
        _ = black_box(ret.unwrap());
    }
}

pub fn create_input(
    input_types: &[DataType],
    chunk_size: usize,
    chunk_num: usize,
) -> BoxedExecutor {
    let mut input = MockExecutor::new(Schema {
        fields: input_types.iter().cloned().map(Field::unnamed).collect(),
    });
    for c in gen_data(chunk_size, chunk_num, input_types) {
        input.add(c);
    }
    Box::new(input)
}

```

## High-Level Overview

This file (`mod.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 86
- Total characters: 3076
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `BatchSize`
- `BenchmarkId`
- `BoxedExecutor`
- `DataType`
- `JoinType`
- `MockExecutor`
- `RisingWave`
- `SmallInput`
- `Some`
- `StreamExt`
- `add`
- `bench_join`
- `bench_with_input`
- `black_box`
- `chunk_num`
- `chunk_size`
- `clone`
- `cloned`
- `collect`
- `create_input`
- `create_join_executor`
- `execute`
- `execute_executor`
- `gen_data`
- `input_types`
- `iter`
- `iter_batched`
- `join_name`
- `join_type`
- `join_types`
- `left_chunk_num`
- `map`
- `new`
- `next`
- `right_chunk_num`
- `risingwave_batch_executors`
- `risingwave_common`
- `test_utils`
- `to_async`
- `unwrap`
- `with_cond`
- `with_conds`

## Code Structure

### Functions/Methods (3 found)

- `bench_join()`
- `execute_executor()`
- `create_input()`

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
