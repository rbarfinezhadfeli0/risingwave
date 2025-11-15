# Documentation: dynamic_filter.rs

## File Metadata
- **Path:** `src/stream/src/from_proto/dynamic_filter.rs`
- **Type:** .rs
- **Size:** 3517 characters, 103 lines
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

use risingwave_common::bail;
use risingwave_pb::expr::expr_node::Type::{
    GreaterThan, GreaterThanOrEqual, LessThan, LessThanOrEqual,
};
use risingwave_pb::stream_plan::DynamicFilterNode;

use super::*;
use crate::common::table::state_table::{StateTable, WatermarkCacheStateTable};
use crate::executor::DynamicFilterExecutor;

pub struct DynamicFilterExecutorBuilder;

impl ExecutorBuilder for DynamicFilterExecutorBuilder {
    type Node = DynamicFilterNode;

    async fn new_boxed_executor(
        params: ExecutorParams,
        node: &Self::Node,
        store: impl StateStore,
    ) -> StreamResult<Executor> {
        let [source_l, source_r]: [_; 2] = params.input.try_into().unwrap();
        let key_l = node.get_left_key() as usize;

        let vnodes = params.vnode_bitmap.map(Arc::new);

        let prost_condition = node.get_condition()?;
        let comparator = prost_condition.get_function_type()?;
        if !matches!(
            comparator,
            GreaterThan | GreaterThanOrEqual | LessThan | LessThanOrEqual
        ) {
            bail!(
                "`DynamicFilterExecutor` only supports comparators:\
                GreaterThan | GreaterThanOrEqual | LessThan | LessThanOrEqual",
            );
        }

        let state_table_r =
            StateTable::from_table_catalog(node.get_right_table()?, store.clone(), None).await;

        let left_table = node.get_left_table()?;
        let cleaned_by_watermark = left_table.get_cleaned_by_watermark();

        let exec = if cleaned_by_watermark {
            let state_table_l =
                WatermarkCacheStateTable::from_table_catalog(node.get_left_table()?, store, vnodes)
                    .await;

            DynamicFilterExecutor::new(
                params.actor_context,
                params.eval_error_report,
                params.info.schema.clone(),
                source_l,
                source_r,
                key_l,
                comparator,
                state_table_l,
                state_table_r,
                params.executor_stats,
                params.env.config().developer.chunk_size,
                cleaned_by_watermark,
            )
            .boxed()
        } else {
            let state_table_l =
                StateTable::from_table_catalog(node.get_left_table()?, store, vnodes).await;

            DynamicFilterExecutor::new(
                params.actor_context,
                params.eval_error_report,
                params.info.schema.clone(),
                source_l,
                source_r,
                key_l,
                comparator,
                state_table_l,
                state_table_r,
                params.executor_stats,
                params.env.config().developer.chunk_size,
                cleaned_by_watermark,
            )
            .boxed()
        };

        Ok((params.info, exec).into())
    }
}

```

## High-Level Overview

This file (`dynamic_filter.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 103
- Total characters: 3517
- Identifiers found: 49

### Extracted Identifiers

The following 49 identifiers were extracted from this file:

- `DynamicFilterExecutor`
- `DynamicFilterExecutorBuilder`
- `DynamicFilterNode`
- `ExecutorBuilder`
- `ExecutorParams`
- `GreaterThan`
- `GreaterThanOrEqual`
- `LessThan`
- `LessThanOrEqual`
- `Node`
- `RisingWave`
- `StateStore`
- `StateTable`
- `StreamResult`
- `WatermarkCacheStateTable`
- `actor_context`
- `boxed`
- `chunk_size`
- `cleaned_by_watermark`
- `clone`
- `config`
- `eval_error_report`
- `executor_stats`
- `expr_node`
- `from_table_catalog`
- `get_cleaned_by_watermark`
- `get_condition`
- `get_function_type`
- `get_left_key`
- `get_left_table`
- `get_right_table`
- `into`
- `key_l`
- `left_table`
- `map`
- `new`
- `new_boxed_executor`
- `prost_condition`
- `risingwave_common`
- `risingwave_pb`
- `source_l`
- `source_r`
- `state_table`
- `state_table_l`
- `state_table_r`
- `stream_plan`
- `try_into`
- `unwrap`
- `vnode_bitmap`

## Code Structure

### Functions/Methods (1 found)

- `new_boxed_executor()`

### Types/Classes (1 found)

- `DynamicFilterExecutorBuilder`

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
