# Documentation: drop_secret.rs

## File Metadata
- **Path:** `src/frontend/src/handler/drop_secret.rs`
- **Type:** .rs
- **Size:** 3064 characters, 90 lines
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

use std::sync::Arc;

use pgwire::pg_response::StatementType;
use risingwave_common::license::Feature;
use risingwave_sqlparser::ast::ObjectName;

use crate::Binder;
use crate::catalog::root_catalog::SchemaPath;
use crate::catalog::secret_catalog::SecretCatalog;
use crate::catalog::{DatabaseId, SchemaId};
use crate::error::Result;
use crate::handler::{HandlerArgs, RwPgResponse};
use crate::session::SessionImpl;

pub async fn handle_drop_secret(
    handler_args: HandlerArgs,
    secret_name: ObjectName,
    if_exists: bool,
) -> Result<RwPgResponse> {
    Feature::SecretManagement
        .check_available()
        .map_err(|e| anyhow::anyhow!(e))?;

    let session = handler_args.session;

    if let Some((secret_catalog, _, _)) =
        fetch_secret_catalog_with_db_schema_id(&session, &secret_name, if_exists)?
    {
        let catalog_writer = session.catalog_writer()?;
        catalog_writer.drop_secret(secret_catalog.id).await?;

        Ok(RwPgResponse::empty_result(StatementType::DROP_SECRET))
    } else {
        Ok(RwPgResponse::builder(StatementType::DROP_SECRET)
            .notice(format!(
                "secret \"{}\" does not exist, skipping",
                secret_name
            ))
            .into())
    }
}

/// Fetch the secret catalog and the `database/schema_id` of the source.
pub fn fetch_secret_catalog_with_db_schema_id(
    session: &SessionImpl,
    secret_name: &ObjectName,
    if_exists: bool,
) -> Result<Option<(Arc<SecretCatalog>, DatabaseId, SchemaId)>> {
    let db_name = &session.database();
    let (schema_name, secret_name) =
        Binder::resolve_schema_qualified_name(db_name, secret_name.clone())?;
    let search_path = session.config().search_path();
    let user_name = &session.user_name();

    let schema_path = SchemaPath::new(schema_name.as_deref(), &search_path, user_name);

    let reader = session.env().catalog_reader().read_guard();
    match reader.get_secret_by_name(db_name, schema_path, &secret_name) {
        Ok((catalog, schema_name)) => {
            session.check_privilege_for_drop_alter(schema_name, &**catalog)?;

            let db = reader.get_database_by_name(db_name)?;
            let schema = db.get_schema_by_name(schema_name).unwrap();

            Ok(Some((Arc::clone(catalog), db.id(), schema.id())))
        }
        Err(e) => {
            if if_exists {
                Ok(None)
            } else {
                Err(e.into())
            }
        }
    }
}

```

## High-Level Overview

This file (`drop_secret.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 90
- Total characters: 3064
- Identifiers found: 52

### Extracted Identifiers

The following 52 identifiers were extracted from this file:

- `DatabaseId`
- `Err`
- `HandlerArgs`
- `ObjectName`
- `RisingWave`
- `RwPgResponse`
- `SchemaId`
- `SchemaPath`
- `SecretCatalog`
- `SecretManagement`
- `SessionImpl`
- `Some`
- `StatementType`
- `as_deref`
- `builder`
- `catalog_reader`
- `catalog_writer`
- `check_available`
- `check_privilege_for_drop_alter`
- `clone`
- `config`
- `database`
- `db_name`
- `drop_secret`
- `empty_result`
- `env`
- `fetch_secret_catalog_with_db_schema_id`
- `get_database_by_name`
- `get_schema_by_name`
- `get_secret_by_name`
- `handle_drop_secret`
- `handler_args`
- `if_exists`
- `into`
- `let`
- `map_err`
- `new`
- `notice`
- `pg_response`
- `read_guard`
- `resolve_schema_qualified_name`
- `risingwave_common`
- `risingwave_sqlparser`
- `root_catalog`
- `schema_id`
- `schema_name`
- `schema_path`
- `search_path`
- `secret_catalog`
- `secret_name`

_(... and 2 more)_

## Code Structure

### Functions/Methods (2 found)

- `handle_drop_secret()`
- `fetch_secret_catalog_with_db_schema_id()`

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
