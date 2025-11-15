# Documentation: alter_secret.rs

## File Metadata
- **Path:** `src/frontend/src/handler/alter_secret.rs`
- **Type:** .rs
- **Size:** 3928 characters, 102 lines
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

use anyhow::anyhow;
use pgwire::pg_response::StatementType;
use prost::Message;
use risingwave_common::bail_not_implemented;
use risingwave_common::license::Feature;
use risingwave_common::secret::LocalSecretManager;
use risingwave_pb::secret::secret;
use risingwave_sqlparser::ast::{AlterSecretOperation, ObjectName, SqlOption};

use super::create_secret::{get_secret_payload, secret_to_str};
use super::drop_secret::fetch_secret_catalog_with_db_schema_id;
use crate::WithOptions;
use crate::error::Result;
use crate::handler::{HandlerArgs, RwPgResponse};

pub async fn handle_alter_secret(
    handler_args: HandlerArgs,
    secret_name: ObjectName,
    sql_options: Vec<SqlOption>,
    operation: AlterSecretOperation,
) -> Result<RwPgResponse> {
    Feature::SecretManagement
        .check_available()
        .map_err(|e| anyhow::anyhow!(e))?;

    let session = handler_args.session;

    if let Some((secret_catalog, _, _)) =
        fetch_secret_catalog_with_db_schema_id(&session, &secret_name, false)?
    {
        let AlterSecretOperation::ChangeCredential { new_credential } = operation;

        let secret_id = secret_catalog.id.secret_id();
        let secret_payload = if sql_options.is_empty() {
            let original_pb_secret_bytes = LocalSecretManager::global()
                .get_secret(secret_id)
                .ok_or(anyhow!(
                    "Failed to get secret in secret manager, secret_id: {}",
                    secret_id
                ))?;
            let original_secret_backend =
                LocalSecretManager::get_pb_secret_backend(&original_pb_secret_bytes)?;
            match original_secret_backend {
                secret::SecretBackend::Meta(_) => {
                    let new_secret_value_bytes =
                        secret_to_str(&new_credential)?.as_bytes().to_vec();
                    let secret_payload = risingwave_pb::secret::Secret {
                        secret_backend: Some(risingwave_pb::secret::secret::SecretBackend::Meta(
                            risingwave_pb::secret::SecretMetaBackend {
                                value: new_secret_value_bytes,
                            },
                        )),
                    };
                    secret_payload.encode_to_vec()
                }
                secret::SecretBackend::HashicorpVault(_) => {
                    bail_not_implemented!("hashicorp_vault backend is not implemented yet")
                }
            }
        } else {
            let with_options = WithOptions::try_from(sql_options.as_ref() as &[SqlOption])?;
            get_secret_payload(new_credential, with_options)?
        };

        let catalog_writer = session.catalog_writer()?;

        catalog_writer
            .alter_secret(
                secret_id,
                secret_catalog.name.clone(),
                secret_catalog.database_id,
                secret_catalog.schema_id,
                secret_catalog.owner,
                secret_payload,
            )
            .await?;

        Ok(RwPgResponse::empty_result(StatementType::ALTER_SECRET))
    } else {
        Ok(RwPgResponse::builder(StatementType::ALTER_SECRET)
            .notice(format!(
                "secret \"{}\" does not exist, skipping",
                secret_name
            ))
            .into())
    }
}

```

## High-Level Overview

This file (`alter_secret.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 102
- Total characters: 3928
- Identifiers found: 61

### Extracted Identifiers

The following 61 identifiers were extracted from this file:

- `AlterSecretOperation`
- `ChangeCredential`
- `HandlerArgs`
- `HashicorpVault`
- `LocalSecretManager`
- `Meta`
- `ObjectName`
- `RisingWave`
- `RwPgResponse`
- `SecretBackend`
- `SecretManagement`
- `SecretMetaBackend`
- `Some`
- `SqlOption`
- `StatementType`
- `WithOptions`
- `alter_secret`
- `as_bytes`
- `as_ref`
- `bail_not_implemented`
- `builder`
- `catalog_writer`
- `check_available`
- `clone`
- `create_secret`
- `database_id`
- `drop_secret`
- `empty_result`
- `encode_to_vec`
- `fetch_secret_catalog_with_db_schema_id`
- `get_pb_secret_backend`
- `get_secret`
- `get_secret_payload`
- `global`
- `handle_alter_secret`
- `handler_args`
- `hashicorp_vault`
- `into`
- `is_empty`
- `map_err`
- `new_credential`
- `new_secret_value_bytes`
- `notice`
- `ok_or`
- `original_pb_secret_bytes`
- `original_secret_backend`
- `pg_response`
- `risingwave_common`
- `risingwave_pb`
- `risingwave_sqlparser`

_(... and 11 more)_

## Code Structure

### Functions/Methods (1 found)

- `handle_alter_secret()`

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
