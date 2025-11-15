# Documentation: test_mem_table.rs

## File Metadata
- **Path:** `src/stream/spill_test/src/test_mem_table.rs`
- **Type:** .rs
- **Size:** 6406 characters, 235 lines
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

use risingwave_common::catalog::{ColumnDesc, ColumnId, TableId};
use risingwave_common::row::OwnedRow;
use risingwave_common::types::DataType;
use risingwave_common::util::epoch::{EpochPair, test_epoch};
use risingwave_common::util::sort_util::OrderType;
use risingwave_hummock_test::test_utils::prepare_hummock_test_env;
use risingwave_stream::common::table::state_table::StateTable;
use risingwave_stream::common::table::test_utils::gen_pbtable;

#[tokio::test]
async fn test_mem_table_spill_in_streaming() {
    const TEST_TABLE_ID: TableId = TableId { table_id: 233 };
    let test_env = prepare_hummock_test_env().await;

    let column_descs = vec![
        ColumnDesc::unnamed(ColumnId::from(0), DataType::Int32),
        ColumnDesc::unnamed(ColumnId::from(1), DataType::Varchar),
    ];
    let size: usize = 5 * 1024 * 1024; // 5MB
    let mut text1 = String::with_capacity(size);

    for _ in 0..size {
        text1.push('a');
    }

    let mut text2 = String::with_capacity(size);

    for _ in 0..size {
        text2.push('b');
    }

    let mut text3 = String::with_capacity(size);

    for _ in 0..size {
        text3.push('c');
    }
    let order_types = vec![OrderType::ascending()];
    let pk_index = vec![0_usize];
    let read_prefix_len_hint = 1;
    let table = gen_pbtable(
        TEST_TABLE_ID,
        column_descs,
        order_types,
        pk_index,
        read_prefix_len_hint,
    );

    test_env.register_table(table.clone()).await;
    let mut state_table =
        StateTable::from_table_catalog_inconsistent_op(&table, test_env.storage.clone(), None)
            .await;

    let epoch = EpochPair::new_test_epoch(test_epoch(1));
    state_table.init_epoch(epoch).await.unwrap();

    state_table.insert(OwnedRow::new(vec![
        Some(1_i32.into()),
        Some(text1.clone().into()),
    ]));

    let row1 = state_table
        .get_row(&OwnedRow::new(vec![Some(1_i32.into())]))
        .await
        .unwrap();
    assert_eq!(
        row1,
        Some(OwnedRow::new(vec![
            Some(1_i32.into()),
            Some(text1.clone().into()),
        ]))
    );

    state_table.try_flush().await.unwrap();

    let row1_spill = state_table
        .get_row(&OwnedRow::new(vec![Some(1_i32.into())]))
        .await
        .unwrap();
    assert_eq!(
        row1_spill,
        Some(OwnedRow::new(vec![
            Some(1_i32.into()),
            Some(text1.clone().into()),
        ]))
    );

    state_table.insert(OwnedRow::new(vec![
        Some(2_i32.into()),
        Some(text2.clone().into()),
    ]));

    let row2 = state_table
        .get_row(&OwnedRow::new(vec![Some(2_i32.into())]))
        .await
        .unwrap();
    assert_eq!(
        row2,
        Some(OwnedRow::new(vec![
            Some(2_i32.into()),
            Some(text2.clone().into()),
        ]))
    );

    state_table.try_flush().await.unwrap();

    // spill occurs, the epoch has changed.

    let row2_spill = state_table
        .get_row(&OwnedRow::new(vec![Some(2_i32.into())]))
        .await
        .unwrap();
    assert_eq!(
        row2_spill,
        Some(OwnedRow::new(vec![
            Some(2_i32.into()),
            Some(text2.clone().into()),
        ]))
    );

    state_table.insert(OwnedRow::new(vec![
        Some(3_i32.into()),
        Some(text3.clone().into()),
    ]));

    state_table.try_flush().await.unwrap();

    let row3 = state_table
        .get_row(&OwnedRow::new(vec![Some(3_i32.into())]))
        .await
        .unwrap();
    assert_eq!(
        row3,
        Some(OwnedRow::new(vec![
            Some(3_i32.into()),
            Some(text3.clone().into()),
        ]))
    );
}

#[tokio::test]
async fn test_mem_table_spill_in_streaming_multiple_times() {
    const TEST_TABLE_ID: TableId = TableId { table_id: 233 };
    let test_env = prepare_hummock_test_env().await;

    let column_descs = vec![
        ColumnDesc::unnamed(ColumnId::from(0), DataType::Int32),
        ColumnDesc::unnamed(ColumnId::from(1), DataType::Varchar),
    ];
    let size: usize = 5 * 1024 * 1024; // 5MB
    let mut text1 = String::with_capacity(size);

    for _ in 0..size {
        text1.push('a');
    }

    let mut text2 = String::with_capacity(size);

    for _ in 0..size {
        text2.push('b');
    }

    let mut text3 = String::with_capacity(size);

    for _ in 0..size {
        text3.push('c');
    }
    let order_types = vec![OrderType::ascending()];
    let pk_index = vec![0_usize];
    let read_prefix_len_hint = 1;
    let table = gen_pbtable(
        TEST_TABLE_ID,
        column_descs,
        order_types,
        pk_index,
        read_prefix_len_hint,
    );

    test_env.register_table(table.clone()).await;
    let mut state_table =
        StateTable::from_table_catalog_inconsistent_op(&table, test_env.storage.clone(), None)
            .await;

    let epoch = EpochPair::new_test_epoch(test_epoch(1));
    state_table.init_epoch(epoch).await.unwrap();

    state_table.insert(OwnedRow::new(vec![
        Some(1_i32.into()),
        Some(text1.clone().into()),
    ]));

    state_table.try_flush().await.unwrap();

    state_table.insert(OwnedRow::new(vec![
        Some(1_i32.into()),
        Some(text2.clone().into()),
    ]));

    state_table.try_flush().await.unwrap();

    state_table.insert(OwnedRow::new(vec![
        Some(1_i32.into()),
        Some(text3.clone().into()),
    ]));

    state_table.try_flush().await.unwrap();

    // spill occurs three times, and the epoch_with_gap is text3 > text2 > text1, should get text3.

    let row = state_table
        .get_row(&OwnedRow::new(vec![Some(1_i32.into())]))
        .await
        .unwrap();
    assert_eq!(
        row,
        Some(OwnedRow::new(vec![
            Some(1_i32.into()),
            Some(text3.clone().into()),
        ]))
    );
}

```

## High-Level Overview

This file (`test_mem_table.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 235
- Total characters: 6406
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `ColumnDesc`
- `ColumnId`
- `DataType`
- `EpochPair`
- `OrderType`
- `OwnedRow`
- `RisingWave`
- `Some`
- `StateTable`
- `TableId`
- `ascending`
- `assert_eq`
- `clone`
- `column_descs`
- `epoch_with_gap`
- `from`
- `from_table_catalog_inconsistent_op`
- `gen_pbtable`
- `get_row`
- `init_epoch`
- `insert`
- `into`
- `new`
- `new_test_epoch`
- `order_types`
- `pk_index`
- `prepare_hummock_test_env`
- `push`
- `read_prefix_len_hint`
- `register_table`
- `risingwave_common`
- `risingwave_hummock_test`
- `risingwave_stream`
- `sort_util`
- `state_table`
- `table_id`
- `test_env`
- `test_epoch`
- `test_mem_table_spill_in_streaming`
- `test_mem_table_spill_in_streaming_multiple_times`
- `test_utils`
- `try_flush`
- `unnamed`
- `unwrap`
- `with_capacity`

## Code Structure

### Functions/Methods (2 found)

- `test_mem_table_spill_in_streaming()`
- `test_mem_table_spill_in_streaming_multiple_times()`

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
