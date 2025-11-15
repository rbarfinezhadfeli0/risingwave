# Documentation: user_manager.rs

## File Metadata
- **Path:** `src/frontend/src/user/user_manager.rs`
- **Type:** .rs
- **Size:** 3483 characters, 114 lines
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

use itertools::Itertools;
use risingwave_pb::user::{GrantPrivilege, UserInfo};

use crate::user::user_catalog::UserCatalog;
use crate::user::{UserId, UserInfoVersion};

/// `UserInfoManager` is responsible for managing users.
pub struct UserInfoManager {
    version: UserInfoVersion,
    user_by_name: HashMap<String, UserCatalog>,
    user_name_by_id: HashMap<UserId, String>,
}

#[expect(clippy::derivable_impls)]
impl Default for UserInfoManager {
    fn default() -> Self {
        UserInfoManager {
            version: 0,
            user_by_name: HashMap::new(),
            user_name_by_id: HashMap::new(),
        }
    }
}

impl UserInfoManager {
    pub fn get_user_mut(&mut self, id: UserId) -> Option<&mut UserCatalog> {
        let name = self.user_name_by_id.get(&id)?;
        self.user_by_name.get_mut(name)
    }

    pub fn get_all_users(&self) -> Vec<UserCatalog> {
        self.user_by_name.values().cloned().collect_vec()
    }

    pub fn get_user_by_name(&self, user_name: &str) -> Option<&UserCatalog> {
        self.user_by_name.get(user_name)
    }

    pub fn get_user_name_by_id(&self, id: UserId) -> Option<String> {
        self.user_name_by_id.get(&id).cloned()
    }

    pub fn get_user_name_map(&self) -> &HashMap<UserId, String> {
        &self.user_name_by_id
    }

    pub fn create_user(&mut self, user_info: UserInfo) {
        let id = user_info.id;
        let name = user_info.name.clone();
        self.user_by_name
            .try_insert(name.clone(), user_info.into())
            .unwrap();
        self.user_name_by_id.try_insert(id, name).unwrap();
    }

    pub fn drop_user(&mut self, id: UserId) {
        let name = self.user_name_by_id.remove(&id).unwrap();
        self.user_by_name.remove(&name).unwrap();
    }

    pub fn update_user(&mut self, user_info: UserInfo) {
        let id = user_info.id;
        let name = user_info.name.clone();
        if let Some(old_name) = self.get_user_name_by_id(id) {
            self.user_by_name.remove(&old_name);
            self.user_by_name.insert(name.clone(), user_info.into());
        } else {
            self.user_by_name
                .insert(name.clone(), user_info.into())
                .unwrap();
        }
        self.user_name_by_id.insert(id, name).unwrap();
    }

    pub fn authorize(&mut self, _user_name: &str, _password: &str) -> bool {
        todo!()
    }

    pub fn verify(&self, _user_name: &str, _privileges: &[GrantPrivilege]) -> bool {
        todo!()
    }

    pub fn clear(&mut self) {
        self.user_by_name.clear();
        self.user_name_by_id.clear();
    }

    /// Get the user info cache's version.
    pub fn version(&self) -> u64 {
        self.version
    }

    /// Set the user info cache's version.
    pub fn set_version(&mut self, version: UserInfoVersion) {
        self.version = version;
    }
}

```

## High-Level Overview

This file (`user_manager.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 114
- Total characters: 3483
- Identifiers found: 44

### Extracted Identifiers

The following 44 identifiers were extracted from this file:

- `GrantPrivilege`
- `HashMap`
- `RisingWave`
- `Some`
- `UserCatalog`
- `UserId`
- `UserInfo`
- `UserInfoManager`
- `UserInfoVersion`
- `authorize`
- `clear`
- `clone`
- `cloned`
- `collect_vec`
- `create_user`
- `default`
- `derivable_impls`
- `drop_user`
- `expect`
- `get`
- `get_all_users`
- `get_mut`
- `get_user_by_name`
- `get_user_mut`
- `get_user_name_by_id`
- `get_user_name_map`
- `insert`
- `into`
- `new`
- `old_name`
- `remove`
- `risingwave_pb`
- `set_version`
- `try_insert`
- `unwrap`
- `update_user`
- `user_by_name`
- `user_catalog`
- `user_info`
- `user_name`
- `user_name_by_id`
- `values`
- `verify`
- `version`

## Code Structure

### Functions/Methods (14 found)

- `default()`
- `get_user_mut()`
- `get_all_users()`
- `get_user_by_name()`
- `get_user_name_by_id()`
- `get_user_name_map()`
- `create_user()`
- `drop_user()`
- `update_user()`
- `authorize()`
- `verify()`
- `clear()`
- `version()`
- `set_version()`

### Types/Classes (1 found)

- `UserInfoManager`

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
