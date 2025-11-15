# Documentation: user_service.rs

## File Metadata
- **Path:** `src/meta/service/src/user_service.rs`
- **Type:** .rs
- **Size:** 4601 characters, 150 lines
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

use itertools::Itertools;
use risingwave_meta::manager::MetadataManager;
use risingwave_meta_model::UserId;
use risingwave_pb::user::update_user_request::UpdateField;
use risingwave_pb::user::user_service_server::UserService;
use risingwave_pb::user::{
    CreateUserRequest, CreateUserResponse, DropUserRequest, DropUserResponse,
    GrantPrivilegeRequest, GrantPrivilegeResponse, RevokePrivilegeRequest, RevokePrivilegeResponse,
    UpdateUserRequest, UpdateUserResponse,
};
use tonic::{Request, Response, Status};

pub struct UserServiceImpl {
    metadata_manager: MetadataManager,
}

impl UserServiceImpl {
    pub fn new(metadata_manager: MetadataManager) -> Self {
        Self { metadata_manager }
    }
}

#[async_trait::async_trait]
impl UserService for UserServiceImpl {
    #[cfg_attr(coverage, coverage(off))]
    async fn create_user(
        &self,
        request: Request<CreateUserRequest>,
    ) -> Result<Response<CreateUserResponse>, Status> {
        let req = request.into_inner();
        let version = self
            .metadata_manager
            .catalog_controller
            .create_user(req.get_user()?.clone())
            .await?;

        Ok(Response::new(CreateUserResponse {
            status: None,
            version,
        }))
    }

    #[cfg_attr(coverage, coverage(off))]
    async fn drop_user(
        &self,
        request: Request<DropUserRequest>,
    ) -> Result<Response<DropUserResponse>, Status> {
        let req = request.into_inner();
        let version = self
            .metadata_manager
            .catalog_controller
            .drop_user(req.user_id as _)
            .await?;

        Ok(Response::new(DropUserResponse {
            status: None,
            version,
        }))
    }

    #[cfg_attr(coverage, coverage(off))]
    async fn update_user(
        &self,
        request: Request<UpdateUserRequest>,
    ) -> Result<Response<UpdateUserResponse>, Status> {
        let req = request.into_inner();
        let update_fields = req
            .update_fields
            .iter()
            .map(|i| UpdateField::try_from(*i).unwrap())
            .collect_vec();
        let user = req.get_user()?.clone();

        let version = self
            .metadata_manager
            .catalog_controller
            .update_user(user, &update_fields)
            .await?;

        Ok(Response::new(UpdateUserResponse {
            status: None,
            version,
        }))
    }

    #[cfg_attr(coverage, coverage(off))]
    async fn grant_privilege(
        &self,
        request: Request<GrantPrivilegeRequest>,
    ) -> Result<Response<GrantPrivilegeResponse>, Status> {
        let req = request.into_inner();
        let user_ids: Vec<_> = req.get_user_ids().iter().map(|id| *id as UserId).collect();
        let version = self
            .metadata_manager
            .catalog_controller
            .grant_privilege(
                user_ids,
                req.get_privileges(),
                req.granted_by as _,
                req.with_grant_option,
            )
            .await?;

        Ok(Response::new(GrantPrivilegeResponse {
            status: None,
            version,
        }))
    }

    #[cfg_attr(coverage, coverage(off))]
    async fn revoke_privilege(
        &self,
        request: Request<RevokePrivilegeRequest>,
    ) -> Result<Response<RevokePrivilegeResponse>, Status> {
        let req = request.into_inner();
        let user_ids: Vec<_> = req.get_user_ids().iter().map(|id| *id as UserId).collect();
        let version = self
            .metadata_manager
            .catalog_controller
            .revoke_privilege(
                user_ids,
                req.get_privileges(),
                req.granted_by as _,
                req.revoke_by as _,
                req.revoke_grant_option,
                req.cascade,
            )
            .await?;

        Ok(Response::new(RevokePrivilegeResponse {
            status: None,
            version,
        }))
    }
}

```

## High-Level Overview

This file (`user_service.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 150
- Total characters: 4601
- Identifiers found: 50

### Extracted Identifiers

The following 50 identifiers were extracted from this file:

- `CreateUserRequest`
- `CreateUserResponse`
- `DropUserRequest`
- `DropUserResponse`
- `GrantPrivilegeRequest`
- `GrantPrivilegeResponse`
- `MetadataManager`
- `RevokePrivilegeRequest`
- `RevokePrivilegeResponse`
- `RisingWave`
- `UpdateField`
- `UpdateUserRequest`
- `UpdateUserResponse`
- `UserId`
- `UserService`
- `UserServiceImpl`
- `async_trait`
- `catalog_controller`
- `cfg_attr`
- `clone`
- `collect`
- `collect_vec`
- `coverage`
- `create_user`
- `drop_user`
- `get_privileges`
- `get_user`
- `get_user_ids`
- `grant_privilege`
- `granted_by`
- `into_inner`
- `iter`
- `map`
- `metadata_manager`
- `new`
- `revoke_by`
- `revoke_grant_option`
- `revoke_privilege`
- `risingwave_meta`
- `risingwave_meta_model`
- `risingwave_pb`
- `try_from`
- `unwrap`
- `update_fields`
- `update_user`
- `update_user_request`
- `user_id`
- `user_ids`
- `user_service_server`
- `with_grant_option`

## Code Structure

### Functions/Methods (6 found)

- `new()`
- `create_user()`
- `drop_user()`
- `update_user()`
- `grant_privilege()`
- `revoke_privilege()`

### Types/Classes (1 found)

- `UserServiceImpl`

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
