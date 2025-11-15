# Documentation: user_catalog.rs

## File Metadata
- **Path:** `src/frontend/src/user/user_catalog.rs`
- **Type:** .rs
- **Size:** 7406 characters, 213 lines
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

use std::collections::HashMap;
use std::collections::hash_map::Entry;

use risingwave_common::acl::{AclMode, AclModeSet};
use risingwave_pb::user::grant_privilege::{Action, Object as GrantObject, Object};
use risingwave_pb::user::{PbAuthInfo, PbGrantPrivilege, PbUserInfo};

use crate::catalog::{DatabaseId, SchemaId};
use crate::user::UserId;

/// `UserCatalog` is responsible for managing user's information.
#[derive(Clone, Debug)]
pub struct UserCatalog {
    pub id: UserId,
    pub name: String,
    pub is_super: bool,
    pub can_create_db: bool,
    pub can_create_user: bool,
    pub can_login: bool,
    pub auth_info: Option<PbAuthInfo>,
    pub grant_privileges: Vec<PbGrantPrivilege>,

    // User owned acl mode set, group by object id.
    // TODO: merge it after we fully migrate to sql-backend.
    pub database_acls: HashMap<DatabaseId, AclModeSet>,
    pub schema_acls: HashMap<SchemaId, AclModeSet>,
    pub object_acls: HashMap<u32, AclModeSet>,
}

impl From<PbUserInfo> for UserCatalog {
    fn from(user: PbUserInfo) -> Self {
        let mut user_catalog = Self {
            id: user.id,
            name: user.name,
            is_super: user.is_super,
            can_create_db: user.can_create_db,
            can_create_user: user.can_create_user,
            can_login: user.can_login,
            auth_info: user.auth_info,
            grant_privileges: user.grant_privileges,
            database_acls: Default::default(),
            schema_acls: Default::default(),
            object_acls: Default::default(),
        };
        user_catalog.refresh_acl_modes();

        user_catalog
    }
}

impl UserCatalog {
    pub fn to_prost(&self) -> PbUserInfo {
        PbUserInfo {
            id: self.id,
            name: self.name.clone(),
            is_super: self.is_super,
            can_create_db: self.can_create_db,
            can_create_user: self.can_create_user,
            can_login: self.can_login,
            auth_info: self.auth_info.clone(),
            grant_privileges: self.grant_privileges.clone(),
        }
    }

    fn get_acl_entry(&mut self, object: GrantObject) -> Entry<'_, u32, AclModeSet> {
        match object {
            Object::DatabaseId(id) => self.database_acls.entry(id),
            Object::SchemaId(id) => self.schema_acls.entry(id),
            Object::TableId(id)
            | Object::SourceId(id)
            | Object::SinkId(id)
            | Object::ViewId(id)
            | Object::FunctionId(id)
            | Object::SubscriptionId(id)
            | Object::ConnectionId(id)
            | Object::SecretId(id) => self.object_acls.entry(id),
        }
    }

    fn get_acl(&self, object: &GrantObject) -> Option<&AclModeSet> {
        match object {
            Object::DatabaseId(id) => self.database_acls.get(id),
            Object::SchemaId(id) => self.schema_acls.get(id),
            Object::TableId(id)
            | Object::SourceId(id)
            | Object::SinkId(id)
            | Object::ViewId(id)
            | Object::FunctionId(id)
            | Object::SubscriptionId(id)
            | Object::ConnectionId(id)
            | Object::SecretId(id) => self.object_acls.get(id),
        }
    }

    fn refresh_acl_modes(&mut self) {
        self.database_acls.clear();
        self.schema_acls.clear();
        self.object_acls.clear();
        let privileges = self.grant_privileges.clone();
        for privilege in privileges {
            let entry = self
                .get_acl_entry(privilege.object.unwrap())
                .or_insert(AclModeSet::empty());
            for awo in privilege.action_with_opts {
                entry
                    .modes
                    .insert::<AclMode>(awo.get_action().unwrap().into());
            }
        }
    }

    // Only for test, used in `MockUserInfoWriter`.
    pub fn extend_privileges(&mut self, privileges: Vec<PbGrantPrivilege>) {
        self.grant_privileges.extend(privileges);
        self.refresh_acl_modes();
    }

    // Only for test, used in `MockUserInfoWriter`.
    pub fn revoke_privileges(
        &mut self,
        privileges: Vec<PbGrantPrivilege>,
        revoke_grant_option: bool,
    ) {
        self.grant_privileges.iter_mut().for_each(|p| {
            for rp in &privileges {
                if rp.object != p.object {
                    continue;
                }
                if revoke_grant_option {
                    for ao in &mut p.action_with_opts {
                        if rp
                            .action_with_opts
                            .iter()
                            .any(|rao| rao.action == ao.action)
                        {
                            ao.with_grant_option = false;
                        }
                    }
                } else {
                    p.action_with_opts.retain(|po| {
                        rp.action_with_opts
                            .iter()
                            .all(|rao| rao.action != po.action)
                    });
                }
            }
        });
        self.grant_privileges
            .retain(|p| !p.action_with_opts.is_empty());
        self.refresh_acl_modes();
    }

    pub fn has_privilege(&self, object: &GrantObject, mode: AclMode) -> bool {
        self.get_acl(object)
            .is_some_and(|acl_set| acl_set.has_mode(mode))
    }

    pub fn check_privilege_with_grant_option(
        &self,
        object: &GrantObject,
        actions: &Vec<(Action, bool)>,
    ) -> bool {
        if self.is_super {
            return true;
        }
        let mut action_map: HashMap<_, _> = actions.iter().map(|action| (action, false)).collect();

        for privilege in &self.grant_privileges {
            if privilege.get_object().unwrap() != object {
                continue;
            }
            for awo in &privilege.action_with_opts {
                let action = awo.get_action().unwrap();
                let with_grant_option = awo.with_grant_option;

                for (&key, found) in &mut action_map {
                    let (required_action, required_grant_option) = *key;
                    if action == required_action && (!required_grant_option | with_grant_option) {
                        *found = true;
                    }
                }
            }
        }
        action_map.values().all(|&found| found)
    }

    pub fn check_object_visibility(&self, obj_id: u32) -> bool {
        if self.is_super {
            return true;
        }

        // `Select` and `Execute` are the minimum required privileges for object visibility.
        // `Execute` is required for functions.
        self.object_acls.get(&obj_id).is_some_and(|acl_set| {
            acl_set.has_mode(AclMode::Select) || acl_set.has_mode(AclMode::Execute)
        })
    }
}

```

## High-Level Overview

This file (`user_catalog.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 213
- Total characters: 7406
- Identifiers found: 80

### Extracted Identifiers

The following 80 identifiers were extracted from this file:

- `AclMode`
- `AclModeSet`
- `ConnectionId`
- `DatabaseId`
- `FunctionId`
- `GrantObject`
- `HashMap`
- `MockUserInfoWriter`
- `PbAuthInfo`
- `PbGrantPrivilege`
- `PbUserInfo`
- `RisingWave`
- `SchemaId`
- `SecretId`
- `SinkId`
- `SourceId`
- `SubscriptionId`
- `TableId`
- `UserCatalog`
- `UserId`
- `ViewId`
- `acl_set`
- `action_map`
- `action_with_opts`
- `all`
- `any`
- `auth_info`
- `can_create_db`
- `can_create_user`
- `can_login`
- `check_object_visibility`
- `check_privilege_with_grant_option`
- `clear`
- `clone`
- `collect`
- `database_acls`
- `default`
- `derive`
- `empty`
- `entry`
- `extend`
- `extend_privileges`
- `for`
- `for_each`
- `from`
- `get`
- `get_acl`
- `get_acl_entry`
- `get_action`
- `get_object`

_(... and 30 more)_

## Code Structure

### Functions/Methods (10 found)

- `from()`
- `to_prost()`
- `get_acl_entry()`
- `get_acl()`
- `refresh_acl_modes()`
- `extend_privileges()`
- `revoke_privileges()`
- `has_privilege()`
- `check_privilege_with_grant_option()`
- `check_object_visibility()`

### Types/Classes (1 found)

- `UserCatalog`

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
