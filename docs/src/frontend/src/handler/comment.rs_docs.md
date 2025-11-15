# Documentation: comment.rs

## File Metadata
- **Path:** `src/frontend/src/handler/comment.rs`
- **Type:** .rs
- **Size:** 3995 characters, 102 lines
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

use pgwire::pg_response::{PgResponse, StatementType};
use risingwave_pb::catalog::PbComment;
use risingwave_sqlparser::ast::{CommentObject, ObjectName};

use super::{HandlerArgs, RwPgResponse};
use crate::Binder;
use crate::error::{ErrorCode, Result};

pub async fn handle_comment(
    handler_args: HandlerArgs,
    object_type: CommentObject,
    object_name: ObjectName,
    comment: Option<String>,
) -> Result<RwPgResponse> {
    let session = handler_args.session;
    let comment = comment.filter(|s| !s.is_empty());

    let comment = {
        let mut binder = Binder::new_for_ddl(&session);
        // only `Column` and `Table` object are now supported
        match object_type {
            CommentObject::Column => {
                let [tab @ .., col] = object_name.0.as_slice() else {
                    return Err(ErrorCode::BindError(format!(
                        "Invalid column: {}",
                        object_name.real_value()
                    ))
                    .into());
                };

                let (schema, table) = Binder::resolve_schema_qualified_name(
                    &session.database(),
                    ObjectName(tab.to_vec()),
                )?;

                let (database_id, schema_id) =
                    session.get_database_and_schema_id_for_create(schema.clone())?;
                let table = binder.bind_table(schema.as_deref(), &table)?;
                if table.table_catalog.owner != session.user_id() && !session.is_super_user() {
                    return Err(ErrorCode::PermissionDenied(format!(
                        "must be owner of relation {}",
                        table.table_catalog.name
                    ))
                    .into());
                }
                binder.bind_columns_to_context(col.real_value(), &table.table_catalog.columns)?;

                let column = binder.bind_column(object_name.0.as_slice())?;

                PbComment {
                    table_id: table.table_id.into(),
                    schema_id,
                    database_id,
                    column_index: column.as_input_ref().map(|input_ref| input_ref.index as _),
                    description: comment,
                }
            }
            CommentObject::Table => {
                let (schema, table) =
                    Binder::resolve_schema_qualified_name(&session.database(), object_name)?;
                let (database_id, schema_id) =
                    session.get_database_and_schema_id_for_create(schema.clone())?;
                let table = binder.bind_table(schema.as_deref(), &table)?;
                if table.table_catalog.owner != session.user_id() && !session.is_super_user() {
                    return Err(ErrorCode::PermissionDenied(format!(
                        "must be owner of relation {}",
                        table.table_catalog.name
                    ))
                    .into());
                }

                PbComment {
                    table_id: table.table_id.into(),
                    schema_id,
                    database_id,
                    column_index: None,
                    description: comment,
                }
            }
        }
    };

    let catalog_writer = session.catalog_writer()?;
    catalog_writer.comment_on(comment).await?;

    Ok(PgResponse::empty_result(StatementType::COMMENT))
}

```

## High-Level Overview

This file (`comment.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 102
- Total characters: 3995
- Identifiers found: 48

### Extracted Identifiers

The following 48 identifiers were extracted from this file:

- `BindError`
- `CommentObject`
- `Err`
- `ErrorCode`
- `HandlerArgs`
- `ObjectName`
- `PbComment`
- `PermissionDenied`
- `PgResponse`
- `RisingWave`
- `RwPgResponse`
- `StatementType`
- `as_deref`
- `as_input_ref`
- `as_slice`
- `bind_column`
- `bind_columns_to_context`
- `bind_table`
- `catalog_writer`
- `clone`
- `column_index`
- `comment_on`
- `database`
- `database_id`
- `empty_result`
- `filter`
- `get_database_and_schema_id_for_create`
- `handle_comment`
- `handler_args`
- `input_ref`
- `into`
- `is_empty`
- `is_super_user`
- `let`
- `map`
- `new_for_ddl`
- `object_name`
- `object_type`
- `pg_response`
- `real_value`
- `resolve_schema_qualified_name`
- `risingwave_pb`
- `risingwave_sqlparser`
- `schema_id`
- `table_catalog`
- `table_id`
- `to_vec`
- `user_id`

## Code Structure

### Functions/Methods (1 found)

- `handle_comment()`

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
