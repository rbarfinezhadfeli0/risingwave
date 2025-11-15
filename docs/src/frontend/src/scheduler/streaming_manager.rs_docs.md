# Documentation: streaming_manager.rs

## File Metadata
- **Path:** `src/frontend/src/scheduler/streaming_manager.rs`
- **Type:** .rs
- **Size:** 3677 characters, 138 lines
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
use std::fmt::{Debug, Formatter};
use std::sync::Arc;

use itertools::Itertools;
use parking_lot::RwLock;
use pgwire::pg_server::SessionId;
use risingwave_pb::meta::cancel_creating_jobs_request::{
    CreatingJobInfo, CreatingJobInfos, PbJobs,
};
use uuid::Uuid;

use crate::catalog::{DatabaseId, SchemaId};
use crate::meta_client::FrontendMetaClient;

#[derive(Clone, Debug, Hash, Eq, PartialEq)]
pub struct TaskId {
    pub id: String,
}

impl std::fmt::Display for TaskId {
    fn fmt(&self, f: &mut Formatter<'_>) -> std::fmt::Result {
        write!(f, "TaskId:{}", self.id)
    }
}

impl Default for TaskId {
    fn default() -> Self {
        Self {
            id: Uuid::new_v4().to_string(),
        }
    }
}

pub type StreamingJobTrackerRef = Arc<StreamingJobTracker>;

pub struct StreamingJobTracker {
    creating_streaming_job: RwLock<HashMap<TaskId, CreatingStreamingJobInfo>>,
    meta_client: Arc<dyn FrontendMetaClient>,
}

impl StreamingJobTracker {
    pub fn new(meta_client: Arc<dyn FrontendMetaClient>) -> Self {
        Self {
            creating_streaming_job: RwLock::new(HashMap::default()),
            meta_client,
        }
    }
}

#[derive(Clone, Default)]
pub struct CreatingStreamingJobInfo {
    /// Identified by `process_id`, `secret_key`.
    session_id: SessionId,
    info: CreatingJobInfo,
}

impl CreatingStreamingJobInfo {
    pub fn new(
        session_id: SessionId,
        database_id: DatabaseId,
        schema_id: SchemaId,
        name: String,
    ) -> Self {
        Self {
            session_id,
            info: CreatingJobInfo {
                database_id,
                schema_id,
                name,
            },
        }
    }
}

pub struct StreamingJobGuard<'a> {
    task_id: TaskId,
    tracker: &'a StreamingJobTracker,
}

impl Drop for StreamingJobGuard<'_> {
    fn drop(&mut self) {
        self.tracker.delete_job(&self.task_id);
    }
}

impl StreamingJobTracker {
    pub fn guard(&self, task_info: CreatingStreamingJobInfo) -> StreamingJobGuard<'_> {
        let task_id = TaskId::default();
        self.add_job(task_id.clone(), task_info);
        StreamingJobGuard {
            task_id,
            tracker: self,
        }
    }

    fn add_job(&self, task_id: TaskId, info: CreatingStreamingJobInfo) {
        self.creating_streaming_job.write().insert(task_id, info);
    }

    fn delete_job(&self, task_id: &TaskId) {
        self.creating_streaming_job.write().remove(task_id);
    }

    pub fn abort_jobs(&self, session_id: SessionId) {
        let jobs = self
            .creating_streaming_job
            .read()
            .values()
            .filter(|job| job.session_id == session_id)
            .cloned()
            .collect_vec();

        let client = self.meta_client.clone();
        tokio::spawn(async move {
            client
                .cancel_creating_jobs(PbJobs::Infos(CreatingJobInfos {
                    infos: jobs.into_iter().map(|job| job.info).collect_vec(),
                }))
                .await
        });
    }
}

```

## High-Level Overview

This file (`streaming_manager.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 138
- Total characters: 3677
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `CreatingJobInfo`
- `CreatingJobInfos`
- `CreatingStreamingJobInfo`
- `DatabaseId`
- `FrontendMetaClient`
- `HashMap`
- `Infos`
- `PartialEq`
- `PbJobs`
- `RisingWave`
- `RwLock`
- `SchemaId`
- `SessionId`
- `StreamingJobGuard`
- `StreamingJobTracker`
- `StreamingJobTrackerRef`
- `TaskId`
- `abort_jobs`
- `add_job`
- `cancel_creating_jobs`
- `cancel_creating_jobs_request`
- `clone`
- `cloned`
- `collect_vec`
- `creating_streaming_job`
- `database_id`
- `default`
- `delete_job`
- `derive`
- `drop`
- `filter`
- `fmt`
- `guard`
- `insert`
- `into_iter`
- `map`
- `meta_client`
- `new`
- `new_v4`
- `parking_lot`
- `pg_server`
- `process_id`
- `read`
- `remove`
- `risingwave_pb`
- `schema_id`
- `secret_key`
- `session_id`
- `spawn`
- `task_id`

_(... and 4 more)_

## Code Structure

### Functions/Methods (9 found)

- `fmt()`
- `default()`
- `new()`
- `new()`
- `drop()`
- `guard()`
- `add_job()`
- `delete_job()`
- `abort_jobs()`

### Types/Classes (4 found)

- `TaskId`
- `StreamingJobTracker`
- `CreatingStreamingJobInfo`
- `StreamingJobGuard`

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
