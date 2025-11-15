# Documentation: rw_sources.rs

## File Metadata
- **Path:** `src/frontend/src/catalog/system_catalog/rw_catalog/rw_sources.rs`
- **Type:** .rs
- **Size:** 6047 characters, 149 lines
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

use risingwave_common::catalog::SecretId;
use risingwave_common::types::{Fields, JsonbVal, Timestamptz};
use risingwave_frontend_macro::system_catalog;
use risingwave_pb::user::grant_privilege::Object;
use serde_json::{Map as JsonMap, json};

use crate::WithOptionsSecResolved;
use crate::catalog::catalog_service::CatalogReadGuard;
use crate::catalog::system_catalog::{SysCatalogReaderImpl, get_acl_items};
use crate::error::Result;
use crate::handler::create_source::UPSTREAM_SOURCE_KEY;

#[derive(Fields)]
struct RwSource {
    #[primary_key]
    id: i32,
    name: String,
    schema_id: i32,
    owner: i32,
    connector: String,
    columns: Vec<String>,
    format: Option<String>,
    row_encode: Option<String>,
    append_only: bool,
    associated_table_id: Option<i32>,
    connection_id: Option<i32>,
    definition: String,
    acl: Vec<String>,
    initialized_at: Option<Timestamptz>,
    created_at: Option<Timestamptz>,
    initialized_at_cluster_version: Option<String>,
    created_at_cluster_version: Option<String>,
    is_shared: bool,
    // connector properties in json format
    connector_props: JsonbVal,
    // format-encode options in json format
    format_encode_options: JsonbVal,
}

#[system_catalog(table, "rw_catalog.rw_sources")]
fn read_rw_sources_info(reader: &SysCatalogReaderImpl) -> Result<Vec<RwSource>> {
    let catalog_reader = reader.catalog_reader.read_guard();
    let schemas = catalog_reader.iter_schemas(&reader.auth_context.database)?;
    let user_reader = reader.user_info_reader.read_guard();
    let users = user_reader.get_all_users();
    let username_map = user_reader.get_user_name_map();

    Ok(schemas
        .flat_map(|schema| {
            schema.iter_source().map(|source| {
                let format_encode_props_with_secrets = WithOptionsSecResolved::new(
                    source.info.format_encode_options.clone(),
                    source.info.format_encode_secret_refs.clone(),
                );
                RwSource {
                    id: source.id as i32,
                    name: source.name.clone(),
                    schema_id: schema.id() as i32,
                    owner: source.owner as i32,
                    connector: source
                        .with_properties
                        .get(UPSTREAM_SOURCE_KEY)
                        .cloned()
                        .unwrap_or("".to_owned())
                        .to_uppercase(),
                    columns: source.columns.iter().map(|c| c.name().into()).collect(),
                    format: source
                        .info
                        .get_format()
                        .ok()
                        .map(|format| format.as_str_name().into()),
                    row_encode: source
                        .info
                        .get_row_encode()
                        .ok()
                        .map(|row_encode| row_encode.as_str_name().into()),
                    append_only: source.append_only,
                    associated_table_id: source.associated_table_id.map(|id| id.table_id as i32),
                    connection_id: source.connection_id.map(|id| id as i32),
                    definition: source.create_sql_purified(),
                    acl: get_acl_items(&Object::SourceId(source.id), false, &users, username_map),
                    initialized_at: source.initialized_at_epoch.map(|e| e.as_timestamptz()),
                    created_at: source.created_at_epoch.map(|e| e.as_timestamptz()),
                    initialized_at_cluster_version: source.initialized_at_cluster_version.clone(),
                    created_at_cluster_version: source.created_at_cluster_version.clone(),
                    is_shared: source.info.is_shared(),

                    connector_props: serialize_props_with_secret(
                        &catalog_reader,
                        &reader.auth_context.database,
                        source.with_properties.clone(),
                    )
                    .into(),
                    format_encode_options: serialize_props_with_secret(
                        &catalog_reader,
                        &reader.auth_context.database,
                        format_encode_props_with_secrets,
                    )
                    .into(),
                }
            })
        })
        .collect())
}

pub fn serialize_props_with_secret(
    catalog_reader: &CatalogReadGuard,
    db_name: &str,
    props_with_secret: WithOptionsSecResolved,
) -> jsonbb::Value {
    let (inner, secret_ref) = props_with_secret.into_parts();
    // if not secret, {"some key": {"type": "plaintext", "value": "xxxx"}}
    // if secret, {"some key": {"type": "secret", "value": {"value": "<secret name>"}}}
    let mut result: JsonMap<String, serde_json::Value> = JsonMap::new();

    for (k, v) in inner {
        result.insert(k, json!({"type": "plaintext", "value": v}));
    }
    for (k, v) in secret_ref {
        let secret = catalog_reader
            .iter_schemas(db_name)
            .unwrap()
            .find_map(|schema| schema.get_secret_by_id(&SecretId(v.secret_id)));
        let secret_name = secret
            .map(|s| s.name.to_owned())
            .unwrap_or("not found".to_owned());
        result.insert(
            k,
            json!({"type": "secret", "value": {"value": secret_name}}),
        );
    }

    jsonbb::Value::from(serde_json::Value::Object(result))
}

```

## High-Level Overview

This file (`rw_sources.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 149
- Total characters: 6047
- Identifiers found: 84

### Extracted Identifiers

The following 84 identifiers were extracted from this file:

- `CatalogReadGuard`
- `JsonMap`
- `JsonbVal`
- `Object`
- `RisingWave`
- `RwSource`
- `SecretId`
- `SourceId`
- `SysCatalogReaderImpl`
- `WithOptionsSecResolved`
- `append_only`
- `as_str_name`
- `as_timestamptz`
- `associated_table_id`
- `auth_context`
- `catalog_reader`
- `catalog_service`
- `clone`
- `cloned`
- `collect`
- `connection_id`
- `connector_props`
- `create_source`
- `create_sql_purified`
- `created_at`
- `created_at_cluster_version`
- `created_at_epoch`
- `db_name`
- `derive`
- `find_map`
- `flat_map`
- `for`
- `format_encode_options`
- `format_encode_props_with_secrets`
- `format_encode_secret_refs`
- `from`
- `get`
- `get_acl_items`
- `get_all_users`
- `get_format`
- `get_row_encode`
- `get_secret_by_id`
- `get_user_name_map`
- `grant_privilege`
- `initialized_at`
- `initialized_at_cluster_version`
- `initialized_at_epoch`
- `insert`
- `into`
- `into_parts`

_(... and 34 more)_

## Code Structure

### Functions/Methods (2 found)

- `read_rw_sources_info()`
- `serialize_props_with_secret()`

### Types/Classes (1 found)

- `RwSource`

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
