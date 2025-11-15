# Documentation: simple_agg.rs

## File Metadata
- **Path:** `src/stream/src/from_proto/simple_agg.rs`
- **Type:** .rs
- **Size:** 2850 characters, 81 lines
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

//! Streaming Simple Aggregator

use risingwave_expr::aggregate::AggCall;
use risingwave_pb::stream_plan::SimpleAggNode;

use super::agg_common::{
    build_agg_state_storages_from_proto, build_distinct_dedup_table_from_proto,
};
use super::*;
use crate::common::table::state_table::StateTable;
use crate::executor::aggregate::{AggExecutorArgs, SimpleAggExecutor, SimpleAggExecutorExtraArgs};

pub struct SimpleAggExecutorBuilder;

impl ExecutorBuilder for SimpleAggExecutorBuilder {
    type Node = SimpleAggNode;

    async fn new_boxed_executor(
        params: ExecutorParams,
        node: &Self::Node,
        store: impl StateStore,
    ) -> StreamResult<Executor> {
        let [input]: [_; 1] = params.input.try_into().unwrap();
        let agg_calls: Vec<AggCall> = node
            .get_agg_calls()
            .iter()
            .map(AggCall::from_protobuf)
            .try_collect()?;
        let storages =
            build_agg_state_storages_from_proto(node.get_agg_call_states(), store.clone(), None)
                .await;
        // disable sanity check so that old value is not required when updating states
        let intermediate_state_table = StateTable::from_table_catalog(
            node.get_intermediate_state_table().unwrap(),
            store.clone(),
            None,
        )
        .await;
        let distinct_dedup_tables =
            build_distinct_dedup_table_from_proto(node.get_distinct_dedup_tables(), store, None)
                .await;
        let must_output_per_barrier = node.get_must_output_per_barrier();

        let exec = SimpleAggExecutor::new(AggExecutorArgs {
            version: node.version(),

            input,
            actor_ctx: params.actor_context,
            info: params.info.clone(),

            extreme_cache_size: params.env.config().developer.unsafe_extreme_cache_size,

            agg_calls,
            row_count_index: node.get_row_count_index() as usize,
            storages,
            intermediate_state_table,
            distinct_dedup_tables,
            watermark_epoch: params.watermark_epoch,
            extra: SimpleAggExecutorExtraArgs {
                must_output_per_barrier,
            },
        })?;

        Ok((params.info, exec).into())
    }
}

```

## High-Level Overview

This file (`simple_agg.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 81
- Total characters: 2850
- Identifiers found: 49

### Extracted Identifiers

The following 49 identifiers were extracted from this file:

- `AggCall`
- `AggExecutorArgs`
- `ExecutorBuilder`
- `ExecutorParams`
- `Node`
- `RisingWave`
- `SimpleAggExecutor`
- `SimpleAggExecutorBuilder`
- `SimpleAggExecutorExtraArgs`
- `SimpleAggNode`
- `StateStore`
- `StateTable`
- `StreamResult`
- `actor_context`
- `actor_ctx`
- `agg_calls`
- `agg_common`
- `build_agg_state_storages_from_proto`
- `build_distinct_dedup_table_from_proto`
- `clone`
- `config`
- `distinct_dedup_tables`
- `extreme_cache_size`
- `from_protobuf`
- `from_table_catalog`
- `get_agg_call_states`
- `get_agg_calls`
- `get_distinct_dedup_tables`
- `get_intermediate_state_table`
- `get_must_output_per_barrier`
- `get_row_count_index`
- `intermediate_state_table`
- `into`
- `iter`
- `map`
- `must_output_per_barrier`
- `new`
- `new_boxed_executor`
- `risingwave_expr`
- `risingwave_pb`
- `row_count_index`
- `state_table`
- `stream_plan`
- `try_collect`
- `try_into`
- `unsafe_extreme_cache_size`
- `unwrap`
- `version`
- `watermark_epoch`

## Code Structure

### Functions/Methods (1 found)

- `new_boxed_executor()`

### Types/Classes (1 found)

- `SimpleAggExecutorBuilder`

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
