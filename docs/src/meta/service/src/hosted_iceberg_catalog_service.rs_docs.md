# Documentation: hosted_iceberg_catalog_service.rs

## File Metadata
- **Path:** `src/meta/service/src/hosted_iceberg_catalog_service.rs`
- **Type:** .rs
- **Size:** 2815 characters, 75 lines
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

use risingwave_meta::manager::MetaSrvEnv;
use risingwave_pb::meta::hosted_iceberg_catalog_service_server::HostedIcebergCatalogService;
use risingwave_pb::meta::{
    ListIcebergTablesRequest, ListIcebergTablesResponse, list_iceberg_tables_response,
};
use sea_orm::{ConnectionTrait, DeriveIden, EnumIter, Statement, TryGetableMany};
use thiserror_ext::AsReport;
use tonic::{Request, Response, Status};

#[derive(Clone)]
pub struct HostedIcebergCatalogServiceImpl {
    env: MetaSrvEnv,
}

impl HostedIcebergCatalogServiceImpl {
    pub fn new(env: MetaSrvEnv) -> Self {
        HostedIcebergCatalogServiceImpl { env }
    }
}

#[derive(EnumIter, DeriveIden)]
enum IcebergTableCols {
    CatalogName,
    TableNamespace,
    TableName,
    MetadataLocation,
    PreviousMetadataLocation,
}

#[async_trait::async_trait]
impl HostedIcebergCatalogService for HostedIcebergCatalogServiceImpl {
    #[cfg_attr(coverage, coverage(off))]
    async fn list_iceberg_tables(
        &self,
        _request: Request<ListIcebergTablesRequest>,
    ) -> Result<Response<ListIcebergTablesResponse>, Status> {
        let rows: Vec<(String, String, String, Option<String>, Option<String>)> =
            <(String, String, String, Option<String>, Option<String>)>::find_by_statement::<IcebergTableCols>(Statement::from_sql_and_values(
                self.env.meta_store().conn.get_database_backend(),
                r#"SELECT catalog_name, table_namespace, table_name, metadata_location, previous_metadata_location FROM iceberg_tables"#,
                [],
            ))
                .all(&self.env.meta_store().conn)
                .await.map_err(|e| Status::internal(format!("Failed to list iceberg tables: {}", e.as_report())))?;

        let iceberg_tables = rows
            .into_iter()
            .map(|row| list_iceberg_tables_response::IcebergTable {
                catalog_name: row.0,
                table_namespace: row.1,
                table_name: row.2,
                metadata_location: row.3,
                previous_metadata_location: row.4,
                iceberg_type: None,
            })
            .collect();

        return Ok(Response::new(ListIcebergTablesResponse { iceberg_tables }));
    }
}

```

## High-Level Overview

This file (`hosted_iceberg_catalog_service.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 75
- Total characters: 2815
- Identifiers found: 48

### Extracted Identifiers

The following 48 identifiers were extracted from this file:

- `AsReport`
- `CatalogName`
- `ConnectionTrait`
- `DeriveIden`
- `EnumIter`
- `HostedIcebergCatalogService`
- `HostedIcebergCatalogServiceImpl`
- `IcebergTable`
- `IcebergTableCols`
- `ListIcebergTablesRequest`
- `ListIcebergTablesResponse`
- `MetaSrvEnv`
- `MetadataLocation`
- `PreviousMetadataLocation`
- `RisingWave`
- `TableName`
- `TableNamespace`
- `TryGetableMany`
- `all`
- `as_report`
- `async_trait`
- `catalog_name`
- `cfg_attr`
- `collect`
- `coverage`
- `derive`
- `find_by_statement`
- `from_sql_and_values`
- `get_database_backend`
- `hosted_iceberg_catalog_service_server`
- `iceberg_tables`
- `iceberg_type`
- `internal`
- `into_iter`
- `list_iceberg_tables`
- `list_iceberg_tables_response`
- `map`
- `map_err`
- `meta_store`
- `metadata_location`
- `new`
- `previous_metadata_location`
- `risingwave_meta`
- `risingwave_pb`
- `sea_orm`
- `table_name`
- `table_namespace`
- `thiserror_ext`

## Code Structure

### Functions/Methods (2 found)

- `new()`
- `list_iceberg_tables()`

### Types/Classes (2 found)

- `HostedIcebergCatalogServiceImpl`
- `IcebergTableCols`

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
