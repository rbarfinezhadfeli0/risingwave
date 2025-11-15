# Documentation: hash_agg.rs

## File Metadata
- **Path:** `src/stream/src/from_proto/hash_agg.rs`
- **Type:** .rs
- **Size:** 4358 characters, 128 lines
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

//! Streaming Hash Aggregator

use std::sync::Arc;

use risingwave_common::hash::{HashKey, HashKeyDispatcher};
use risingwave_common::types::DataType;
use risingwave_expr::aggregate::AggCall;
use risingwave_pb::stream_plan::HashAggNode;

use super::agg_common::{
    build_agg_state_storages_from_proto, build_distinct_dedup_table_from_proto,
};
use super::*;
use crate::common::table::state_table::StateTable;
use crate::executor::aggregate::{AggExecutorArgs, HashAggExecutor, HashAggExecutorExtraArgs};

pub struct HashAggExecutorDispatcherArgs<S: StateStore> {
    args: AggExecutorArgs<S, HashAggExecutorExtraArgs>,
    group_key_types: Vec<DataType>,
}

impl<S: StateStore> HashKeyDispatcher for HashAggExecutorDispatcherArgs<S> {
    type Output = StreamResult<Box<dyn Execute>>;

    fn dispatch_impl<K: HashKey>(self) -> Self::Output {
        Ok(HashAggExecutor::<K, S>::new(self.args)?.boxed())
    }

    fn data_types(&self) -> &[DataType] {
        &self.group_key_types
    }
}

pub struct HashAggExecutorBuilder;

impl ExecutorBuilder for HashAggExecutorBuilder {
    type Node = HashAggNode;

    async fn new_boxed_executor(
        params: ExecutorParams,
        node: &Self::Node,
        store: impl StateStore,
    ) -> StreamResult<Executor> {
        let group_key_indices = node
            .get_group_key()
            .iter()
            .map(|key| *key as usize)
            .collect::<Vec<_>>();
        let [input]: [_; 1] = params.input.try_into().unwrap();
        let group_key_types = group_key_indices
            .iter()
            .map(|idx| input.schema().fields[*idx].data_type())
            .collect_vec();

        let agg_calls: Vec<AggCall> = node
            .get_agg_calls()
            .iter()
            .map(AggCall::from_protobuf)
            .try_collect()?;

        let vnodes = Some(Arc::new(
            params.vnode_bitmap.expect("vnodes not set for hash agg"),
        ));
        let storages = build_agg_state_storages_from_proto(
            node.get_agg_call_states(),
            store.clone(),
            vnodes.clone(),
        )
        .await;
        // disable sanity check so that old value is not required when updating states
        let intermediate_state_table = StateTable::from_table_catalog(
            node.get_intermediate_state_table().unwrap(),
            store.clone(),
            vnodes.clone(),
        )
        .await;
        let distinct_dedup_tables =
            build_distinct_dedup_table_from_proto(node.get_distinct_dedup_tables(), store, vnodes)
                .await;

        let exec = HashAggExecutorDispatcherArgs {
            args: AggExecutorArgs {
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
                extra: HashAggExecutorExtraArgs {
                    group_key_indices,
                    chunk_size: params.env.config().developer.chunk_size,
                    max_dirty_groups_heap_size: params
                        .env
                        .config()
                        .developer
                        .hash_agg_max_dirty_groups_heap_size,
                    emit_on_window_close: node.get_emit_on_window_close(),
                },
            },
            group_key_types,
        }
        .dispatch()?;
        Ok((params.info, exec).into())
    }
}

```

## High-Level Overview

This file (`hash_agg.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 128
- Total characters: 4358
- Identifiers found: 71

### Extracted Identifiers

The following 71 identifiers were extracted from this file:

- `AggCall`
- `AggExecutorArgs`
- `DataType`
- `ExecutorBuilder`
- `ExecutorParams`
- `HashAggExecutor`
- `HashAggExecutorBuilder`
- `HashAggExecutorDispatcherArgs`
- `HashAggExecutorExtraArgs`
- `HashAggNode`
- `HashKey`
- `HashKeyDispatcher`
- `Node`
- `Output`
- `RisingWave`
- `Some`
- `StateStore`
- `StateTable`
- `StreamResult`
- `actor_context`
- `actor_ctx`
- `agg_calls`
- `agg_common`
- `boxed`
- `build_agg_state_storages_from_proto`
- `build_distinct_dedup_table_from_proto`
- `chunk_size`
- `clone`
- `collect_vec`
- `config`
- `data_type`
- `data_types`
- `dispatch`
- `dispatch_impl`
- `distinct_dedup_tables`
- `emit_on_window_close`
- `expect`
- `extreme_cache_size`
- `from_protobuf`
- `from_table_catalog`
- `get_agg_call_states`
- `get_agg_calls`
- `get_distinct_dedup_tables`
- `get_emit_on_window_close`
- `get_group_key`
- `get_intermediate_state_table`
- `get_row_count_index`
- `group_key_indices`
- `group_key_types`
- `hash_agg_max_dirty_groups_heap_size`

_(... and 21 more)_

## Code Structure

### Functions/Methods (3 found)

- `dispatch_impl()`
- `data_types()`
- `new_boxed_executor()`

### Types/Classes (2 found)

- `HashAggExecutorDispatcherArgs`
- `HashAggExecutorBuilder`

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
