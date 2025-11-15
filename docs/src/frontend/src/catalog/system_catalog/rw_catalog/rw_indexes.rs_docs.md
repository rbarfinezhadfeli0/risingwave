# Documentation: rw_indexes.rs

## File Metadata
- **Path:** `src/frontend/src/catalog/system_catalog/rw_catalog/rw_indexes.rs`
- **Type:** .rs
- **Size:** 3731 characters, 94 lines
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

use crate::catalog::system_catalog::SysCatalogReaderImpl;
use crate::error::Result;

#[derive(Fields)]
struct RwIndex {
    #[primary_key]
    id: i32,
    name: String,
    primary_table_id: i32,
    key_columns: Vec<i16>,
    include_columns: Vec<i16>,
    schema_id: i32,
    owner: i32,
    definition: String,
    acl: Vec<String>,
    initialized_at: Option<Timestamptz>,
    created_at: Option<Timestamptz>,
    initialized_at_cluster_version: Option<String>,
    created_at_cluster_version: Option<String>,
}

#[system_catalog(table, "rw_catalog.rw_indexes")]
fn read_rw_indexes(reader: &SysCatalogReaderImpl) -> Result<Vec<RwIndex>> {
    let catalog_reader = reader.catalog_reader.read_guard();
    let schemas = catalog_reader.iter_schemas(&reader.auth_context.database)?;
    let user_reader = reader.user_info_reader.read_guard();
    let current_user = user_reader
        .get_user_by_name(&reader.auth_context.user_name)
        .expect("user not found");

    Ok(schemas
        .flat_map(|schema| {
            schema
                .iter_index_with_acl(current_user)
                .map(|index| RwIndex {
                    id: index.id.index_id as i32,
                    name: index.name.clone(),
                    primary_table_id: index.primary_table.id().table_id as i32,
                    key_columns: index
                        .index_item
                        .iter()
                        .take(index.index_columns_len as usize)
                        .map(|index| {
                            let ind = if let Some(input_ref) = index.as_input_ref() {
                                input_ref.index() + 1
                            } else {
                                0
                            };
                            ind as i16
                        })
                        .collect(),
                    include_columns: index
                        .index_item
                        .iter()
                        .skip(index.index_columns_len as usize)
                        .map(|index| {
                            let ind = if let Some(input_ref) = index.as_input_ref() {
                                input_ref.index() + 1
                            } else {
                                0
                            };
                            ind as i16
                        })
                        .collect(),
                    schema_id: schema.id() as i32,
                    owner: index.index_table.owner as i32,
                    definition: index.index_table.create_sql(),
                    acl: vec![],
                    initialized_at: index.initialized_at_epoch.map(|e| e.as_timestamptz()),
                    created_at: index.created_at_epoch.map(|e| e.as_timestamptz()),
                    initialized_at_cluster_version: index.initialized_at_cluster_version.clone(),
                    created_at_cluster_version: index.created_at_cluster_version.clone(),
                })
        })
        .collect())
}

```

## High-Level Overview

This file (`rw_indexes.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 94
- Total characters: 3731
- Identifiers found: 51

### Extracted Identifiers

The following 51 identifiers were extracted from this file:

- `RisingWave`
- `RwIndex`
- `Some`
- `SysCatalogReaderImpl`
- `as_input_ref`
- `as_timestamptz`
- `auth_context`
- `catalog_reader`
- `clone`
- `collect`
- `create_sql`
- `created_at`
- `created_at_cluster_version`
- `created_at_epoch`
- `current_user`
- `derive`
- `expect`
- `flat_map`
- `get_user_by_name`
- `include_columns`
- `index`
- `index_columns_len`
- `index_id`
- `index_item`
- `index_table`
- `initialized_at`
- `initialized_at_cluster_version`
- `initialized_at_epoch`
- `input_ref`
- `iter`
- `iter_index_with_acl`
- `iter_schemas`
- `key_columns`
- `map`
- `primary_key`
- `primary_table`
- `primary_table_id`
- `read_guard`
- `read_rw_indexes`
- `risingwave_common`
- `risingwave_frontend_macro`
- `rw_catalog`
- `rw_indexes`
- `schema_id`
- `skip`
- `system_catalog`
- `table_id`
- `take`
- `user_info_reader`
- `user_name`

_(... and 1 more)_

## Code Structure

### Functions/Methods (1 found)

- `read_rw_indexes()`

### Types/Classes (1 found)

- `RwIndex`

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
