# Documentation: drop_database.rs

## File Metadata
- **Path:** `src/frontend/src/handler/drop_database.rs`
- **Type:** .rs
- **Size:** 3710 characters, 110 lines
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
use risingwave_sqlparser::ast::ObjectName;

use super::RwPgResponse;
use crate::binder::Binder;
use crate::error::{ErrorCode, Result};
use crate::handler::HandlerArgs;

pub async fn handle_drop_database(
    handler_args: HandlerArgs,
    database_name: ObjectName,
    if_exists: bool,
) -> Result<RwPgResponse> {
    let session = handler_args.session;
    let catalog_reader = session.env().catalog_reader();
    let database_name = Binder::resolve_database_name(database_name)?;
    if session.database() == database_name {
        return Err(ErrorCode::PermissionDenied(
            "cannot drop the currently open database".to_owned(),
        )
        .into());
    }
    let database = {
        let reader = catalog_reader.read_guard();
        match reader.get_database_by_name(&database_name) {
            Ok(db) => db.clone(),
            Err(err) => {
                // Unable to find this database. If `if_exists` is true,
                // we can just return success.
                return if if_exists {
                    Ok(PgResponse::builder(StatementType::DROP_DATABASE)
                        .notice(format!(
                            "database \"{}\" does not exist, skipping",
                            database_name
                        ))
                        .into())
                } else {
                    Err(err.into())
                };
            }
        }
    };

    session.check_privilege_for_drop_alter_db_schema(&database)?;

    let catalog_writer = session.catalog_writer()?;
    catalog_writer.drop_database(database.id()).await?;
    Ok(PgResponse::empty_result(StatementType::DROP_DATABASE))
}

#[cfg(test)]
mod tests {
    use crate::test_utils::LocalFrontend;

    #[tokio::test]
    async fn test_drop_database() {
        let frontend = LocalFrontend::new(Default::default()).await;
        let session = frontend.session_ref();
        let catalog_reader = session.env().catalog_reader();

        frontend.run_sql("CREATE DATABASE database").await.unwrap();

        frontend.run_sql("CREATE SCHEMA schema").await.unwrap();

        frontend.run_sql("DROP SCHEMA public").await.unwrap();

        frontend.run_sql("CREATE USER user WITH NOSUPERUSER NOCREATEDB PASSWORD 'md5827ccb0eea8a706c4c34a16891f84e7b'").await.unwrap();
        let user_id = {
            let user_reader = session.env().user_info_reader();
            user_reader
                .read_guard()
                .get_user_by_name("user")
                .unwrap()
                .id
        };
        let res = frontend
            .run_user_sql(
                "DROP DATABASE database",
                "dev".to_owned(),
                "user".to_owned(),
                user_id,
            )
            .await;
        assert!(res.is_err());

        frontend.run_sql("DROP DATABASE database").await.unwrap();

        let database = catalog_reader
            .read_guard()
            .get_database_by_name("database")
            .ok()
            .cloned();
        assert!(database.is_none());
    }
}

```

## High-Level Overview

This file (`drop_database.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 110
- Total characters: 3710
- Identifiers found: 47

### Extracted Identifiers

The following 47 identifiers were extracted from this file:

- `Err`
- `ErrorCode`
- `HandlerArgs`
- `LocalFrontend`
- `ObjectName`
- `PermissionDenied`
- `PgResponse`
- `RisingWave`
- `RwPgResponse`
- `StatementType`
- `builder`
- `catalog_reader`
- `catalog_writer`
- `cfg`
- `check_privilege_for_drop_alter_db_schema`
- `clone`
- `cloned`
- `database`
- `database_name`
- `default`
- `drop_database`
- `empty_result`
- `env`
- `get_database_by_name`
- `get_user_by_name`
- `handle_drop_database`
- `handler_args`
- `if_exists`
- `into`
- `is_err`
- `is_none`
- `new`
- `notice`
- `pg_response`
- `read_guard`
- `resolve_database_name`
- `risingwave_sqlparser`
- `run_sql`
- `run_user_sql`
- `session_ref`
- `test_drop_database`
- `test_utils`
- `to_owned`
- `unwrap`
- `user_id`
- `user_info_reader`
- `user_reader`

## Code Structure

### Functions/Methods (2 found)

- `handle_drop_database()`
- `test_drop_database()`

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
