# Documentation: drop_mv.rs

## File Metadata
- **Path:** `src/frontend/src/handler/drop_mv.rs`
- **Type:** .rs
- **Size:** 4658 characters, 126 lines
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
use risingwave_common::catalog::StreamJobStatus;
use risingwave_pb::meta::cancel_creating_jobs_request::{CreatingJobIds, PbJobs};
use risingwave_sqlparser::ast::ObjectName;

use super::RwPgResponse;
use crate::binder::Binder;
use crate::catalog::CatalogError;
use crate::catalog::root_catalog::SchemaPath;
use crate::catalog::table_catalog::TableType;
use crate::error::Result;
use crate::handler::HandlerArgs;

pub async fn handle_drop_mv(
    handler_args: HandlerArgs,
    table_name: ObjectName,
    if_exists: bool,
    cascade: bool,
) -> Result<RwPgResponse> {
    let session = handler_args.session;
    let db_name = &session.database();
    let (schema_name, table_name) = Binder::resolve_schema_qualified_name(db_name, table_name)?;
    let search_path = session.config().search_path();
    let user_name = &session.user_name();

    let schema_path = SchemaPath::new(schema_name.as_deref(), &search_path, user_name);

    let (table_id, status) = {
        let reader = session.env().catalog_reader().read_guard();
        let (table, schema_name) =
            match reader.get_any_table_by_name(&session.database(), schema_path, &table_name) {
                Ok((t, s)) => (t, s),
                Err(e) => {
                    return if if_exists {
                        Ok(RwPgResponse::builder(StatementType::DROP_MATERIALIZED_VIEW)
                            .notice(format!(
                                "materialized view \"{}\" does not exist, skipping",
                                table_name
                            ))
                            .into())
                    } else {
                        match e {
                            CatalogError::NotFound("table", name) => {
                                Err(CatalogError::NotFound("materialized view", name).into())
                            }
                            _ => Err(e.into()),
                        }
                    };
                }
            };

        session.check_privilege_for_drop_alter(schema_name, &**table)?;

        match table.table_type() {
            TableType::MaterializedView => {}
            _ => return Err(table.bad_drop_error()),
        }

        (table.id(), table.stream_job_status)
    };

    match status {
        StreamJobStatus::Created => {
            let catalog_writer = session.catalog_writer()?;
            catalog_writer
                .drop_materialized_view(table_id, cascade)
                .await?;
        }
        StreamJobStatus::Creating => {
            let canceled_jobs = session
                .env()
                .meta_client()
                .cancel_creating_jobs(PbJobs::Ids(CreatingJobIds {
                    job_ids: vec![table_id.table_id],
                }))
                .await?;
            tracing::info!(?canceled_jobs, "cancelled creating jobs");
        }
    }

    Ok(PgResponse::empty_result(
        StatementType::DROP_MATERIALIZED_VIEW,
    ))
}

#[cfg(test)]
mod tests {
    use risingwave_common::catalog::{DEFAULT_DATABASE_NAME, DEFAULT_SCHEMA_NAME};

    use crate::catalog::root_catalog::SchemaPath;
    use crate::test_utils::LocalFrontend;

    #[tokio::test]
    async fn test_drop_mv_handler() {
        let sql_create_table = "create table t (v1 smallint);";
        let sql_create_mv = "create materialized view mv as select v1 from t;";
        let sql_drop_mv = "drop materialized view mv;";
        let frontend = LocalFrontend::new(Default::default()).await;
        frontend.run_sql(sql_create_table).await.unwrap();
        frontend.run_sql(sql_create_mv).await.unwrap();
        frontend.run_sql(sql_drop_mv).await.unwrap();

        let session = frontend.session_ref();
        let catalog_reader = session.env().catalog_reader().read_guard();
        let schema_path = SchemaPath::Name(DEFAULT_SCHEMA_NAME);

        let table =
            catalog_reader.get_created_table_by_name(DEFAULT_DATABASE_NAME, schema_path, "mv");
        assert!(table.is_err());
    }
}

```

## High-Level Overview

This file (`drop_mv.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 126
- Total characters: 4658
- Identifiers found: 71

### Extracted Identifiers

The following 71 identifiers were extracted from this file:

- `CatalogError`
- `CreatingJobIds`
- `Err`
- `HandlerArgs`
- `Ids`
- `LocalFrontend`
- `MaterializedView`
- `Name`
- `NotFound`
- `ObjectName`
- `PbJobs`
- `PgResponse`
- `RisingWave`
- `RwPgResponse`
- `SchemaPath`
- `StatementType`
- `StreamJobStatus`
- `TableType`
- `as_deref`
- `bad_drop_error`
- `builder`
- `cancel_creating_jobs`
- `cancel_creating_jobs_request`
- `canceled_jobs`
- `catalog_reader`
- `catalog_writer`
- `cfg`
- `check_privilege_for_drop_alter`
- `config`
- `database`
- `db_name`
- `default`
- `drop_materialized_view`
- `empty_result`
- `env`
- `get_any_table_by_name`
- `get_created_table_by_name`
- `handle_drop_mv`
- `handler_args`
- `if_exists`
- `into`
- `is_err`
- `job_ids`
- `let`
- `meta_client`
- `new`
- `notice`
- `pg_response`
- `read_guard`
- `resolve_schema_qualified_name`

_(... and 21 more)_

## Code Structure

### Functions/Methods (2 found)

- `handle_drop_mv()`
- `test_drop_mv_handler()`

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
