# Documentation: source_backfill.rs

## File Metadata
- **Path:** `src/stream/src/from_proto/source_backfill.rs`
- **Type:** .rs
- **Size:** 3273 characters, 96 lines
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

use risingwave_common::catalog::TableId;
use risingwave_connector::WithOptionsSecResolved;
use risingwave_pb::stream_plan::SourceBackfillNode;

use super::*;
use crate::executor::source::{
    BackfillStateTableHandler, SourceBackfillExecutor, SourceBackfillExecutorInner,
    SourceStateTableHandler, StreamSourceCore,
};

pub struct SourceBackfillExecutorBuilder;

impl ExecutorBuilder for SourceBackfillExecutorBuilder {
    type Node = SourceBackfillNode;

    async fn new_boxed_executor(
        params: ExecutorParams,
        node: &Self::Node,
        store: impl StateStore,
    ) -> StreamResult<Executor> {
        let source_id = TableId::new(node.upstream_source_id);
        let source_name = node.source_name.clone();
        let source_info = node.get_info()?;

        let options_with_secret =
            WithOptionsSecResolved::new(node.with_properties.clone(), node.secret_refs.clone());
        let source_desc_builder = super::source::create_source_desc_builder(
            node.columns.clone(),
            &params,
            source_info.clone(),
            node.row_id_index,
            options_with_secret,
        );

        let source_column_ids: Vec<_> = source_desc_builder
            .column_catalogs_to_source_column_descs()
            .iter()
            .map(|column| column.column_id)
            .collect();

        // FIXME: remove this. It's wrong
        let state_table_handler = SourceStateTableHandler::from_table_catalog(
            node.state_table.as_ref().unwrap(),
            store.clone(),
        )
        .await;
        let backfill_state_table = BackfillStateTableHandler::from_table_catalog(
            node.state_table.as_ref().unwrap(),
            store.clone(),
        )
        .await;
        let stream_source_core = StreamSourceCore::new(
            source_id,
            source_name,
            source_column_ids,
            source_desc_builder,
            state_table_handler,
        );
        let progress = params
            .local_barrier_manager
            .register_create_mview_progress(params.actor_context.id);

        let exec = SourceBackfillExecutorInner::new(
            params.actor_context.clone(),
            params.info.clone(),
            stream_source_core,
            params.executor_stats.clone(),
            params.env.system_params_manager_ref().get_params(),
            backfill_state_table,
            node.rate_limit,
            progress,
        );
        let [input]: [_; 1] = params.input.try_into().unwrap();

        Ok((
            params.info,
            SourceBackfillExecutor { inner: exec, input }.boxed(),
        )
            .into())
    }
}

```

## High-Level Overview

This file (`source_backfill.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 96
- Total characters: 3273
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `BackfillStateTableHandler`
- `ExecutorBuilder`
- `ExecutorParams`
- `Node`
- `RisingWave`
- `SourceBackfillExecutor`
- `SourceBackfillExecutorBuilder`
- `SourceBackfillExecutorInner`
- `SourceBackfillNode`
- `SourceStateTableHandler`
- `StateStore`
- `StreamResult`
- `StreamSourceCore`
- `TableId`
- `WithOptionsSecResolved`
- `actor_context`
- `as_ref`
- `backfill_state_table`
- `boxed`
- `clone`
- `collect`
- `column_catalogs_to_source_column_descs`
- `column_id`
- `create_source_desc_builder`
- `executor_stats`
- `from_table_catalog`
- `get_info`
- `get_params`
- `into`
- `iter`
- `local_barrier_manager`
- `map`
- `new`
- `new_boxed_executor`
- `options_with_secret`
- `rate_limit`
- `register_create_mview_progress`
- `risingwave_common`
- `risingwave_connector`
- `risingwave_pb`
- `row_id_index`
- `secret_refs`
- `source_column_ids`
- `source_desc_builder`
- `source_id`
- `source_info`
- `source_name`
- `state_table`
- `state_table_handler`
- `stream_plan`

_(... and 6 more)_

## Code Structure

### Functions/Methods (1 found)

- `new_boxed_executor()`

### Types/Classes (1 found)

- `SourceBackfillExecutorBuilder`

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
