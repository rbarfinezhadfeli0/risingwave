# Documentation: external.rs

## File Metadata
- **Path:** `src/stream/src/executor/backfill/cdc/upstream_table/external.rs`
- **Type:** .rs
- **Size:** 4140 characters, 144 lines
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

use risingwave_common::catalog::{Schema, TableId};
use risingwave_common::util::sort_util::OrderType;
use risingwave_connector::error::ConnectorResult;
use risingwave_connector::source::cdc::external::{
    CdcOffset, CdcTableType, ExternalTableConfig, ExternalTableReader, ExternalTableReaderImpl,
    SchemaTableName,
};

/// This struct represents an external table to be read during backfill
#[derive(Debug, Clone)]
pub struct ExternalStorageTable {
    /// Id for this table.
    table_id: TableId,

    /// The normalized name of the table, e.g. `dbname.schema_name.table_name`.
    table_name: String,

    schema_name: String,

    database_name: String,

    config: ExternalTableConfig,

    table_type: CdcTableType,

    /// The schema of the output columns, i.e., this table VIEWED BY some executor like
    /// `RowSeqScanExecutor`.
    /// todo: the schema of the external table defined in the CREATE TABLE DDL
    schema: Schema,

    pk_order_types: Vec<OrderType>,

    /// Indices of primary key.
    /// Note that the index is based on the all columns of the table.
    pk_indices: Vec<usize>,
}

impl ExternalStorageTable {
    #[allow(clippy::too_many_arguments)]
    pub fn new(
        table_id: TableId,
        SchemaTableName {
            table_name,
            schema_name,
        }: SchemaTableName,
        database_name: String,
        config: ExternalTableConfig,
        table_type: CdcTableType,
        schema: Schema,
        pk_order_types: Vec<OrderType>,
        pk_indices: Vec<usize>,
    ) -> Self {
        Self {
            table_id,
            table_name,
            schema_name,
            database_name,
            config,
            table_type,
            schema,
            pk_order_types,
            pk_indices,
        }
    }

    #[cfg(test)]
    pub fn for_test_undefined() -> Self {
        Self {
            table_id: 1.into(),
            table_name: "for_test_table_name".into(),
            schema_name: "for_test_schema_name".into(),
            database_name: "for_test_database_name".into(),
            config: ExternalTableConfig::default(),
            table_type: CdcTableType::Undefined,
            schema: Schema::empty().to_owned(),
            pk_order_types: vec![],
            pk_indices: vec![],
        }
    }

    pub fn table_id(&self) -> TableId {
        self.table_id
    }

    pub fn pk_order_types(&self) -> &[OrderType] {
        &self.pk_order_types
    }

    pub fn schema(&self) -> &Schema {
        &self.schema
    }

    pub fn pk_indices(&self) -> &[usize] {
        &self.pk_indices
    }

    pub fn schema_table_name(&self) -> SchemaTableName {
        SchemaTableName {
            schema_name: self.schema_name.clone(),
            table_name: self.table_name.clone(),
        }
    }

    pub async fn create_table_reader(&self) -> ConnectorResult<ExternalTableReaderImpl> {
        self.table_type
            .create_table_reader(
                self.config.clone(),
                self.schema.clone(),
                self.pk_indices.clone(),
            )
            .await
    }

    pub fn qualified_table_name(&self) -> String {
        format!("{}.{}", self.schema_name, self.table_name)
    }

    pub fn database_name(&self) -> &str {
        self.database_name.as_str()
    }

    pub async fn current_cdc_offset(
        &self,
        table_reader: &ExternalTableReaderImpl,
    ) -> ConnectorResult<Option<CdcOffset>> {
        let binlog = table_reader.current_cdc_offset().await?;
        Ok(Some(binlog))
    }
}

```

## High-Level Overview

This file (`external.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 144
- Total characters: 4140
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `CdcOffset`
- `CdcTableType`
- `ConnectorResult`
- `ExternalStorageTable`
- `ExternalTableConfig`
- `ExternalTableReader`
- `ExternalTableReaderImpl`
- `OrderType`
- `RisingWave`
- `RowSeqScanExecutor`
- `SchemaTableName`
- `Some`
- `TableId`
- `allow`
- `as_str`
- `cfg`
- `clone`
- `create_table_reader`
- `current_cdc_offset`
- `database_name`
- `default`
- `derive`
- `empty`
- `for_test_database_name`
- `for_test_schema_name`
- `for_test_table_name`
- `for_test_undefined`
- `into`
- `new`
- `pk_indices`
- `pk_order_types`
- `qualified_table_name`
- `represents`
- `risingwave_common`
- `risingwave_connector`
- `schema`
- `schema_name`
- `schema_table_name`
- `sort_util`
- `table_id`
- `table_name`
- `table_reader`
- `table_type`
- `to_owned`
- `too_many_arguments`

## Code Structure

### Functions/Methods (11 found)

- `new()`
- `for_test_undefined()`
- `table_id()`
- `pk_order_types()`
- `schema()`
- `pk_indices()`
- `schema_table_name()`
- `create_table_reader()`
- `qualified_table_name()`
- `database_name()`
- `current_cdc_offset()`

### Types/Classes (2 found)

- `represents`
- `ExternalStorageTable`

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
