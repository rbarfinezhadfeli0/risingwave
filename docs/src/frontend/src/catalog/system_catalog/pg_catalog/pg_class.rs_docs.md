# Documentation: pg_class.rs

## File Metadata
- **Path:** `src/frontend/src/catalog/system_catalog/pg_catalog/pg_class.rs`
- **Type:** .rs
- **Size:** 7700 characters, 183 lines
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

use risingwave_common::types::Fields;
use risingwave_frontend_macro::system_catalog;

use crate::catalog::OwnedByUserCatalog;
use crate::catalog::system_catalog::SysCatalogReaderImpl;
use crate::error::Result;

/// The catalog `pg_class` catalogs tables and most everything else that has columns or is otherwise
/// similar to a table. Ref: [`https://www.postgresql.org/docs/current/catalog-pg-class.html`]
#[derive(Fields)]
struct PgClass {
    #[primary_key]
    oid: i32,
    relname: String,
    relnamespace: i32,
    relowner: i32,
    // p = permanent table, u = unlogged table, t = temporary table
    relpersistence: String,
    // r = ordinary table, i = index, S = sequence, t = TOAST table, v = view, m = materialized view,
    // c = composite type, f = foreign table, p = partitioned table, I = partitioned index
    relkind: String,
    relpages: i16,
    relam: i32,
    reltablespace: i32,
    reloptions: Vec<String>,
    relispartition: bool,
    // PG uses pg_node_tree type but RW doesn't support it
    relpartbound: Option<String>,
}

#[system_catalog(table, "pg_catalog.pg_class")]
fn read_pg_class_info(reader: &SysCatalogReaderImpl) -> Result<Vec<PgClass>> {
    let catalog_reader = reader.catalog_reader.read_guard();
    let schemas = catalog_reader.iter_schemas(&reader.auth_context.database)?;

    Ok(schemas
        .flat_map(|schema| {
            schema
                .iter_user_table()
                .map(|table| PgClass {
                    oid: table.id.table_id as i32,
                    relname: table.name.clone(),
                    relnamespace: table.schema_id as i32,
                    relowner: table.owner as i32,
                    relpersistence: "p".to_owned(),
                    relkind: "r".to_owned(),
                    relpages: 0,
                    relam: 0,
                    reltablespace: 0,
                    reloptions: vec![],
                    relispartition: false,
                    relpartbound: None,
                })
                .chain(schema.iter_all_mvs().map(|mview| PgClass {
                    oid: mview.id.table_id as i32,
                    relname: mview.name.clone(),
                    relnamespace: mview.schema_id as i32,
                    relowner: mview.owner as i32,
                    relpersistence: "p".to_owned(),
                    relkind: "m".to_owned(),
                    relpages: 0,
                    relam: 0,
                    reltablespace: 0,
                    reloptions: vec![],
                    relispartition: false,
                    relpartbound: None,
                }))
                .chain(schema.iter_system_tables().map(|table| PgClass {
                    oid: table.id.table_id as i32,
                    relname: table.name.clone(),
                    relnamespace: schema.id() as i32,
                    relowner: table.owner as i32,
                    relpersistence: "p".to_owned(),
                    relkind: "r".to_owned(),
                    relpages: 0,
                    relam: 0,
                    reltablespace: 0,
                    reloptions: vec![],
                    relispartition: false,
                    relpartbound: None,
                }))
                .chain(schema.iter_index().map(|index| PgClass {
                    oid: index.id.index_id as i32,
                    relname: index.name.clone(),
                    relnamespace: schema.id() as i32,
                    relowner: index.owner() as i32,
                    relpersistence: "p".to_owned(),
                    relkind: "i".to_owned(),
                    relpages: 0,
                    relam: 0,
                    reltablespace: 0,
                    reloptions: vec![],
                    relispartition: false,
                    relpartbound: None,
                }))
                .chain(schema.iter_view().map(|view| PgClass {
                    oid: view.id as i32,
                    relname: view.name.clone(),
                    relnamespace: schema.id() as i32,
                    relowner: view.owner as i32,
                    relpersistence: "p".to_owned(),
                    relkind: "v".to_owned(),
                    relpages: 0,
                    relam: 0,
                    reltablespace: 0,
                    reloptions: vec![],
                    relispartition: false,
                    relpartbound: None,
                }))
                .chain(schema.iter_source().map(|source| PgClass {
                    oid: source.id as i32,
                    relname: source.name.clone(),
                    relnamespace: schema.id() as i32,
                    relowner: source.owner as i32,
                    relpersistence: "p".to_owned(),
                    relkind: "s".to_owned(), // s for the source in rw.
                    relpages: 0,
                    relam: 0,
                    reltablespace: 0,
                    reloptions: vec![],
                    relispartition: false,
                    relpartbound: None,
                }))
                .chain(schema.iter_sink().map(|sink| PgClass {
                    oid: sink.id.sink_id as i32,
                    relname: sink.name.clone(),
                    relnamespace: schema.id() as i32,
                    relowner: sink.owner.user_id as i32,
                    relpersistence: "p".to_owned(),
                    relkind: "k".to_owned(), // k for the sink in rw.
                    relpages: 0,
                    relam: 0,
                    reltablespace: 0,
                    reloptions: vec![],
                    relispartition: false,
                    relpartbound: None,
                }))
                .chain(schema.iter_subscription().map(|subscription| PgClass {
                    oid: subscription.id.subscription_id as i32,
                    relname: subscription.name.clone(),
                    relnamespace: schema.id() as i32,
                    relowner: subscription.owner.user_id as i32,
                    relpersistence: "p".to_owned(),
                    relkind: "u".to_owned(), // u for the subscription in rw.
                    relpages: 0,
                    relam: 0,
                    reltablespace: 0,
                    reloptions: vec![],
                    relispartition: false,
                    relpartbound: None,
                }))
                .chain(schema.iter_connections().map(|connection| PgClass {
                    oid: connection.id as i32,
                    relname: connection.name.clone(),
                    relnamespace: schema.id() as i32,
                    relowner: connection.owner as i32,
                    relpersistence: "p".to_owned(),
                    relkind: "c".to_owned(), // c for the connection in rw.
                    relpages: 0,
                    relam: 0,
                    reltablespace: 0,
                    reloptions: vec![],
                    relispartition: false,
                    relpartbound: None,
                }))
        })
        .collect())
}

```

## High-Level Overview

This file (`pg_class.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 183
- Total characters: 7700
- Identifiers found: 40

### Extracted Identifiers

The following 40 identifiers were extracted from this file:

- `OwnedByUserCatalog`
- `PgClass`
- `RisingWave`
- `SysCatalogReaderImpl`
- `auth_context`
- `but`
- `catalog_reader`
- `chain`
- `clone`
- `collect`
- `derive`
- `flat_map`
- `index_id`
- `iter_all_mvs`
- `iter_connections`
- `iter_index`
- `iter_schemas`
- `iter_sink`
- `iter_source`
- `iter_subscription`
- `iter_system_tables`
- `iter_user_table`
- `iter_view`
- `map`
- `owner`
- `pg_catalog`
- `pg_class`
- `pg_node_tree`
- `primary_key`
- `read_guard`
- `read_pg_class_info`
- `risingwave_common`
- `risingwave_frontend_macro`
- `schema_id`
- `sink_id`
- `subscription_id`
- `system_catalog`
- `table_id`
- `to_owned`
- `user_id`

## Code Structure

### Functions/Methods (1 found)

- `read_pg_class_info()`

### Types/Classes (1 found)

- `PgClass`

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
