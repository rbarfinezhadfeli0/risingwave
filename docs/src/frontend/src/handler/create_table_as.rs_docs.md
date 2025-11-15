# Documentation: create_table_as.rs

## File Metadata
- **Path:** `src/frontend/src/handler/create_table_as.rs`
- **Type:** .rs
- **Size:** 5399 characters, 156 lines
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

use either::Either;
use pgwire::pg_response::StatementType;
use risingwave_common::catalog::{ColumnCatalog, ColumnDesc};
use risingwave_pb::ddl_service::TableJobType;
use risingwave_sqlparser::ast::{ColumnDef, ObjectName, OnConflict, Query, Statement};

use super::{HandlerArgs, RwPgResponse};
use crate::binder::BoundStatement;
use crate::error::{ErrorCode, Result};
use crate::handler::create_table::{
    ColumnIdGenerator, CreateTableProps, gen_create_table_plan_without_source,
};
use crate::handler::query::handle_query;
use crate::stream_fragmenter::GraphJobType;
use crate::{Binder, OptimizerContext, build_graph};

pub async fn handle_create_as(
    handler_args: HandlerArgs,
    table_name: ObjectName,
    if_not_exists: bool,
    query: Box<Query>,
    column_defs: Vec<ColumnDef>,
    append_only: bool,
    on_conflict: Option<OnConflict>,
    with_version_column: Option<String>,
    ast_engine: risingwave_sqlparser::ast::Engine,
) -> Result<RwPgResponse> {
    if column_defs.iter().any(|column| column.data_type.is_some()) {
        return Err(ErrorCode::InvalidInputSyntax(
            "Should not specify data type in CREATE TABLE AS".into(),
        )
        .into());
    }
    let engine = match ast_engine {
        risingwave_sqlparser::ast::Engine::Hummock => risingwave_common::catalog::Engine::Hummock,
        risingwave_sqlparser::ast::Engine::Iceberg => risingwave_common::catalog::Engine::Iceberg,
    };

    let session = handler_args.session.clone();

    if let Either::Right(resp) = session.check_relation_name_duplicated(
        table_name.clone(),
        StatementType::CREATE_TABLE,
        if_not_exists,
    )? {
        return Ok(resp);
    }

    let mut col_id_gen = ColumnIdGenerator::new_initial();

    // Generate catalog descs from query
    let mut columns: Vec<_> = {
        let mut binder = Binder::new(&session);
        let bound = binder.bind(Statement::Query(query.clone()))?;
        if let BoundStatement::Query(query) = bound {
            // Create ColumnCatelog by Field
            query
                .schema()
                .fields()
                .iter()
                .map(|field| ColumnCatalog {
                    column_desc: ColumnDesc::from_field_without_column_id(field),
                    is_hidden: false,
                })
                .collect()
        } else {
            unreachable!()
        }
    };

    // Generate column id.
    for c in &mut columns {
        col_id_gen.generate(c)?;
    }

    if column_defs.len() > columns.len() {
        return Err(ErrorCode::InvalidInputSyntax(
            "too many column names were specified".to_owned(),
        )
        .into());
    }

    // Override column name if it specified in creaet statement.
    column_defs.iter().enumerate().for_each(|(idx, column)| {
        columns[idx].column_desc.name = column.name.real_value();
    });

    let (graph, source, table) = {
        let context = OptimizerContext::from_handler_args(handler_args.clone());
        let (_, secret_refs, connection_refs) = context.with_options().clone().into_parts();
        if !secret_refs.is_empty() || !connection_refs.is_empty() {
            return Err(crate::error::ErrorCode::InvalidParameterValue(
                "Secret reference and Connection reference are not allowed in options for CREATE TABLE AS".to_owned(),
            )
            .into());
        }
        let (plan, table) = gen_create_table_plan_without_source(
            context,
            table_name.clone(),
            columns,
            vec![],
            vec![],
            vec![], // No watermark should be defined in for `CREATE TABLE AS`
            col_id_gen.into_version(),
            CreateTableProps {
                // Note: by providing and persisting an empty definition, querying the definition of the table
                // will hit the purification logic, which will construct it based on the catalog.
                definition: "".to_owned(),
                append_only,
                on_conflict: on_conflict.into(),
                with_version_column,
                webhook_info: None,
                engine,
            },
        )?;
        let graph = build_graph(plan, Some(GraphJobType::Table))?;

        (graph, None, table)
    };

    tracing::trace!(
        "name={}, graph=\n{}",
        table_name,
        serde_json::to_string_pretty(&graph).unwrap()
    );

    let catalog_writer = session.catalog_writer()?;
    catalog_writer
        .create_table(source, table, graph, TableJobType::Unspecified)
        .await?;

    // Generate insert
    let insert = Statement::Insert {
        table_name,
        columns: vec![],
        source: query,
        returning: vec![],
    };

    handle_query(handler_args, insert, vec![]).await
}

```

## High-Level Overview

This file (`create_table_as.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 156
- Total characters: 5399
- Identifiers found: 79

### Extracted Identifiers

The following 79 identifiers were extracted from this file:

- `BoundStatement`
- `ColumnCatalog`
- `ColumnCatelog`
- `ColumnDef`
- `ColumnDesc`
- `ColumnIdGenerator`
- `CreateTableProps`
- `Err`
- `ErrorCode`
- `GraphJobType`
- `HandlerArgs`
- `InvalidInputSyntax`
- `InvalidParameterValue`
- `ObjectName`
- `OnConflict`
- `OptimizerContext`
- `Query`
- `Right`
- `RisingWave`
- `RwPgResponse`
- `Some`
- `StatementType`
- `TableJobType`
- `any`
- `append_only`
- `ast_engine`
- `bind`
- `build_graph`
- `catalog_writer`
- `check_relation_name_duplicated`
- `clone`
- `col_id_gen`
- `collect`
- `column_defs`
- `column_desc`
- `connection_refs`
- `create_table`
- `data_type`
- `ddl_service`
- `enumerate`
- `fields`
- `for_each`
- `from_field_without_column_id`
- `from_handler_args`
- `gen_create_table_plan_without_source`
- `generate`
- `handle_create_as`
- `handle_query`
- `handler_args`
- `if_not_exists`

_(... and 29 more)_

## Code Structure

### Functions/Methods (1 found)

- `handle_create_as()`

### Types/Classes (1 found)

- `it`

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
