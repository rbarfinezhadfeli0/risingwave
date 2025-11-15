# Documentation: external_table.rs

## File Metadata
- **Path:** `src/common/src/catalog/external_table.rs`
- **Type:** .rs
- **Size:** 3106 characters, 84 lines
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

use std::collections::{BTreeMap, HashMap};

use risingwave_pb::plan_common::ExternalTableDesc;
use risingwave_pb::secret::PbSecretRef;

use super::{ColumnDesc, ColumnId, TableId};
use crate::util::sort_util::ColumnOrder;

/// Necessary information for compute node to access data in the external database.
/// Compute node will use this information to connect to the external database and scan the table.
#[derive(Debug, Clone, Default, PartialEq, Eq, Hash)]
pub struct CdcTableDesc {
    /// Id of the table in RW
    pub table_id: TableId,

    /// Id of the upstream source in sharing cdc mode
    pub source_id: TableId,

    /// The full name of the table in external database, e.g. `database_name.table_name` in MySQL
    /// and `schema_name.table_name` in the Postgres.
    pub external_table_name: String,
    /// The key used to sort in storage.
    pub pk: Vec<ColumnOrder>,
    /// All columns in the table, noticed it is NOT sorted by columnId in the vec.
    pub columns: Vec<ColumnDesc>,

    /// Column indices for primary keys.
    pub stream_key: Vec<usize>,

    /// properties will be passed into the `StreamScanNode`
    pub connect_properties: BTreeMap<String, String>,
    /// Secret refs
    pub secret_refs: BTreeMap<String, PbSecretRef>,
}

impl CdcTableDesc {
    pub fn order_column_indices(&self) -> Vec<usize> {
        self.pk.iter().map(|col| (col.column_index)).collect()
    }

    pub fn order_column_ids(&self) -> Vec<ColumnId> {
        self.pk
            .iter()
            .map(|col| self.columns[col.column_index].column_id)
            .collect()
    }

    pub fn to_protobuf(&self) -> ExternalTableDesc {
        ExternalTableDesc {
            table_id: self.table_id.into(),
            source_id: self.source_id.into(),
            columns: self.columns.iter().map(Into::into).collect(),
            pk: self.pk.iter().map(|v| v.to_protobuf()).collect(),
            table_name: self.external_table_name.clone(),
            stream_key: self.stream_key.iter().map(|k| *k as _).collect(),
            connect_properties: self.connect_properties.clone(),
            secret_refs: self.secret_refs.clone(),
        }
    }

    /// Helper function to create a mapping from `column id` to `column index`
    pub fn get_id_to_op_idx_mapping(&self) -> HashMap<ColumnId, usize> {
        let mut id_to_idx = HashMap::new();
        self.columns.iter().enumerate().for_each(|(idx, c)| {
            id_to_idx.insert(c.column_id, idx);
        });
        id_to_idx
    }
}

```

## High-Level Overview

This file (`external_table.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 84
- Total characters: 3106
- Identifiers found: 40

### Extracted Identifiers

The following 40 identifiers were extracted from this file:

- `CdcTableDesc`
- `ColumnDesc`
- `ColumnId`
- `ColumnOrder`
- `ExternalTableDesc`
- `HashMap`
- `PartialEq`
- `PbSecretRef`
- `RisingWave`
- `StreamScanNode`
- `TableId`
- `clone`
- `collect`
- `column_id`
- `column_index`
- `connect_properties`
- `database_name`
- `derive`
- `enumerate`
- `external_table_name`
- `for_each`
- `get_id_to_op_idx_mapping`
- `id_to_idx`
- `insert`
- `into`
- `iter`
- `map`
- `new`
- `order_column_ids`
- `order_column_indices`
- `plan_common`
- `risingwave_pb`
- `schema_name`
- `secret_refs`
- `sort_util`
- `source_id`
- `stream_key`
- `table_id`
- `table_name`
- `to_protobuf`

## Code Structure

### Functions/Methods (4 found)

- `order_column_indices()`
- `order_column_ids()`
- `to_protobuf()`
- `get_id_to_op_idx_mapping()`

### Types/Classes (1 found)

- `CdcTableDesc`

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
