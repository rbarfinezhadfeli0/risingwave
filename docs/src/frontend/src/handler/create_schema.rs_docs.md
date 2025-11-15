# Documentation: create_schema.rs

## File Metadata
- **Path:** `src/frontend/src/handler/create_schema.rs`
- **Type:** .rs
- **Size:** 3822 characters, 114 lines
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
use risingwave_common::acl::AclMode;
use risingwave_common::catalog::RESERVED_PG_SCHEMA_PREFIX;
use risingwave_pb::user::grant_privilege::Object;
use risingwave_sqlparser::ast::ObjectName;

use super::RwPgResponse;
use crate::binder::Binder;
use crate::catalog::{CatalogError, OwnedByUserCatalog};
use crate::error::{ErrorCode, Result};
use crate::handler::HandlerArgs;
use crate::handler::privilege::ObjectCheckItem;

pub async fn handle_create_schema(
    handler_args: HandlerArgs,
    schema_name: ObjectName,
    if_not_exist: bool,
    owner: Option<ObjectName>,
) -> Result<RwPgResponse> {
    let session = handler_args.session;
    let database_name = &session.database();
    let schema_name = Binder::resolve_schema_name(schema_name)?;

    if schema_name.starts_with(RESERVED_PG_SCHEMA_PREFIX) {
        return Err(ErrorCode::ProtocolError(format!(
            "unacceptable schema name \"{}\", The prefix \"{}\" is reserved for system schemas",
            schema_name, RESERVED_PG_SCHEMA_PREFIX
        ))
        .into());
    }

    let (db_id, db_owner) = {
        let catalog_reader = session.env().catalog_reader();
        let reader = catalog_reader.read_guard();
        if reader
            .get_schema_by_name(database_name, &schema_name)
            .is_ok()
        {
            // If `if_not_exist` is true, not return error.
            return if if_not_exist {
                Ok(PgResponse::builder(StatementType::CREATE_SCHEMA)
                    .notice(format!("schema \"{}\" exists, skipping", schema_name))
                    .into())
            } else {
                Err(CatalogError::duplicated("schema", schema_name).into())
            };
        }
        let db = reader.get_database_by_name(database_name)?;
        (db.id(), db.owner())
    };

    let schema_owner = if let Some(owner) = owner {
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

    session.check_privileges(&[ObjectCheckItem::new(
        db_owner,
        AclMode::Create,
        Object::DatabaseId(db_id),
    )])?;

    let catalog_writer = session.catalog_writer()?;
    catalog_writer
        .create_schema(db_id, &schema_name, schema_owner)
        .await?;
    Ok(PgResponse::empty_result(StatementType::CREATE_SCHEMA))
}

#[cfg(test)]
mod tests {
    use risingwave_common::catalog::DEFAULT_DATABASE_NAME;

    use crate::test_utils::LocalFrontend;

    #[tokio::test]
    async fn test_create_schema() {
        let frontend = LocalFrontend::new(Default::default()).await;
        let session = frontend.session_ref();
        let catalog_reader = session.env().catalog_reader();

        frontend.run_sql("CREATE SCHEMA schema").await.unwrap();

        let schema = catalog_reader
            .read_guard()
            .get_schema_by_name(DEFAULT_DATABASE_NAME, "schema")
            .ok()
            .cloned();
        assert!(schema.is_some());
    }
}

```

## High-Level Overview

This file (`create_schema.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 114
- Total characters: 3822
- Identifiers found: 66

### Extracted Identifiers

The following 66 identifiers were extracted from this file:

- `AclMode`
- `CatalogError`
- `DatabaseId`
- `Err`
- `ErrorCode`
- `HandlerArgs`
- `LocalFrontend`
- `NotFound`
- `ObjectCheckItem`
- `ObjectName`
- `OwnedByUserCatalog`
- `PgResponse`
- `ProtocolError`
- `RisingWave`
- `RwPgResponse`
- `Some`
- `StatementType`
- `builder`
- `catalog_reader`
- `catalog_writer`
- `cfg`
- `check_privileges`
- `clone`
- `cloned`
- `create_schema`
- `database`
- `database_name`
- `db_id`
- `db_owner`
- `default`
- `duplicated`
- `empty_result`
- `env`
- `get_database_by_name`
- `get_schema_by_name`
- `get_user_by_name`
- `grant_privilege`
- `handle_create_schema`
- `handler_args`
- `if_not_exist`
- `into`
- `is_ok`
- `is_some`
- `let`
- `map`
- `new`
- `notice`
- `ok_or_else`
- `owner`
- `pg_response`

_(... and 16 more)_

## Code Structure

### Functions/Methods (2 found)

- `handle_create_schema()`
- `test_create_schema()`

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
