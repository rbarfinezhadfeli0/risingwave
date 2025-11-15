# Documentation: lookup.rs

## File Metadata
- **Path:** `src/stream/src/from_proto/lookup.rs`
- **Type:** .rs
- **Size:** 3106 characters, 90 lines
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

use risingwave_common::catalog::{ColumnDesc, ColumnId};
use risingwave_common::util::sort_util::ColumnOrder;
use risingwave_pb::plan_common::StorageTableDesc;
use risingwave_pb::stream_plan::LookupNode;
use risingwave_storage::table::batch_table::BatchTable;

use super::*;
use crate::executor::{LookupExecutor, LookupExecutorParams};

pub struct LookupExecutorBuilder;

impl ExecutorBuilder for LookupExecutorBuilder {
    type Node = LookupNode;

    async fn new_boxed_executor(
        params: ExecutorParams,
        node: &Self::Node,
        store: impl StateStore,
    ) -> StreamResult<Executor> {
        let lookup = node;

        let [stream, arrangement]: [_; 2] = params.input.try_into().unwrap();

        let arrangement_order_rules = lookup
            .get_arrangement_table_info()?
            .arrange_key_orders
            .iter()
            .map(ColumnOrder::from_protobuf)
            .collect();

        let arrangement_col_descs = lookup
            .get_arrangement_table_info()?
            .column_descs
            .iter()
            .map(ColumnDesc::from)
            .collect();

        let table_desc: &StorageTableDesc = lookup
            .get_arrangement_table_info()?
            .table_desc
            .as_ref()
            .unwrap();

        let column_ids = lookup
            .get_arrangement_table_info()?
            .get_output_col_idx()
            .iter()
            .map(|&idx| ColumnId::new(table_desc.columns[idx as usize].column_id))
            .collect_vec();

        let storage_table = BatchTable::new_partial(
            store,
            column_ids,
            params.vnode_bitmap.map(Into::into),
            table_desc,
        );

        let exec = LookupExecutor::new(LookupExecutorParams {
            ctx: params.actor_context,
            info: params.info.clone(),
            arrangement,
            stream,
            arrangement_col_descs,
            arrangement_order_rules,
            use_current_epoch: lookup.use_current_epoch,
            stream_join_key_indices: lookup.stream_key.iter().map(|x| *x as usize).collect(),
            arrange_join_key_indices: lookup.arrange_key.iter().map(|x| *x as usize).collect(),
            column_mapping: lookup.column_mapping.iter().map(|x| *x as usize).collect(),
            batch_table: storage_table,
            watermark_epoch: params.watermark_epoch,
            chunk_size: params.env.config().developer.chunk_size,
        });
        Ok((params.info, exec).into())
    }
}

```

## High-Level Overview

This file (`lookup.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 90
- Total characters: 3106
- Identifiers found: 56

### Extracted Identifiers

The following 56 identifiers were extracted from this file:

- `BatchTable`
- `ColumnDesc`
- `ColumnId`
- `ColumnOrder`
- `ExecutorBuilder`
- `ExecutorParams`
- `LookupExecutor`
- `LookupExecutorBuilder`
- `LookupExecutorParams`
- `LookupNode`
- `Node`
- `RisingWave`
- `StateStore`
- `StorageTableDesc`
- `StreamResult`
- `actor_context`
- `arrange_join_key_indices`
- `arrange_key`
- `arrange_key_orders`
- `arrangement_col_descs`
- `arrangement_order_rules`
- `as_ref`
- `batch_table`
- `chunk_size`
- `clone`
- `collect`
- `collect_vec`
- `column_descs`
- `column_id`
- `column_ids`
- `column_mapping`
- `config`
- `from_protobuf`
- `get_arrangement_table_info`
- `get_output_col_idx`
- `into`
- `iter`
- `map`
- `new`
- `new_boxed_executor`
- `new_partial`
- `plan_common`
- `risingwave_common`
- `risingwave_pb`
- `risingwave_storage`
- `sort_util`
- `storage_table`
- `stream_join_key_indices`
- `stream_key`
- `stream_plan`

_(... and 6 more)_

## Code Structure

### Functions/Methods (1 found)

- `new_boxed_executor()`

### Types/Classes (1 found)

- `LookupExecutorBuilder`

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
