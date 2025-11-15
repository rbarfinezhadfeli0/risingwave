# Documentation: schema_change.rs

## File Metadata
- **Path:** `src/connector/src/parser/debezium/schema_change.rs`
- **Type:** .rs
- **Size:** 3431 characters, 108 lines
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

use risingwave_common::catalog::ColumnCatalog;
use risingwave_pb::ddl_service::table_schema_change::TableChangeType as PbTableChangeType;
use risingwave_pb::ddl_service::{
    SchemaChangeEnvelope as PbSchemaChangeEnvelope, TableSchemaChange as PbTableSchemaChange,
};

#[derive(Debug)]
pub struct SchemaChangeEnvelope {
    pub table_changes: Vec<TableSchemaChange>,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub(crate) enum TableChangeType {
    Unspecified,
    Alter,
    Create,
    Drop,
}

impl TableChangeType {
    #[allow(dead_code)]
    pub fn from_proto(value: PbTableChangeType) -> Self {
        match value {
            PbTableChangeType::Alter => TableChangeType::Alter,
            PbTableChangeType::Create => TableChangeType::Create,
            PbTableChangeType::Drop => TableChangeType::Drop,
            PbTableChangeType::Unspecified => TableChangeType::Unspecified,
        }
    }

    pub fn to_proto(self) -> PbTableChangeType {
        match self {
            TableChangeType::Alter => PbTableChangeType::Alter,
            TableChangeType::Create => PbTableChangeType::Create,
            TableChangeType::Drop => PbTableChangeType::Drop,
            TableChangeType::Unspecified => PbTableChangeType::Unspecified,
        }
    }
}

impl From<&str> for TableChangeType {
    fn from(value: &str) -> Self {
        match value {
            "ALTER" => TableChangeType::Alter,
            "CREATE" => TableChangeType::Create,
            "DROP" => TableChangeType::Drop,
            _ => TableChangeType::Unspecified,
        }
    }
}

#[derive(Debug)]
pub struct TableSchemaChange {
    pub(crate) cdc_table_id: String,
    pub(crate) columns: Vec<ColumnCatalog>,
    pub(crate) change_type: TableChangeType,
    pub(crate) upstream_ddl: String,
}

impl SchemaChangeEnvelope {
    pub fn is_empty(&self) -> bool {
        self.table_changes.is_empty()
    }

    pub fn to_protobuf(&self) -> PbSchemaChangeEnvelope {
        let table_changes = self
            .table_changes
            .iter()
            .map(|table_change| {
                let columns = table_change
                    .columns
                    .iter()
                    .map(|column| column.to_protobuf())
                    .collect();
                PbTableSchemaChange {
                    change_type: table_change.change_type.to_proto() as _,
                    cdc_table_id: table_change.cdc_table_id.clone(),
                    columns,
                    upstream_ddl: table_change.upstream_ddl.clone(),
                }
            })
            .collect();

        PbSchemaChangeEnvelope { table_changes }
    }

    pub fn table_ids(&self) -> Vec<String> {
        self.table_changes
            .iter()
            .map(|table_change| table_change.cdc_table_id.clone())
            .collect()
    }
}

```

## High-Level Overview

This file (`schema_change.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 108
- Total characters: 3431
- Identifiers found: 32

### Extracted Identifiers

The following 32 identifiers were extracted from this file:

- `ColumnCatalog`
- `PartialEq`
- `PbSchemaChangeEnvelope`
- `PbTableChangeType`
- `PbTableSchemaChange`
- `RisingWave`
- `SchemaChangeEnvelope`
- `TableChangeType`
- `TableSchemaChange`
- `allow`
- `cdc_table_id`
- `change_type`
- `clone`
- `collect`
- `ddl_service`
- `dead_code`
- `derive`
- `from`
- `from_proto`
- `is_empty`
- `iter`
- `map`
- `pub`
- `risingwave_common`
- `risingwave_pb`
- `table_change`
- `table_changes`
- `table_ids`
- `table_schema_change`
- `to_proto`
- `to_protobuf`
- `upstream_ddl`

## Code Structure

### Functions/Methods (6 found)

- `from_proto()`
- `to_proto()`
- `from()`
- `is_empty()`
- `to_protobuf()`
- `table_ids()`

### Types/Classes (3 found)

- `SchemaChangeEnvelope`
- `TableChangeType`
- `TableSchemaChange`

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
