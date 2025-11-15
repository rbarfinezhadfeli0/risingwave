# Documentation: create_database.rs

## File Metadata
- **Path:** `src/frontend/src/handler/create_database.rs`
- **Type:** .rs
- **Size:** 5381 characters, 157 lines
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
use risingwave_common::util::worker_util::DEFAULT_RESOURCE_GROUP;
use risingwave_sqlparser::ast::{ObjectName, SetVariableValue};

use super::RwPgResponse;
use crate::binder::Binder;
use crate::catalog::CatalogError;
use crate::error::ErrorCode::PermissionDenied;
use crate::error::Result;
use crate::handler::HandlerArgs;
use crate::handler::alter_resource_group::resolve_resource_group;

pub async fn handle_create_database(
    handler_args: HandlerArgs,
    database_name: ObjectName,
    if_not_exist: bool,
    owner: Option<ObjectName>,
    resource_group: Option<SetVariableValue>,
) -> Result<RwPgResponse> {
    let session = handler_args.session;
    let database_name = Binder::resolve_database_name(database_name)?;

    {
        let user_reader = session.env().user_info_reader();
        let reader = user_reader.read_guard();
        if let Some(info) = reader.get_user_by_name(&session.user_name()) {
            if !info.can_create_db && !info.is_super {
                return Err(PermissionDenied("Do not have the privilege".to_owned()).into());
            }
        } else {
            return Err(PermissionDenied("Session user is invalid".to_owned()).into());
        }
    }

    {
        let catalog_reader = session.env().catalog_reader();
        let reader = catalog_reader.read_guard();
        if reader.get_database_by_name(&database_name).is_ok() {
            // If `if_not_exist` is true, not return error.
            return if if_not_exist {
                Ok(PgResponse::builder(StatementType::CREATE_DATABASE)
                    .notice(format!("database \"{}\" exists, skipping", database_name))
                    .into())
            } else {
                Err(CatalogError::Duplicated("database", database_name, false).into())
            };
        }
    }

    let database_owner = if let Some(owner) = owner {
        let owner = Binder::resolve_user_name(owner)?;
        session
            .env()
            .user_info_reader()
            .read_guard()
            .get_user_by_name(&owner)
            .map(|u| u.id)
            .ok_or_else(|| CatalogError::NotFound("user", owner.clone()))?
    } else {
        session.user_id()
    };

    let resource_group = resource_group
        .map(resolve_resource_group)
        .transpose()?
        .flatten();

    if resource_group.is_some() {
        risingwave_common::license::Feature::ResourceGroup
            .check_available()
            .map_err(|e| anyhow::anyhow!(e))?;
    }

    let resource_group = resource_group.as_deref().unwrap_or(DEFAULT_RESOURCE_GROUP);

    let catalog_writer = session.catalog_writer()?;
    catalog_writer
        .create_database(&database_name, database_owner, resource_group)
        .await?;

    Ok(PgResponse::empty_result(StatementType::CREATE_DATABASE))
}

#[cfg(test)]
mod tests {
    use crate::test_utils::LocalFrontend;

    #[tokio::test]
    async fn test_create_database() {
        let frontend = LocalFrontend::new(Default::default()).await;
        let session = frontend.session_ref();
        let catalog_reader = session.env().catalog_reader();

        frontend.run_sql("CREATE DATABASE database").await.unwrap();
        {
            let reader = catalog_reader.read_guard();
            assert!(reader.get_database_by_name("database").is_ok());
        }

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
                "CREATE DATABASE database2",
                "dev".to_owned(),
                "user".to_owned(),
                user_id,
            )
            .await;
        assert!(res.is_err());

        frontend.run_sql("CREATE USER user2 WITH NOSUPERUSER CREATEDB PASSWORD 'md5827ccb0eea8a706c4c34a16891f84e7b'").await.unwrap();
        let user_id = {
            let user_reader = session.env().user_info_reader();
            user_reader
                .read_guard()
                .get_user_by_name("user2")
                .unwrap()
                .id
        };
        frontend
            .run_user_sql(
                "CREATE DATABASE database2",
                "dev".to_owned(),
                "user2".to_owned(),
                user_id,
            )
            .await
            .unwrap();
        {
            let reader = catalog_reader.read_guard();
            assert!(reader.get_database_by_name("database2").is_ok());
        }
    }
}

```

## High-Level Overview

This file (`create_database.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 157
- Total characters: 5381
- Identifiers found: 69

### Extracted Identifiers

The following 69 identifiers were extracted from this file:

- `CatalogError`
- `Duplicated`
- `Err`
- `ErrorCode`
- `HandlerArgs`
- `LocalFrontend`
- `NotFound`
- `ObjectName`
- `PermissionDenied`
- `PgResponse`
- `ResourceGroup`
- `RisingWave`
- `RwPgResponse`
- `SetVariableValue`
- `Some`
- `StatementType`
- `alter_resource_group`
- `as_deref`
- `builder`
- `can_create_db`
- `catalog_reader`
- `catalog_writer`
- `cfg`
- `check_available`
- `clone`
- `create_database`
- `database_name`
- `database_owner`
- `default`
- `empty_result`
- `env`
- `flatten`
- `get_database_by_name`
- `get_user_by_name`
- `handle_create_database`
- `handler_args`
- `if_not_exist`
- `into`
- `is_err`
- `is_ok`
- `is_some`
- `is_super`
- `map`
- `map_err`
- `new`
- `notice`
- `ok_or_else`
- `pg_response`
- `read_guard`
- `resolve_database_name`

_(... and 19 more)_

## Code Structure

### Functions/Methods (2 found)

- `handle_create_database()`
- `test_create_database()`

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
