# Documentation: over_window.rs

## File Metadata
- **Path:** `src/stream/src/from_proto/over_window.rs`
- **Type:** .rs
- **Size:** 2945 characters, 86 lines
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

use std::sync::Arc;

use risingwave_common::session_config::OverWindowCachePolicy;
use risingwave_common::util::sort_util::ColumnOrder;
use risingwave_expr::window_function::WindowFuncCall;
use risingwave_pb::stream_plan::PbOverWindowNode;
use risingwave_storage::StateStore;

use super::ExecutorBuilder;
use crate::common::table::state_table::StateTable;
use crate::error::StreamResult;
use crate::executor::{Executor, OverWindowExecutor, OverWindowExecutorArgs};
use crate::task::ExecutorParams;

pub struct OverWindowExecutorBuilder;

impl ExecutorBuilder for OverWindowExecutorBuilder {
    type Node = PbOverWindowNode;

    async fn new_boxed_executor(
        params: ExecutorParams,
        node: &Self::Node,
        store: impl StateStore,
    ) -> StreamResult<Executor> {
        let [input]: [_; 1] = params.input.try_into().unwrap();
        let calls: Vec<_> = node
            .get_calls()
            .iter()
            .map(WindowFuncCall::from_protobuf)
            .try_collect()?;
        let partition_key_indices = node
            .get_partition_by()
            .iter()
            .map(|i| *i as usize)
            .collect();
        let (order_key_indices, order_key_order_types) = node
            .get_order_by()
            .iter()
            .map(ColumnOrder::from_protobuf)
            .map(|o| (o.column_index, o.order_type))
            .unzip();
        let vnodes = Some(Arc::new(
            params
                .vnode_bitmap
                .expect("vnodes not set for EOWC over window"),
        ));
        let state_table =
            StateTable::from_table_catalog(node.get_state_table()?, store, vnodes).await;
        let exec = OverWindowExecutor::new(OverWindowExecutorArgs {
            actor_ctx: params.actor_context,

            input,

            schema: params.info.schema.clone(),
            calls,
            partition_key_indices,
            order_key_indices,
            order_key_order_types,

            state_table,
            watermark_epoch: params.watermark_epoch,
            metrics: params.executor_stats,

            chunk_size: params.env.config().developer.chunk_size,
            cache_policy: OverWindowCachePolicy::from_protobuf(
                node.get_cache_policy().unwrap_or_default(),
            ),
        });
        Ok((params.info, exec).into())
    }
}

```

## High-Level Overview

This file (`over_window.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 86
- Total characters: 2945
- Identifiers found: 58

### Extracted Identifiers

The following 58 identifiers were extracted from this file:

- `ColumnOrder`
- `ExecutorBuilder`
- `ExecutorParams`
- `Node`
- `OverWindowCachePolicy`
- `OverWindowExecutor`
- `OverWindowExecutorArgs`
- `OverWindowExecutorBuilder`
- `PbOverWindowNode`
- `RisingWave`
- `Some`
- `StateStore`
- `StateTable`
- `StreamResult`
- `WindowFuncCall`
- `actor_context`
- `actor_ctx`
- `cache_policy`
- `chunk_size`
- `clone`
- `collect`
- `column_index`
- `config`
- `executor_stats`
- `expect`
- `from_protobuf`
- `from_table_catalog`
- `get_cache_policy`
- `get_calls`
- `get_order_by`
- `get_partition_by`
- `get_state_table`
- `into`
- `iter`
- `let`
- `map`
- `new`
- `new_boxed_executor`
- `order_key_indices`
- `order_key_order_types`
- `order_type`
- `partition_key_indices`
- `risingwave_common`
- `risingwave_expr`
- `risingwave_pb`
- `risingwave_storage`
- `session_config`
- `sort_util`
- `state_table`
- `stream_plan`

_(... and 8 more)_

## Code Structure

### Functions/Methods (1 found)

- `new_boxed_executor()`

### Types/Classes (1 found)

- `OverWindowExecutorBuilder`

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
