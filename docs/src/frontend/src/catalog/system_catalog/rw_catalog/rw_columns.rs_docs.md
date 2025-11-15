# Documentation: rw_columns.rs

## File Metadata
- **Path:** `src/frontend/src/catalog/system_catalog/rw_catalog/rw_columns.rs`
- **Type:** .rs
- **Size:** 7338 characters, 188 lines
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

use crate::catalog::schema_catalog::SchemaCatalog;
use crate::catalog::system_catalog::SysCatalogReaderImpl;
use crate::error::Result;
use crate::expr::{ExprDisplay, ExprImpl};
use crate::user::user_catalog::UserCatalog;

#[derive(Fields)]
#[primary_key(relation_id, name)]
struct RwColumn {
    relation_id: i32,
    // belonged relation id
    name: String,
    // column name
    position: i32,
    // 1-indexed position
    is_hidden: bool,
    is_primary_key: bool,
    is_distribution_key: bool,
    is_generated: bool,
    is_nullable: bool,
    generation_expression: Option<String>,
    data_type: String,
    type_oid: i32,
    type_len: i16,
    udt_type: String,
}

#[system_catalog(table, "rw_catalog.rw_columns")]
fn read_rw_columns(reader: &SysCatalogReaderImpl) -> Result<Vec<RwColumn>> {
    let catalog_reader = reader.catalog_reader.read_guard();
    let user_reader = reader.user_info_reader.read_guard();
    let current_user = user_reader
        .get_user_by_name(&reader.auth_context.user_name)
        .expect("user not found");
    let schemas = catalog_reader.iter_schemas(&reader.auth_context.database)?;

    Ok(schemas
        .flat_map(|s| read_rw_columns_in_schema(current_user, s))
        .collect())
}

fn read_rw_columns_in_schema(current_user: &UserCatalog, schema: &SchemaCatalog) -> Vec<RwColumn> {
    let view_rows = schema.iter_view_with_acl(current_user).flat_map(|view| {
        view.columns
            .iter()
            .enumerate()
            .map(|(index, column)| RwColumn {
                relation_id: view.id as i32,
                name: column.name.clone(),
                position: index as i32 + 1,
                is_hidden: false,
                is_primary_key: false,
                is_distribution_key: false,
                is_generated: false,
                is_nullable: false,
                generation_expression: None,
                data_type: column.data_type().to_string(),
                type_oid: column.data_type().to_oid(),
                type_len: column.data_type().type_len(),
                udt_type: column.data_type().pg_name().into(),
            })
    });

    let sink_rows = schema.iter_sink_with_acl(current_user).flat_map(|sink| {
        sink.full_columns()
            .iter()
            .enumerate()
            .map(|(index, column)| RwColumn {
                relation_id: sink.id.sink_id as i32,
                name: column.name().into(),
                position: index as i32 + 1,
                is_hidden: column.is_hidden,
                is_primary_key: sink.downstream_pk.contains(&index),
                is_distribution_key: sink.distribution_key.contains(&index),
                is_generated: false,
                is_nullable: column.nullable(),
                generation_expression: None,
                data_type: column.data_type().to_string(),
                type_oid: column.data_type().to_oid(),
                type_len: column.data_type().type_len(),
                udt_type: column.data_type().pg_name().into(),
            })
    });

    let catalog_rows = schema.iter_system_tables().flat_map(|table| {
        table
            .columns
            .iter()
            .enumerate()
            .map(move |(index, column)| RwColumn {
                relation_id: table.id.table_id as i32,
                name: column.name().into(),
                position: index as i32 + 1,
                is_hidden: column.is_hidden,
                is_primary_key: table.pk.contains(&index),
                is_distribution_key: false,
                is_generated: false,
                is_nullable: column.nullable(),
                generation_expression: None,
                data_type: column.data_type().to_string(),
                type_oid: column.data_type().to_oid(),
                type_len: column.data_type().type_len(),
                udt_type: column.data_type().pg_name().into(),
            })
    });

    let table_rows = schema
        .iter_table_mv_indices_with_acl(current_user)
        .flat_map(|table| {
            let schema = table.column_schema();
            table
                .columns
                .iter()
                .enumerate()
                .map(move |(index, column)| RwColumn {
                    relation_id: table.id.table_id as i32,
                    name: column.name().into(),
                    position: index as i32 + 1,
                    is_hidden: column.is_hidden,
                    is_primary_key: table.pk().iter().any(|idx| idx.column_index == index),
                    is_distribution_key: table.distribution_key.contains(&index),
                    is_generated: column.is_generated(),
                    is_nullable: column.nullable(),
                    generation_expression: column.generated_expr().map(|expr_node| {
                        let expr = ExprImpl::from_expr_proto(expr_node).unwrap();
                        let expr_display = ExprDisplay {
                            expr: &expr,
                            input_schema: &schema,
                        };
                        expr_display.to_string()
                    }),
                    data_type: column.data_type().to_string(),
                    type_oid: column.data_type().to_oid(),
                    type_len: column.data_type().type_len(),
                    udt_type: column.data_type().pg_name().into(),
                })
        });

    let schema_rows = schema
        .iter_source_with_acl(current_user)
        .filter(|source| source.associated_table_id.is_none())
        .flat_map(|source| {
            source
                .columns
                .iter()
                .enumerate()
                .map(move |(index, column)| RwColumn {
                    relation_id: source.id as i32,
                    name: column.name().into(),
                    position: index as i32 + 1,
                    is_hidden: column.is_hidden,
                    is_primary_key: source.pk_col_ids.contains(&column.column_id()),
                    is_distribution_key: false,
                    is_generated: false,
                    is_nullable: column.nullable(),
                    generation_expression: None,
                    data_type: column.data_type().to_string(),
                    type_oid: column.data_type().to_oid(),
                    type_len: column.data_type().type_len(),
                    udt_type: column.data_type().pg_name().into(),
                })
        });

    view_rows
        .chain(sink_rows)
        .chain(catalog_rows)
        .chain(table_rows)
        .chain(schema_rows)
        .collect()
}

```

## High-Level Overview

This file (`rw_columns.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 188
- Total characters: 7338
- Identifiers found: 82

### Extracted Identifiers

The following 82 identifiers were extracted from this file:

- `ExprDisplay`
- `ExprImpl`
- `RisingWave`
- `RwColumn`
- `SchemaCatalog`
- `SysCatalogReaderImpl`
- `UserCatalog`
- `any`
- `associated_table_id`
- `auth_context`
- `catalog_reader`
- `catalog_rows`
- `chain`
- `clone`
- `collect`
- `column_id`
- `column_index`
- `column_schema`
- `contains`
- `current_user`
- `data_type`
- `derive`
- `distribution_key`
- `downstream_pk`
- `enumerate`
- `expect`
- `expr_display`
- `expr_node`
- `filter`
- `flat_map`
- `from_expr_proto`
- `full_columns`
- `generated_expr`
- `generation_expression`
- `get_user_by_name`
- `input_schema`
- `into`
- `is_distribution_key`
- `is_generated`
- `is_hidden`
- `is_none`
- `is_nullable`
- `is_primary_key`
- `iter`
- `iter_schemas`
- `iter_sink_with_acl`
- `iter_source_with_acl`
- `iter_system_tables`
- `iter_table_mv_indices_with_acl`
- `iter_view_with_acl`

_(... and 32 more)_

## Code Structure

### Functions/Methods (2 found)

- `read_rw_columns()`
- `read_rw_columns_in_schema()`

### Types/Classes (1 found)

- `RwColumn`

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
