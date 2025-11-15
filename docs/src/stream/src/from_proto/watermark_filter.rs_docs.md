# Documentation: watermark_filter.rs

## File Metadata
- **Path:** `src/stream/src/from_proto/watermark_filter.rs`
- **Type:** .rs
- **Size:** 2818 characters, 77 lines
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

use risingwave_common::catalog::{ColumnId, TableDesc};
use risingwave_expr::expr::build_non_strict_from_prost;
use risingwave_pb::stream_plan::WatermarkFilterNode;
use risingwave_storage::table::batch_table::BatchTable;

use super::*;
use crate::common::table::state_table::StateTable;
use crate::executor::WatermarkFilterExecutor;

pub struct WatermarkFilterBuilder;

impl ExecutorBuilder for WatermarkFilterBuilder {
    type Node = WatermarkFilterNode;

    async fn new_boxed_executor(
        params: ExecutorParams,
        node: &Self::Node,
        store: impl StateStore,
    ) -> StreamResult<Executor> {
        let [input]: [_; 1] = params.input.try_into().unwrap();
        let watermark_descs = node.get_watermark_descs().clone();
        let [watermark_desc]: [_; 1] = watermark_descs.try_into().unwrap();
        let watermark_expr = build_non_strict_from_prost(
            &watermark_desc.expr.unwrap(),
            params.eval_error_report.clone(),
        )?;
        let event_time_col_idx = watermark_desc.watermark_idx as usize;
        let vnodes = Arc::new(
            params
                .vnode_bitmap
                .expect("vnodes not set for watermark filter"),
        );

        // TODO: may use consistent op for watermark filter after we have upsert.
        let [table]: [_; 1] = node.get_tables().clone().try_into().unwrap();
        let desc = TableDesc::from_pb_table(&table).try_to_protobuf()?;
        let column_ids = desc
            .value_indices
            .iter()
            .map(|i| ColumnId::new(*i as _))
            .collect_vec();
        let other_vnodes = Arc::new(!(*vnodes).clone());
        let global_watermark_table =
            BatchTable::new_partial(store.clone(), column_ids, Some(other_vnodes), &desc);

        let table =
            StateTable::from_table_catalog_inconsistent_op(&table, store, Some(vnodes)).await;

        let exec = WatermarkFilterExecutor::new(
            params.actor_context,
            input,
            watermark_expr,
            event_time_col_idx,
            table,
            global_watermark_table,
            params.eval_error_report,
        );
        Ok((params.info, exec).into())
    }
}

```

## High-Level Overview

This file (`watermark_filter.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 77
- Total characters: 2818
- Identifiers found: 50

### Extracted Identifiers

The following 50 identifiers were extracted from this file:

- `BatchTable`
- `ColumnId`
- `ExecutorBuilder`
- `ExecutorParams`
- `Node`
- `RisingWave`
- `Some`
- `StateStore`
- `StateTable`
- `StreamResult`
- `TableDesc`
- `WatermarkFilterBuilder`
- `WatermarkFilterExecutor`
- `WatermarkFilterNode`
- `actor_context`
- `batch_table`
- `build_non_strict_from_prost`
- `clone`
- `collect_vec`
- `column_ids`
- `eval_error_report`
- `event_time_col_idx`
- `expect`
- `from_pb_table`
- `from_table_catalog_inconsistent_op`
- `get_tables`
- `get_watermark_descs`
- `global_watermark_table`
- `into`
- `iter`
- `map`
- `new`
- `new_boxed_executor`
- `new_partial`
- `other_vnodes`
- `risingwave_common`
- `risingwave_expr`
- `risingwave_pb`
- `risingwave_storage`
- `state_table`
- `stream_plan`
- `try_into`
- `try_to_protobuf`
- `unwrap`
- `value_indices`
- `vnode_bitmap`
- `watermark_desc`
- `watermark_descs`
- `watermark_expr`
- `watermark_idx`

## Code Structure

### Functions/Methods (1 found)

- `new_boxed_executor()`

### Types/Classes (1 found)

- `WatermarkFilterBuilder`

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
