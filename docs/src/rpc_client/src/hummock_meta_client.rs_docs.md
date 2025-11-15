# Documentation: hummock_meta_client.rs

## File Metadata
- **Path:** `src/rpc_client/src/hummock_meta_client.rs`
- **Type:** .rs
- **Size:** 3005 characters, 84 lines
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

use async_trait::async_trait;
use futures::stream::BoxStream;
use risingwave_hummock_sdk::version::HummockVersion;
use risingwave_hummock_sdk::{HummockEpoch, HummockVersionId, ObjectIdRange, SyncResult};
use risingwave_pb::hummock::{
    PbHummockVersion, SubscribeCompactionEventRequest, SubscribeCompactionEventResponse,
};
use risingwave_pb::iceberg_compaction::{
    SubscribeIcebergCompactionEventRequest, SubscribeIcebergCompactionEventResponse,
};
use tokio::sync::mpsc::UnboundedSender;

pub type CompactionEventItem = std::result::Result<SubscribeCompactionEventResponse, tonic::Status>;
pub type IcebergCompactionEventItem =
    std::result::Result<SubscribeIcebergCompactionEventResponse, tonic::Status>;

use crate::error::Result;

pub type HummockMetaClientChangeLogInfo = Vec<u64>;

#[async_trait]
pub trait HummockMetaClient: Send + Sync + 'static {
    async fn unpin_version_before(&self, unpin_version_before: HummockVersionId) -> Result<()>;
    async fn get_current_version(&self) -> Result<HummockVersion>;
    async fn get_new_object_ids(&self, number: u32) -> Result<ObjectIdRange>;
    // We keep `commit_epoch` only for test/benchmark.
    async fn commit_epoch_with_change_log(
        &self,
        epoch: HummockEpoch,
        sync_result: SyncResult,
        change_log_info: Option<HummockMetaClientChangeLogInfo>,
    ) -> Result<()>;
    async fn commit_epoch(&self, epoch: HummockEpoch, sync_result: SyncResult) -> Result<()> {
        self.commit_epoch_with_change_log(epoch, sync_result, None)
            .await
    }
    async fn trigger_manual_compaction(
        &self,
        compaction_group_id: u64,
        table_id: u32,
        level: u32,
        sst_ids: Vec<u64>,
    ) -> Result<()>;
    async fn trigger_full_gc(
        &self,
        sst_retention_time_sec: u64,
        prefix: Option<String>,
    ) -> Result<()>;

    async fn subscribe_compaction_event(
        &self,
    ) -> Result<(
        UnboundedSender<SubscribeCompactionEventRequest>,
        BoxStream<'static, CompactionEventItem>,
    )>;

    async fn get_version_by_epoch(
        &self,
        epoch: HummockEpoch,
        table_id: u32,
    ) -> Result<PbHummockVersion>;

    async fn subscribe_iceberg_compaction_event(
        &self,
    ) -> Result<(
        UnboundedSender<SubscribeIcebergCompactionEventRequest>,
        BoxStream<'static, IcebergCompactionEventItem>,
    )>;
}

```

## High-Level Overview

This file (`hummock_meta_client.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 84
- Total characters: 3005
- Identifiers found: 37

### Extracted Identifiers

The following 37 identifiers were extracted from this file:

- `BoxStream`
- `CompactionEventItem`
- `HummockEpoch`
- `HummockMetaClient`
- `HummockMetaClientChangeLogInfo`
- `HummockVersion`
- `HummockVersionId`
- `IcebergCompactionEventItem`
- `ObjectIdRange`
- `PbHummockVersion`
- `RisingWave`
- `SubscribeCompactionEventRequest`
- `SubscribeCompactionEventResponse`
- `SubscribeIcebergCompactionEventRequest`
- `SubscribeIcebergCompactionEventResponse`
- `SyncResult`
- `UnboundedSender`
- `async_trait`
- `change_log_info`
- `commit_epoch`
- `commit_epoch_with_change_log`
- `compaction_group_id`
- `get_current_version`
- `get_new_object_ids`
- `get_version_by_epoch`
- `iceberg_compaction`
- `risingwave_hummock_sdk`
- `risingwave_pb`
- `sst_ids`
- `sst_retention_time_sec`
- `subscribe_compaction_event`
- `subscribe_iceberg_compaction_event`
- `sync_result`
- `table_id`
- `trigger_full_gc`
- `trigger_manual_compaction`
- `unpin_version_before`

## Code Structure

### Functions/Methods (10 found)

- `unpin_version_before()`
- `get_current_version()`
- `get_new_object_ids()`
- `commit_epoch_with_change_log()`
- `commit_epoch()`
- `trigger_manual_compaction()`
- `trigger_full_gc()`
- `subscribe_compaction_event()`
- `get_version_by_epoch()`
- `subscribe_iceberg_compaction_event()`

### Types/Classes (1 found)

- `HummockMetaClient`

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
