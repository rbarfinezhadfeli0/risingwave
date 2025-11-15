# Documentation: mod.rs

## File Metadata
- **Path:** `src/meta/src/barrier/context/mod.rs`
- **Type:** .rs
- **Size:** 3743 characters, 121 lines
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

mod context_impl;
mod recovery;

use std::future::Future;
use std::sync::Arc;

use arc_swap::ArcSwap;
use risingwave_common::catalog::DatabaseId;
use risingwave_pb::common::WorkerNode;
use risingwave_pb::hummock::HummockVersionStats;
use risingwave_pb::stream_service::streaming_control_stream_request::PbInitRequest;
use risingwave_rpc_client::StreamingControlHandle;

use crate::MetaResult;
use crate::barrier::command::CommandContext;
use crate::barrier::progress::TrackingJob;
use crate::barrier::schedule::{MarkReadyOptions, ScheduledBarriers};
use crate::barrier::{
    BarrierManagerStatus, BarrierWorkerRuntimeInfoSnapshot, DatabaseRuntimeInfoSnapshot,
    RecoveryReason, Scheduled,
};
use crate::hummock::{CommitEpochInfo, HummockManagerRef};
use crate::manager::{MetaSrvEnv, MetadataManager};
use crate::stream::{ScaleControllerRef, SourceManagerRef};

pub(super) trait GlobalBarrierWorkerContext: Send + Sync + 'static {
    fn commit_epoch(
        &self,
        commit_info: CommitEpochInfo,
    ) -> impl Future<Output = MetaResult<HummockVersionStats>> + Send + '_;

    async fn next_scheduled(&self) -> Scheduled;
    fn abort_and_mark_blocked(
        &self,
        database_id: Option<DatabaseId>,
        recovery_reason: RecoveryReason,
    );
    fn mark_ready(&self, options: MarkReadyOptions);

    fn post_collect_command<'a>(
        &'a self,
        command: &'a CommandContext,
    ) -> impl Future<Output = MetaResult<()>> + Send + 'a;

    async fn notify_creating_job_failed(&self, database_id: Option<DatabaseId>, err: String);

    fn finish_creating_job(
        &self,
        job: TrackingJob,
    ) -> impl Future<Output = MetaResult<()>> + Send + '_;

    async fn new_control_stream(
        &self,
        node: &WorkerNode,
        init_request: &PbInitRequest,
    ) -> MetaResult<StreamingControlHandle>;

    async fn reload_runtime_info(&self) -> MetaResult<BarrierWorkerRuntimeInfoSnapshot>;

    async fn reload_database_runtime_info(
        &self,
        database_id: DatabaseId,
    ) -> MetaResult<Option<DatabaseRuntimeInfoSnapshot>>;
}

pub(super) struct GlobalBarrierWorkerContextImpl {
    scheduled_barriers: ScheduledBarriers,

    status: Arc<ArcSwap<BarrierManagerStatus>>,

    pub(super) metadata_manager: MetadataManager,

    hummock_manager: HummockManagerRef,

    source_manager: SourceManagerRef,

    scale_controller: ScaleControllerRef,

    pub(super) env: MetaSrvEnv,
}

impl GlobalBarrierWorkerContextImpl {
    pub(super) fn new(
        scheduled_barriers: ScheduledBarriers,
        status: Arc<ArcSwap<BarrierManagerStatus>>,
        metadata_manager: MetadataManager,
        hummock_manager: HummockManagerRef,
        source_manager: SourceManagerRef,
        scale_controller: ScaleControllerRef,
        env: MetaSrvEnv,
    ) -> Self {
        Self {
            scheduled_barriers,
            status,
            metadata_manager,
            hummock_manager,
            source_manager,
            scale_controller,
            env,
        }
    }

    pub(super) fn status(&self) -> Arc<ArcSwap<BarrierManagerStatus>> {
        self.status.clone()
    }
}

```

## High-Level Overview

This file (`mod.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 121
- Total characters: 3743
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `ArcSwap`
- `BarrierManagerStatus`
- `BarrierWorkerRuntimeInfoSnapshot`
- `CommandContext`
- `CommitEpochInfo`
- `DatabaseId`
- `DatabaseRuntimeInfoSnapshot`
- `GlobalBarrierWorkerContext`
- `GlobalBarrierWorkerContextImpl`
- `HummockManagerRef`
- `HummockVersionStats`
- `MarkReadyOptions`
- `MetaResult`
- `MetaSrvEnv`
- `MetadataManager`
- `PbInitRequest`
- `RecoveryReason`
- `RisingWave`
- `ScaleControllerRef`
- `ScheduledBarriers`
- `SourceManagerRef`
- `StreamingControlHandle`
- `TrackingJob`
- `WorkerNode`
- `abort_and_mark_blocked`
- `arc_swap`
- `clone`
- `commit_epoch`
- `commit_info`
- `context_impl`
- `database_id`
- `finish_creating_job`
- `hummock_manager`
- `init_request`
- `mark_ready`
- `metadata_manager`
- `new`
- `new_control_stream`
- `next_scheduled`
- `notify_creating_job_failed`
- `post_collect_command`
- `pub`
- `recovery_reason`
- `reload_database_runtime_info`
- `reload_runtime_info`
- `risingwave_common`
- `risingwave_pb`
- `risingwave_rpc_client`
- `scale_controller`
- `scheduled_barriers`

_(... and 4 more)_

## Code Structure

### Functions/Methods (12 found)

- `commit_epoch()`
- `next_scheduled()`
- `abort_and_mark_blocked()`
- `mark_ready()`
- `post_collect_command()`
- `notify_creating_job_failed()`
- `finish_creating_job()`
- `new_control_stream()`
- `reload_runtime_info()`
- `reload_database_runtime_info()`
- `new()`
- `status()`

### Types/Classes (2 found)

- `GlobalBarrierWorkerContext`
- `GlobalBarrierWorkerContextImpl`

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
