# Documentation: group_top_n.rs

## File Metadata
- **Path:** `src/stream/src/from_proto/group_top_n.rs`
- **Type:** .rs
- **Size:** 4299 characters, 129 lines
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

use risingwave_common::catalog::Schema;
use risingwave_common::hash::{HashKey, HashKeyDispatcher};
use risingwave_common::types::DataType;
use risingwave_common::util::sort_util::ColumnOrder;
use risingwave_pb::stream_plan::GroupTopNNode;

use super::*;
use crate::common::table::state_table::StateTable;
use crate::executor::{ActorContextRef, AppendOnlyGroupTopNExecutor, GroupTopNExecutor};
use crate::task::AtomicU64Ref;

pub struct GroupTopNExecutorBuilder<const APPEND_ONLY: bool>;

impl<const APPEND_ONLY: bool> ExecutorBuilder for GroupTopNExecutorBuilder<APPEND_ONLY> {
    type Node = GroupTopNNode;

    async fn new_boxed_executor(
        params: ExecutorParams,
        node: &Self::Node,
        store: impl StateStore,
    ) -> StreamResult<Executor> {
        let group_by: Vec<usize> = node
            .get_group_key()
            .iter()
            .map(|idx| *idx as usize)
            .collect();
        let table = node.get_table()?;
        let vnodes = params.vnode_bitmap.map(Arc::new);
        let state_table = StateTable::from_table_catalog(table, store, vnodes).await;
        let storage_key = table
            .get_pk()
            .iter()
            .map(ColumnOrder::from_protobuf)
            .collect();
        let [input]: [_; 1] = params.input.try_into().unwrap();
        let group_key_types = group_by
            .iter()
            .map(|i| input.schema()[*i].data_type())
            .collect();
        let order_by = node
            .order_by
            .iter()
            .map(ColumnOrder::from_protobuf)
            .collect();

        let args = GroupTopNExecutorDispatcherArgs {
            input,
            ctx: params.actor_context,
            schema: params.info.schema.clone(),
            storage_key,
            offset_and_limit: (node.offset as usize, node.limit as usize),
            order_by,
            group_by,
            state_table,
            watermark_epoch: params.watermark_epoch,
            group_key_types,

            with_ties: node.with_ties,
            append_only: APPEND_ONLY,
        };
        Ok((params.info, args.dispatch()?).into())
    }
}

struct GroupTopNExecutorDispatcherArgs<S: StateStore> {
    input: Executor,
    ctx: ActorContextRef,
    schema: Schema,
    storage_key: Vec<ColumnOrder>,
    offset_and_limit: (usize, usize),
    order_by: Vec<ColumnOrder>,
    group_by: Vec<usize>,
    state_table: StateTable<S>,
    watermark_epoch: AtomicU64Ref,
    group_key_types: Vec<DataType>,

    with_ties: bool,
    append_only: bool,
}

impl<S: StateStore> HashKeyDispatcher for GroupTopNExecutorDispatcherArgs<S> {
    type Output = StreamResult<Box<dyn Execute>>;

    fn dispatch_impl<K: HashKey>(self) -> Self::Output {
        macro_rules! build {
            ($excutor:ident, $with_ties:literal) => {
                Ok($excutor::<K, S, $with_ties>::new(
                    self.input,
                    self.ctx,
                    self.schema,
                    self.storage_key,
                    self.offset_and_limit,
                    self.order_by,
                    self.group_by,
                    self.state_table,
                    self.watermark_epoch,
                )?
                .boxed())
            };
        }
        match (self.append_only, self.with_ties) {
            (true, true) => build!(AppendOnlyGroupTopNExecutor, true),
            (true, false) => build!(AppendOnlyGroupTopNExecutor, false),
            (false, true) => build!(GroupTopNExecutor, true),
            (false, false) => build!(GroupTopNExecutor, false),
        }
    }

    fn data_types(&self) -> &[DataType] {
        &self.group_key_types
    }
}

```

## High-Level Overview

This file (`group_top_n.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 129
- Total characters: 4299
- Identifiers found: 52

### Extracted Identifiers

The following 52 identifiers were extracted from this file:

- `ActorContextRef`
- `ColumnOrder`
- `DataType`
- `ExecutorBuilder`
- `ExecutorParams`
- `GroupTopNExecutorBuilder`
- `GroupTopNExecutorDispatcherArgs`
- `HashKey`
- `HashKeyDispatcher`
- `Node`
- `Output`
- `RisingWave`
- `StateStore`
- `StateTable`
- `StreamResult`
- `actor_context`
- `append_only`
- `boxed`
- `clone`
- `collect`
- `data_type`
- `data_types`
- `dispatch`
- `dispatch_impl`
- `from_protobuf`
- `from_table_catalog`
- `get_group_key`
- `get_pk`
- `get_table`
- `group_by`
- `group_key_types`
- `into`
- `iter`
- `macro_rules`
- `map`
- `match`
- `new`
- `new_boxed_executor`
- `offset_and_limit`
- `order_by`
- `risingwave_common`
- `risingwave_pb`
- `schema`
- `sort_util`
- `state_table`
- `storage_key`
- `stream_plan`
- `try_into`
- `unwrap`
- `vnode_bitmap`

_(... and 2 more)_

## Code Structure

### Functions/Methods (3 found)

- `new_boxed_executor()`
- `dispatch_impl()`
- `data_types()`

### Types/Classes (2 found)

- `GroupTopNExecutorBuilder`
- `GroupTopNExecutorDispatcherArgs`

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
