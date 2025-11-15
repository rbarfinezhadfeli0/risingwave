# Documentation: iceberg_tables.rs

## File Metadata
- **Path:** `src/frontend/src/catalog/system_catalog/rw_catalog/iceberg_tables.rs`
- **Type:** .rs
- **Size:** 3165 characters, 82 lines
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

use anyhow::anyhow;
use risingwave_common::acl::AclMode;
use risingwave_common::types::Fields;
use risingwave_frontend_macro::system_catalog;
use risingwave_pb::user::grant_privilege::Object as GrantObject;

use crate::catalog::root_catalog::SchemaPath;
use crate::catalog::system_catalog::SysCatalogReaderImpl;
use crate::error::Result;

// JDBC/SQL catalog integration docs: https://iceberg.apache.org/docs/latest/jdbc/#configurations
// `iceberg_tables` definition in iceberg java sdk https://github.com/apache/iceberg/blob/4850b622c778deb4b234880bfd7643070e0a5458/core/src/main/java/org/apache/iceberg/jdbc/JdbcUtil.java#L125-L146
// This system table is used to store the iceberg tables' metadata and only show the tables that the user has access to,
// so it can be used by other query engine to fetch iceberg catalog and provide an access control layer.

#[derive(Fields)]
#[primary_key(catalog_name, table_namespace, table_name)]
struct IcebergTables {
    pub catalog_name: String,
    pub table_namespace: String,
    pub table_name: String,
    pub metadata_location: Option<String>,
    pub previous_metadata_location: Option<String>,
    pub iceberg_type: Option<String>,
}

#[system_catalog(table, "rw_catalog.iceberg_tables")]
async fn read(reader: &SysCatalogReaderImpl) -> Result<Vec<IcebergTables>> {
    let rows = reader.meta_client.list_hosted_iceberg_tables().await?;

    let catalog_reader = reader.catalog_reader.read_guard();
    let user_reader = reader.user_info_reader.read_guard();
    let user = user_reader
        .get_user_by_name(&reader.auth_context.user_name)
        .ok_or_else(|| anyhow!("User not found"))?;

    let mut res = Vec::new();
    for row in rows {
        let record = IcebergTables {
            catalog_name: row.catalog_name,
            table_namespace: row.table_namespace,
            table_name: row.table_name,
            metadata_location: row.metadata_location,
            previous_metadata_location: row.previous_metadata_location,
            iceberg_type: row.iceberg_type,
        };
        let table = catalog_reader
            .get_created_table_by_name(
                &record.catalog_name,
                SchemaPath::Name(&record.table_namespace),
                &record.table_name,
            )?
            .0;

        if user.is_super
            || table.owner == user.id
            || user.has_privilege(
                &GrantObject::TableId(table.id().table_id()),
                AclMode::Select,
            )
        {
            res.push(record);
        }
    }

    Ok(res)
}

```

## High-Level Overview

This file (`iceberg_tables.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 82
- Total characters: 3165
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `AclMode`
- `GrantObject`
- `IcebergTables`
- `JdbcUtil`
- `Name`
- `RisingWave`
- `SchemaPath`
- `SysCatalogReaderImpl`
- `TableId`
- `auth_context`
- `catalog_name`
- `catalog_reader`
- `derive`
- `get_created_table_by_name`
- `get_user_by_name`
- `grant_privilege`
- `has_privilege`
- `iceberg_tables`
- `iceberg_type`
- `is_super`
- `list_hosted_iceberg_tables`
- `meta_client`
- `metadata_location`
- `new`
- `ok_or_else`
- `previous_metadata_location`
- `primary_key`
- `push`
- `read`
- `read_guard`
- `risingwave_common`
- `risingwave_frontend_macro`
- `risingwave_pb`
- `root_catalog`
- `rw_catalog`
- `system_catalog`
- `table_id`
- `table_name`
- `table_namespace`
- `user_info_reader`
- `user_name`
- `user_reader`

## Code Structure

### Functions/Methods (1 found)

- `read()`

### Types/Classes (1 found)

- `IcebergTables`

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
