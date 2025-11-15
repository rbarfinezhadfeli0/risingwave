# Documentation: rw_tables.rs

## File Metadata
- **Path:** `src/frontend/src/catalog/system_catalog/rw_catalog/rw_tables.rs`
- **Type:** .rs
- **Size:** 2905 characters, 74 lines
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

use risingwave_common::types::{Fields, Timestamptz};
use risingwave_frontend_macro::system_catalog;
use risingwave_pb::user::grant_privilege::Object as GrantObject;

use crate::catalog::system_catalog::{SysCatalogReaderImpl, get_acl_items};
use crate::error::Result;

#[derive(Fields)]
struct RwTable {
    #[primary_key]
    id: i32,
    name: String,
    schema_id: i32,
    owner: i32,
    definition: String,
    append_only: bool,
    acl: Vec<String>,
    initialized_at: Option<Timestamptz>,
    created_at: Option<Timestamptz>,
    initialized_at_cluster_version: Option<String>,
    created_at_cluster_version: Option<String>,
}

#[system_catalog(table, "rw_catalog.rw_tables")]
fn read_rw_table_info(reader: &SysCatalogReaderImpl) -> Result<Vec<RwTable>> {
    let catalog_reader = reader.catalog_reader.read_guard();
    let schemas = catalog_reader.iter_schemas(&reader.auth_context.database)?;
    let user_reader = reader.user_info_reader.read_guard();
    let users = user_reader.get_all_users();
    let current_user = user_reader
        .get_user_by_name(&reader.auth_context.user_name)
        .expect("user not found");
    let username_map = user_reader.get_user_name_map();

    Ok(schemas
        .flat_map(|schema| {
            schema
                .iter_user_table_with_acl(current_user)
                .map(|table| RwTable {
                    id: table.id.table_id as i32,
                    name: table.name().to_owned(),
                    schema_id: schema.id() as i32,
                    owner: table.owner as i32,
                    definition: table.create_sql_purified(),
                    append_only: table.append_only,
                    acl: get_acl_items(
                        &GrantObject::TableId(table.id.table_id),
                        true,
                        &users,
                        username_map,
                    ),
                    initialized_at: table.initialized_at_epoch.map(|e| e.as_timestamptz()),
                    created_at: table.created_at_epoch.map(|e| e.as_timestamptz()),
                    initialized_at_cluster_version: table.initialized_at_cluster_version.clone(),
                    created_at_cluster_version: table.created_at_cluster_version.clone(),
                })
        })
        .collect())
}

```

## High-Level Overview

This file (`rw_tables.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 74
- Total characters: 2905
- Identifiers found: 47

### Extracted Identifiers

The following 47 identifiers were extracted from this file:

- `GrantObject`
- `RisingWave`
- `RwTable`
- `SysCatalogReaderImpl`
- `TableId`
- `append_only`
- `as_timestamptz`
- `auth_context`
- `catalog_reader`
- `clone`
- `collect`
- `create_sql_purified`
- `created_at`
- `created_at_cluster_version`
- `created_at_epoch`
- `current_user`
- `derive`
- `expect`
- `flat_map`
- `get_acl_items`
- `get_all_users`
- `get_user_by_name`
- `get_user_name_map`
- `grant_privilege`
- `initialized_at`
- `initialized_at_cluster_version`
- `initialized_at_epoch`
- `iter_schemas`
- `iter_user_table_with_acl`
- `map`
- `name`
- `primary_key`
- `read_guard`
- `read_rw_table_info`
- `risingwave_common`
- `risingwave_frontend_macro`
- `risingwave_pb`
- `rw_catalog`
- `rw_tables`
- `schema_id`
- `system_catalog`
- `table_id`
- `to_owned`
- `user_info_reader`
- `user_name`
- `user_reader`
- `username_map`

## Code Structure

### Functions/Methods (1 found)

- `read_rw_table_info()`

### Types/Classes (1 found)

- `RwTable`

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
