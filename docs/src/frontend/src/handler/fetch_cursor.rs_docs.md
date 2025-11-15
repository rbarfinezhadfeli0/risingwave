# Documentation: fetch_cursor.rs

## File Metadata
- **Path:** `src/frontend/src/handler/fetch_cursor.rs`
- **Type:** .rs
- **Size:** 4660 characters, 133 lines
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

use pgwire::pg_field_descriptor::PgFieldDescriptor;
use pgwire::pg_response::{PgResponse, StatementType};
use pgwire::types::{Format, Row};
use risingwave_common::bail_not_implemented;
use risingwave_common::catalog::Schema;
use risingwave_common::types::DataType;
use risingwave_sqlparser::ast::{FetchCursorStatement, Statement};

use super::RwPgResponse;
use super::extended_handle::{PortalResult, PrepareStatement, PreparedResult};
use super::query::BoundResult;
use super::util::convert_interval_to_u64_seconds;
use crate::binder::BoundStatement;
use crate::error::Result;
use crate::handler::HandlerArgs;
use crate::{Binder, PgResponseStream, WithOptions};

pub async fn handle_fetch_cursor_execute(
    handler_args: HandlerArgs,
    portal_result: PortalResult,
) -> Result<RwPgResponse> {
    if let PortalResult {
        statement: Statement::FetchCursor { stmt },
        bound_result:
            BoundResult {
                bound: BoundStatement::FetchCursor(fetch_cursor),
                ..
            },
        result_formats,
        ..
    } = portal_result
    {
        match fetch_cursor.returning_schema {
            Some(_) => handle_fetch_cursor(handler_args, stmt, &result_formats).await,
            None => Ok(build_fetch_cursor_response(vec![], vec![])),
        }
    } else {
        bail_not_implemented!("unsupported portal {}", portal_result)
    }
}
pub async fn handle_fetch_cursor(
    handler_args: HandlerArgs,
    stmt: FetchCursorStatement,
    formats: &Vec<Format>,
) -> Result<RwPgResponse> {
    let session = handler_args.session.clone();
    let cursor_name = stmt.cursor_name.real_value();
    let with_options = WithOptions::try_from(stmt.with_properties.0.as_slice())?;

    if with_options.len() > 1 {
        bail_not_implemented!("only `timeout` is supported in with options")
    }

    let timeout_seconds = with_options
        .get("timeout")
        .map(convert_interval_to_u64_seconds)
        .transpose()?;

    if with_options.len() == 1 && timeout_seconds.is_none() {
        bail_not_implemented!("only `timeout` is supported in with options")
    }

    let cursor_manager = session.get_cursor_manager();

    let (rows, pg_descs) = cursor_manager
        .get_rows_with_cursor(
            &cursor_name,
            stmt.count,
            handler_args,
            formats,
            timeout_seconds,
        )
        .await?;
    Ok(build_fetch_cursor_response(rows, pg_descs))
}

fn build_fetch_cursor_response(rows: Vec<Row>, pg_descs: Vec<PgFieldDescriptor>) -> RwPgResponse {
    PgResponse::builder(StatementType::FETCH_CURSOR)
        .row_cnt_opt(Some(rows.len() as i32))
        .values(PgResponseStream::from(rows), pg_descs)
        .into()
}

pub async fn handle_parse(
    handler_args: HandlerArgs,
    statement: Statement,
    specific_param_types: Vec<Option<DataType>>,
) -> Result<PrepareStatement> {
    if let Statement::FetchCursor { stmt } = &statement {
        let session = handler_args.session.clone();
        let cursor_name = stmt.cursor_name.real_value();
        let fields = session
            .get_cursor_manager()
            .get_fields_with_cursor(&cursor_name)
            .await?;

        let mut binder = Binder::new_with_param_types(&session, specific_param_types);
        let schema = Some(Schema::new(fields));

        let bound = binder.bind_fetch_cursor(cursor_name, stmt.count, schema)?;
        let bound_result = BoundResult {
            stmt_type: StatementType::FETCH_CURSOR,
            must_dist: false,
            bound: BoundStatement::FetchCursor(Box::new(bound)),
            param_types: binder.export_param_types()?,
            parsed_params: None,
            dependent_relations: binder.included_relations().clone(),
            dependent_udfs: binder.included_udfs().clone(),
        };
        let result = PreparedResult {
            statement,
            bound_result,
        };
        Ok(PrepareStatement::Prepared(result))
    } else {
        bail_not_implemented!("unsupported statement {:?}", statement)
    }
}

```

## High-Level Overview

This file (`fetch_cursor.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 133
- Total characters: 4660
- Identifiers found: 71

### Extracted Identifiers

The following 71 identifiers were extracted from this file:

- `BoundResult`
- `BoundStatement`
- `DataType`
- `FetchCursor`
- `FetchCursorStatement`
- `HandlerArgs`
- `PgFieldDescriptor`
- `PgResponse`
- `PgResponseStream`
- `PortalResult`
- `PrepareStatement`
- `Prepared`
- `PreparedResult`
- `RisingWave`
- `RwPgResponse`
- `Some`
- `StatementType`
- `WithOptions`
- `as_slice`
- `bail_not_implemented`
- `bind_fetch_cursor`
- `bound_result`
- `build_fetch_cursor_response`
- `builder`
- `clone`
- `cursor_manager`
- `cursor_name`
- `dependent_relations`
- `dependent_udfs`
- `export_param_types`
- `extended_handle`
- `fetch_cursor`
- `from`
- `get`
- `get_cursor_manager`
- `get_fields_with_cursor`
- `get_rows_with_cursor`
- `handle_fetch_cursor`
- `handle_fetch_cursor_execute`
- `handle_parse`
- `handler_args`
- `included_relations`
- `included_udfs`
- `into`
- `is_none`
- `len`
- `let`
- `map`
- `must_dist`
- `new`

_(... and 21 more)_

## Code Structure

### Functions/Methods (4 found)

- `handle_fetch_cursor_execute()`
- `handle_fetch_cursor()`
- `build_fetch_cursor_response()`
- `handle_parse()`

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
