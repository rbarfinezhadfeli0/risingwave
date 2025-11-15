# Documentation: mod.rs

## File Metadata
- **Path:** `src/frontend/src/rpc/mod.rs`
- **Type:** .rs
- **Size:** 5182 characters, 151 lines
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
use pgwire::pg_server::{BoxedError, Session, SessionManager};
use risingwave_pb::ddl_service::{ReplaceJobPlan, TableSchemaChange, replace_job_plan};
use risingwave_pb::frontend_service::frontend_service_server::FrontendService;
use risingwave_pb::frontend_service::{
    GetRunningSqlsRequest, GetRunningSqlsResponse, GetTableReplacePlanRequest,
    GetTableReplacePlanResponse, RunningSql,
};
use risingwave_rpc_client::error::ToTonicStatus;
use risingwave_sqlparser::ast::ObjectName;
use tonic::{Request as RpcRequest, Response as RpcResponse, Status};

use crate::error::RwError;
use crate::handler::create_source::SqlColumnStrategy;
use crate::handler::{get_new_table_definition_for_cdc_table, get_replace_table_plan};
use crate::session::{SESSION_MANAGER, SessionMapRef};

#[derive(thiserror::Error, Debug)]
pub enum AutoSchemaChangeError {
    #[error("frontend error")]
    FrontendError(
        #[from]
        #[backtrace]
        RwError,
    ),
}

impl From<BoxedError> for AutoSchemaChangeError {
    fn from(err: BoxedError) -> Self {
        AutoSchemaChangeError::FrontendError(RwError::from(err))
    }
}

impl From<AutoSchemaChangeError> for tonic::Status {
    fn from(err: AutoSchemaChangeError) -> Self {
        err.to_status(tonic::Code::Internal, "frontend")
    }
}

#[derive(Default)]
pub struct FrontendServiceImpl {
    session_map: SessionMapRef,
}

impl FrontendServiceImpl {
    pub fn new(session_map: SessionMapRef) -> Self {
        Self { session_map }
    }
}

#[async_trait::async_trait]
impl FrontendService for FrontendServiceImpl {
    async fn get_table_replace_plan(
        &self,
        request: RpcRequest<GetTableReplacePlanRequest>,
    ) -> Result<RpcResponse<GetTableReplacePlanResponse>, Status> {
        let req = request.into_inner();
        tracing::info!("get_table_replace_plan for table {}", req.table_name);

        let table_change = req.table_change.expect("schema change message is required");
        let replace_plan =
            get_new_table_plan(table_change, req.table_name, req.database_id, req.owner).await?;

        Ok(RpcResponse::new(GetTableReplacePlanResponse {
            replace_plan: Some(replace_plan),
        }))
    }

    async fn get_running_sqls(
        &self,
        _request: RpcRequest<GetRunningSqlsRequest>,
    ) -> Result<RpcResponse<GetRunningSqlsResponse>, Status> {
        let running_sqls = self
            .session_map
            .read()
            .values()
            .map(|s| RunningSql {
                process_id: s.id().0,
                user_name: s.user_name(),
                peer_addr: format!("{}", s.peer_addr()),
                database: s.database(),
                elapsed_millis: s.elapse_since_running_sql().and_then(|e| e.try_into().ok()),
                sql: s.running_sql().map(|sql| format!("{}", sql)),
            })
            .collect();
        Ok(RpcResponse::new(GetRunningSqlsResponse { running_sqls }))
    }
}

/// Get the new table plan for the given table schema change
async fn get_new_table_plan(
    table_change: TableSchemaChange,
    table_name: String,
    database_id: u32,
    owner: u32,
) -> Result<ReplaceJobPlan, AutoSchemaChangeError> {
    tracing::info!("get_new_table_plan for table {}", table_name);

    let session_mgr = SESSION_MANAGER
        .get()
        .expect("session manager has been initialized");

    // get a session object for the corresponding user and database
    let session = session_mgr.create_dummy_session(database_id, owner)?;

    let new_version_columns = table_change
        .columns
        .into_iter()
        .map(|c| c.into())
        .collect_vec();
    let table_name = ObjectName::from(vec![table_name.as_str().into()]);

    let (new_table_definition, original_catalog) =
        get_new_table_definition_for_cdc_table(&session, table_name.clone(), &new_version_columns)
            .await?;
    let (_, table, graph, col_index_mapping, job_type) = get_replace_table_plan(
        &session,
        table_name,
        new_table_definition,
        &original_catalog,
        SqlColumnStrategy::FollowUnchecked, // not used
    )
    .await?;

    Ok(ReplaceJobPlan {
        replace_job: Some(replace_job_plan::ReplaceJob::ReplaceTable(
            replace_job_plan::ReplaceTable {
                table: Some(table),
                source: None, // none for cdc table
                job_type: job_type as _,
            },
        )),
        fragment_graph: Some(graph),
        table_col_index_mapping: Some(col_index_mapping.to_protobuf()),
    })
}

```

## High-Level Overview

This file (`mod.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 151
- Total characters: 5182
- Identifiers found: 84

### Extracted Identifiers

The following 84 identifiers were extracted from this file:

- `AutoSchemaChangeError`
- `BoxedError`
- `FollowUnchecked`
- `FrontendError`
- `FrontendService`
- `FrontendServiceImpl`
- `GetRunningSqlsRequest`
- `GetRunningSqlsResponse`
- `GetTableReplacePlanRequest`
- `GetTableReplacePlanResponse`
- `ObjectName`
- `ReplaceJob`
- `ReplaceJobPlan`
- `ReplaceTable`
- `RisingWave`
- `RpcRequest`
- `RpcResponse`
- `RunningSql`
- `RwError`
- `SessionManager`
- `SessionMapRef`
- `Some`
- `SqlColumnStrategy`
- `TableSchemaChange`
- `ToTonicStatus`
- `and_then`
- `as_str`
- `async_trait`
- `clone`
- `col_index_mapping`
- `collect`
- `collect_vec`
- `create_dummy_session`
- `create_source`
- `database`
- `database_id`
- `ddl_service`
- `derive`
- `elapse_since_running_sql`
- `elapsed_millis`
- `error`
- `expect`
- `fragment_graph`
- `from`
- `frontend_service`
- `frontend_service_server`
- `get`
- `get_new_table_definition_for_cdc_table`
- `get_new_table_plan`
- `get_replace_table_plan`

_(... and 34 more)_

## Code Structure

### Functions/Methods (6 found)

- `from()`
- `from()`
- `new()`
- `get_table_replace_plan()`
- `get_running_sqls()`
- `get_new_table_plan()`

### Types/Classes (2 found)

- `AutoSchemaChangeError`
- `FrontendServiceImpl`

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
