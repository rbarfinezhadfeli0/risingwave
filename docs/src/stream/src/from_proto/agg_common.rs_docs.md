# Documentation: agg_common.rs

## File Metadata
- **Path:** `src/stream/src/from_proto/agg_common.rs`
- **Type:** .rs
- **Size:** 3390 characters, 95 lines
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

use std::collections::HashMap;
use std::sync::Arc;

use risingwave_common::bitmap::Bitmap;
use risingwave_common::util::sort_util::ColumnOrder;

use super::*;
use crate::common::StateTableColumnMapping;
use crate::common::table::state_table::StateTable;
use crate::executor::aggregate::AggStateStorage;

/// Parse from stream proto plan agg call states, generate state tables and column mappings.
/// The `vnodes` is generally `Some` for Hash Agg and `None` for Simple Agg.
pub async fn build_agg_state_storages_from_proto<S: StateStore>(
    agg_call_states: &[risingwave_pb::stream_plan::AggCallState],
    store: S,
    vnodes: Option<Arc<Bitmap>>,
) -> Vec<AggStateStorage<S>> {
    use risingwave_pb::stream_plan::agg_call_state;

    let mut result = vec![];
    for agg_call_state in agg_call_states {
        let agg_state_store = match agg_call_state.get_inner().unwrap() {
            agg_call_state::Inner::ValueState(..) => AggStateStorage::Value,
            agg_call_state::Inner::MaterializedInputState(state) => {
                let table = StateTable::from_table_catalog(
                    state.get_table().unwrap(),
                    store.clone(),
                    vnodes.clone(),
                )
                .await;
                let mapping = StateTableColumnMapping::new(
                    state
                        .get_included_upstream_indices()
                        .iter()
                        .map(|idx| *idx as usize)
                        .collect(),
                    Some(
                        state
                            .get_table_value_indices()
                            .iter()
                            .map(|idx| *idx as usize)
                            .collect(),
                    ),
                );
                let order_columns = state
                    .order_columns
                    .iter()
                    .map(ColumnOrder::from_protobuf)
                    .collect();
                AggStateStorage::MaterializedInput {
                    table,
                    mapping,
                    order_columns,
                }
            }
        };

        result.push(agg_state_store)
    }

    result
}

pub async fn build_distinct_dedup_table_from_proto<S: StateStore>(
    dedup_tables: &HashMap<u32, risingwave_pb::catalog::Table>,
    store: S,
    vnodes: Option<Arc<Bitmap>>,
) -> HashMap<usize, StateTable<S>> {
    if dedup_tables.is_empty() {
        return HashMap::new();
    }
    futures::future::join_all(dedup_tables.iter().map(|(distinct_col, table_pb)| async {
        let table = StateTable::from_table_catalog(table_pb, store.clone(), vnodes.clone()).await;
        (*distinct_col as usize, table)
    }))
    .await
    .into_iter()
    .collect()
}

```

## High-Level Overview

This file (`agg_common.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 95
- Total characters: 3390
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `AggCallState`
- `AggStateStorage`
- `ColumnOrder`
- `HashMap`
- `MaterializedInput`
- `MaterializedInputState`
- `RisingWave`
- `Some`
- `StateStore`
- `StateTable`
- `StateTableColumnMapping`
- `ValueState`
- `agg_call_state`
- `agg_call_states`
- `agg_state_store`
- `build_agg_state_storages_from_proto`
- `build_distinct_dedup_table_from_proto`
- `clone`
- `collect`
- `dedup_tables`
- `distinct_col`
- `from_protobuf`
- `from_table_catalog`
- `get_included_upstream_indices`
- `get_inner`
- `get_table`
- `get_table_value_indices`
- `into_iter`
- `is_empty`
- `iter`
- `join_all`
- `map`
- `new`
- `order_columns`
- `push`
- `risingwave_common`
- `risingwave_pb`
- `sort_util`
- `state_table`
- `stream_plan`
- `table_pb`
- `unwrap`

## Code Structure

### Functions/Methods (2 found)

- `build_agg_state_storages_from_proto()`
- `build_distinct_dedup_table_from_proto()`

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
