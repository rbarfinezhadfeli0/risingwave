# Documentation: rw_subscriptions.rs

## File Metadata
- **Path:** `src/frontend/src/catalog/system_catalog/rw_catalog/rw_subscriptions.rs`
- **Type:** .rs
- **Size:** 3040 characters, 76 lines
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

use risingwave_common::types::{Fields, Timestamptz};
use risingwave_frontend_macro::system_catalog;
use risingwave_pb::user::grant_privilege::Object;

use crate::catalog::system_catalog::{SysCatalogReaderImpl, get_acl_items};
use crate::error::Result;

#[derive(Fields)]
struct RwSubscription {
    #[primary_key]
    id: i32,
    name: String,
    schema_id: i32,
    owner: i32,
    definition: String,
    acl: Vec<String>,
    initialized_at: Option<Timestamptz>,
    created_at: Option<Timestamptz>,
    initialized_at_cluster_version: Option<String>,
    created_at_cluster_version: Option<String>,
}

#[system_catalog(table, "rw_catalog.rw_subscriptions")]
fn read_rw_subscriptions_info(reader: &SysCatalogReaderImpl) -> Result<Vec<RwSubscription>> {
    let catalog_reader = reader.catalog_reader.read_guard();
    let schemas = catalog_reader.iter_schemas(&reader.auth_context.database)?;
    let user_reader = reader.user_info_reader.read_guard();
    let current_user = user_reader
        .get_user_by_name(&reader.auth_context.user_name)
        .expect("user not found");
    let users = user_reader.get_all_users();
    let username_map = user_reader.get_user_name_map();

    Ok(schemas
        .flat_map(|schema| {
            schema
                .iter_subscription_with_acl(current_user)
                .map(|subscription| RwSubscription {
                    id: subscription.id.subscription_id as i32,
                    name: subscription.name.clone(),
                    schema_id: schema.id() as i32,
                    owner: subscription.owner.user_id as i32,
                    definition: subscription.definition.clone(),
                    acl: get_acl_items(
                        &Object::SubscriptionId(subscription.id.subscription_id),
                        false,
                        &users,
                        username_map,
                    ),
                    initialized_at: subscription
                        .initialized_at_epoch
                        .map(|e| e.as_timestamptz()),
                    created_at: subscription.created_at_epoch.map(|e| e.as_timestamptz()),
                    initialized_at_cluster_version: subscription
                        .initialized_at_cluster_version
                        .clone(),
                    created_at_cluster_version: subscription.created_at_cluster_version.clone(),
                })
        })
        .collect())
}

```

## High-Level Overview

This file (`rw_subscriptions.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 76
- Total characters: 3040
- Identifiers found: 43

### Extracted Identifiers

The following 43 identifiers were extracted from this file:

- `RisingWave`
- `RwSubscription`
- `SubscriptionId`
- `SysCatalogReaderImpl`
- `as_timestamptz`
- `auth_context`
- `catalog_reader`
- `clone`
- `collect`
- `created_at`
- `created_at_cluster_version`
- `created_at_epoch`
- `current_user`
- `derive`
- `expect`
- `flat_map`
- `get_acl_items`
- `get_all_users`
- `get_user_by_name`
- `get_user_name_map`
- `grant_privilege`
- `initialized_at`
- `initialized_at_cluster_version`
- `initialized_at_epoch`
- `iter_schemas`
- `iter_subscription_with_acl`
- `map`
- `primary_key`
- `read_guard`
- `read_rw_subscriptions_info`
- `risingwave_common`
- `risingwave_frontend_macro`
- `risingwave_pb`
- `rw_catalog`
- `rw_subscriptions`
- `schema_id`
- `subscription_id`
- `system_catalog`
- `user_id`
- `user_info_reader`
- `user_name`
- `user_reader`
- `username_map`

## Code Structure

### Functions/Methods (1 found)

- `read_rw_subscriptions_info()`

### Types/Classes (1 found)

- `RwSubscription`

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
