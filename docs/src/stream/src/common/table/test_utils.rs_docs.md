# Documentation: test_utils.rs

## File Metadata
- **Path:** `src/stream/src/common/table/test_utils.rs`
- **Type:** .rs
- **Size:** 3376 characters, 118 lines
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

use itertools::Itertools;
use risingwave_common::catalog::{ColumnDesc, TableId};
use risingwave_common::util::iter_util::ZipEqFast;
use risingwave_common::util::sort_util::OrderType;
use risingwave_pb::catalog::PbTable;
use risingwave_pb::common::PbColumnOrder;
use risingwave_pb::plan_common::ColumnCatalog;

pub fn gen_pbtable(
    table_id: TableId,
    column_descs: Vec<ColumnDesc>,
    order_types: Vec<OrderType>,
    pk_indices: Vec<usize>,
    read_prefix_len_hint: usize,
) -> PbTable {
    let value_indices = (0..column_descs.len()).collect_vec();
    gen_pbtable_with_value_indices(
        table_id,
        column_descs,
        order_types,
        pk_indices,
        read_prefix_len_hint,
        value_indices,
    )
}

pub fn gen_pbtable_with_dist_key(
    table_id: TableId,
    column_descs: Vec<ColumnDesc>,
    order_types: Vec<OrderType>,
    pk_indices: Vec<usize>,
    read_prefix_len_hint: usize,
    distribution_key: Vec<usize>,
) -> PbTable {
    let value_indices = (0..column_descs.len()).collect_vec();
    gen_pbtable_inner(
        table_id,
        column_descs,
        order_types,
        pk_indices,
        read_prefix_len_hint,
        value_indices,
        distribution_key,
    )
}

pub fn gen_pbtable_with_value_indices(
    table_id: TableId,
    column_descs: Vec<ColumnDesc>,
    order_types: Vec<OrderType>,
    pk_indices: Vec<usize>,
    read_prefix_len_hint: usize,
    value_indices: Vec<usize>,
) -> PbTable {
    gen_pbtable_inner(
        table_id,
        column_descs,
        order_types,
        pk_indices,
        read_prefix_len_hint,
        value_indices,
        Vec::default(),
    )
}

pub fn gen_pbtable_inner(
    table_id: TableId,
    column_descs: Vec<ColumnDesc>,
    order_types: Vec<OrderType>,
    pk_indices: Vec<usize>,
    read_prefix_len_hint: usize,
    value_indices: Vec<usize>,
    distribution_key: Vec<usize>,
) -> PbTable {
    let prost_pk = pk_indices
        .iter()
        .zip_eq_fast(order_types.iter())
        .map(|(idx, order)| PbColumnOrder {
            column_index: *idx as _,
            order_type: Some(order.to_protobuf()),
        })
        .collect();
    let prost_columns = column_descs
        .iter()
        .map(|col| ColumnCatalog {
            column_desc: Some(col.to_protobuf()),
            is_hidden: false,
        })
        .collect();

    let value_indices = value_indices.into_iter().map(|i| i as i32).collect_vec();
    let distribution_key = distribution_key.into_iter().map(|i| i as i32).collect_vec();

    PbTable {
        id: table_id.table_id(),
        columns: prost_columns,
        pk: prost_pk,
        read_prefix_len_hint: read_prefix_len_hint as u32,
        value_indices,
        distribution_key,
        ..Default::default()
    }
}

```

## High-Level Overview

This file (`test_utils.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 118
- Total characters: 3376
- Identifiers found: 40

### Extracted Identifiers

The following 40 identifiers were extracted from this file:

- `ColumnCatalog`
- `ColumnDesc`
- `OrderType`
- `PbColumnOrder`
- `PbTable`
- `RisingWave`
- `Some`
- `TableId`
- `ZipEqFast`
- `collect`
- `collect_vec`
- `column_desc`
- `column_descs`
- `column_index`
- `default`
- `distribution_key`
- `gen_pbtable`
- `gen_pbtable_inner`
- `gen_pbtable_with_dist_key`
- `gen_pbtable_with_value_indices`
- `into_iter`
- `is_hidden`
- `iter`
- `iter_util`
- `len`
- `map`
- `order_type`
- `order_types`
- `pk_indices`
- `plan_common`
- `prost_columns`
- `prost_pk`
- `read_prefix_len_hint`
- `risingwave_common`
- `risingwave_pb`
- `sort_util`
- `table_id`
- `to_protobuf`
- `value_indices`
- `zip_eq_fast`

## Code Structure

### Functions/Methods (4 found)

- `gen_pbtable()`
- `gen_pbtable_with_dist_key()`
- `gen_pbtable_with_value_indices()`
- `gen_pbtable_inner()`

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
