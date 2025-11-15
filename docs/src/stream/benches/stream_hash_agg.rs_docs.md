# Documentation: stream_hash_agg.rs

## File Metadata
- **Path:** `src/stream/benches/stream_hash_agg.rs`
- **Type:** .rs
- **Size:** 5629 characters, 160 lines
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

use criterion::{BatchSize, Criterion, black_box, criterion_group, criterion_main};
use futures::StreamExt;
use futures::executor::block_on;
use risingwave_common::array::StreamChunk;
use risingwave_common::catalog::{Field, Schema};
use risingwave_common::field_generator::VarcharProperty;
use risingwave_common::test_prelude::StreamChunkTestExt;
use risingwave_common::types::DataType;
use risingwave_common::util::epoch::test_epoch;
use risingwave_expr::aggregate::AggCall;
use risingwave_expr::expr::*;
use risingwave_storage::StateStore;
use risingwave_storage::memory::MemoryStateStore;
use risingwave_stream::executor::test_utils::agg_executor::new_boxed_hash_agg_executor;
use risingwave_stream::executor::test_utils::*;
use risingwave_stream::executor::{Executor, PkIndices};
use tokio::runtime::Runtime;

risingwave_expr_impl::enable!();

fn bench_hash_agg(c: &mut Criterion) {
    let mut group = c.benchmark_group("Q17");
    group.sample_size(10);

    let rt = Runtime::new().unwrap();
    group.bench_function("benchmark_hash_agg", |b| {
        b.to_async(&rt).iter_batched(
            || setup_bench_hash_agg(MemoryStateStore::new()),
            execute_executor,
            BatchSize::SmallInput,
        )
    });
}

/// This aims to mirror `q17`'s aggregator.
/// We can include more executor patterns as needed.
fn setup_bench_hash_agg<S: StateStore>(store: S) -> Executor {
    // ---- Define hash agg executor parameters ----
    let input_data_types = vec![
        // to_char(date_time)
        DataType::Varchar,
        // auction
        DataType::Int64,
        // price
        DataType::Int64,
    ];
    let fields = vec![
        // to_char(date_time)
        Field::unnamed(DataType::Varchar),
        // auction
        Field::unnamed(DataType::Int64),
        // price
        Field::unnamed(DataType::Int64),
    ];

    // Aggregation fields
    // let fields = vec![
    //     Field::with_name(DataType::Int64, "auction"),
    //     Field::with_name(DataType::Varchar, "to_char"),
    //
    //     Field::with_name(DataType::Int64, "count"),
    //     Field::with_name(DataType::Int64, "count_filter_below_10_000"),
    //     Field::with_name(DataType::Int64, "count_filter_10_000_to_100_000"),
    //     Field::with_name(DataType::Int64, "count_filter_above_100_000"),
    //
    //     Field::with_name(DataType::Int64, "min"),
    //     Field::with_name(DataType::Int64, "max"),
    //     Field::with_name(DataType::Int64, "avg"),
    //     Field::with_name(DataType::Int64, "sum"),
    // ];

    let schema = Schema { fields };

    let group_key_indices = vec![0, 1];

    let agg_calls = vec![
         AggCall::from_pretty("(count:int8)"),
         AggCall::from_pretty("(count:int8)")
            .with_filter(build_from_pretty("(less_than:boolean $2:int8 10000:int8)")),
         AggCall::from_pretty("(count:int8)")
            .with_filter(build_from_pretty("(and:boolean (greater_than_or_equal:boolean $2:int8 10000:int8) (less_than:boolean $2:int8 100000:int8))")),
         AggCall::from_pretty("(count:int8)")
            .with_filter(build_from_pretty("(greater_than_or_equal:boolean $2:int8 100000:int8)")),
        // FIXME(kwannoel): Can ignore for now, since it is low cost in q17 (blackhole).
        // It does not work can't diagnose root cause yet.
        // AggCall::from_pretty("(min:int8 $2:int8)"),
        // AggCall::from_pretty("(max:int8 $2:int8)"),
        // Not supported, just use extra sum + count
        // AggCall::from_pretty("(avg:int8 $2:int8)"),
        // avg (sum)
        AggCall::from_pretty("(sum:int8 $2:int8)"),
        // avg (count)
        AggCall::from_pretty("(count:int8 $2:int8)"),
        AggCall::from_pretty("(sum:int8 $2:int8)"),
    ];

    // ---- Generate Data ----

    let num_of_chunks = 1000;
    let chunk_size = 1024;
    let chunks = StreamChunk::gen_stream_chunks(
        num_of_chunks,
        chunk_size,
        &input_data_types,
        &VarcharProperty::Constant,
    );

    // ---- Create MockSourceExecutor ----
    let (mut tx, source) = MockSource::channel();
    let source = source.into_executor(schema, PkIndices::new());
    tx.push_barrier(test_epoch(1), false);
    for chunk in chunks {
        tx.push_chunk(chunk);
    }
    tx.push_barrier_with_prev_epoch_for_test(test_epoch(2), test_epoch(1), false);

    // ---- Create HashAggExecutor to be benchmarked ----
    let row_count_index = 0;
    let pk_indices = vec![];
    let extreme_cache_size = 1024;
    let executor_id = 1;

    block_on(new_boxed_hash_agg_executor(
        store,
        source,
        false,
        agg_calls,
        row_count_index,
        group_key_indices,
        pk_indices,
        extreme_cache_size,
        false,
        executor_id,
    ))
}

pub async fn execute_executor(executor: Executor) {
    let mut stream = executor.execute();
    while let Some(ret) = stream.next().await {
        _ = black_box(ret.unwrap());
    }
}

criterion_group!(benches, bench_hash_agg);
criterion_main!(benches);

```

## High-Level Overview

This file (`stream_hash_agg.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 160
- Total characters: 5629
- Identifiers found: 73

### Extracted Identifiers

The following 73 identifiers were extracted from this file:

- `AggCall`
- `BatchSize`
- `DataType`
- `FIXME`
- `HashAggExecutor`
- `MemoryStateStore`
- `MockSource`
- `MockSourceExecutor`
- `PkIndices`
- `RisingWave`
- `SmallInput`
- `Some`
- `StateStore`
- `StreamChunk`
- `StreamChunkTestExt`
- `StreamExt`
- `VarcharProperty`
- `agg_calls`
- `agg_executor`
- `avg`
- `bench_function`
- `bench_hash_agg`
- `benchmark_group`
- `benchmark_hash_agg`
- `black_box`
- `block_on`
- `boolean`
- `build_from_pretty`
- `channel`
- `chunk_size`
- `criterion_group`
- `criterion_main`
- `date_time`
- `execute`
- `execute_executor`
- `executor_id`
- `extreme_cache_size`
- `field_generator`
- `from_pretty`
- `gen_stream_chunks`
- `greater_than_or_equal`
- `group_key_indices`
- `input_data_types`
- `into_executor`
- `iter_batched`
- `less_than`
- `let`
- `new`
- `new_boxed_hash_agg_executor`
- `next`

_(... and 23 more)_

## Code Structure

### Functions/Methods (3 found)

- `bench_hash_agg()`
- `setup_bench_hash_agg()`
- `execute_executor()`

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
