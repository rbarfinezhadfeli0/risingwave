# Documentation: hummock_meta_client.rs

## File Metadata
- **Path:** `src/storage/src/hummock/hummock_meta_client.rs`
- **Type:** .rs
- **Size:** 3989 characters, 126 lines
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

use std::sync::Arc;

use async_trait::async_trait;
use futures::stream::BoxStream;
use risingwave_hummock_sdk::version::HummockVersion;
use risingwave_hummock_sdk::{ObjectIdRange, SyncResult};
use risingwave_pb::hummock::{PbHummockVersion, SubscribeCompactionEventRequest};
use risingwave_pb::iceberg_compaction::SubscribeIcebergCompactionEventRequest;
use risingwave_rpc_client::error::Result;
use risingwave_rpc_client::{
    CompactionEventItem, HummockMetaClient, HummockMetaClientChangeLogInfo,
    IcebergCompactionEventItem, MetaClient,
};
use tokio::sync::mpsc::UnboundedSender;

use crate::hummock::{HummockEpoch, HummockVersionId};
use crate::monitor::HummockMetrics;

pub struct MonitoredHummockMetaClient {
    meta_client: MetaClient,

    stats: Arc<HummockMetrics>,
}

impl MonitoredHummockMetaClient {
    pub fn new(meta_client: MetaClient, stats: Arc<HummockMetrics>) -> MonitoredHummockMetaClient {
        MonitoredHummockMetaClient { meta_client, stats }
    }

    pub fn get_inner(&self) -> &MetaClient {
        &self.meta_client
    }
}

#[async_trait]
impl HummockMetaClient for MonitoredHummockMetaClient {
    async fn unpin_version_before(&self, unpin_version_before: HummockVersionId) -> Result<()> {
        self.meta_client
            .unpin_version_before(unpin_version_before)
            .await
    }

    async fn get_current_version(&self) -> Result<HummockVersion> {
        self.meta_client.get_current_version().await
    }

    async fn get_new_object_ids(&self, number: u32) -> Result<ObjectIdRange> {
        self.stats.get_new_sst_ids_counts.inc();
        let timer = self.stats.get_new_sst_ids_latency.start_timer();
        let res = self.meta_client.get_new_object_ids(number).await;
        timer.observe_duration();
        res
    }

    async fn commit_epoch_with_change_log(
        &self,
        _epoch: HummockEpoch,
        _sync_result: SyncResult,
        _change_log_info: Option<HummockMetaClientChangeLogInfo>,
    ) -> Result<()> {
        panic!("Only meta service can commit_epoch in production.")
    }

    async fn trigger_manual_compaction(
        &self,
        compaction_group_id: u64,
        table_id: u32,
        level: u32,
        sst_ids: Vec<u64>,
    ) -> Result<()> {
        self.meta_client
            .trigger_manual_compaction(compaction_group_id, table_id, level, sst_ids)
            .await
    }

    async fn trigger_full_gc(
        &self,
        sst_retention_time_sec: u64,
        prefix: Option<String>,
    ) -> Result<()> {
        self.meta_client
            .trigger_full_gc(sst_retention_time_sec, prefix)
            .await
    }

    async fn subscribe_compaction_event(
        &self,
    ) -> Result<(
        UnboundedSender<SubscribeCompactionEventRequest>,
        BoxStream<'static, CompactionEventItem>,
    )> {
        self.meta_client.subscribe_compaction_event().await
    }

    async fn get_version_by_epoch(
        &self,
        epoch: HummockEpoch,
        table_id: u32,
    ) -> Result<PbHummockVersion> {
        self.meta_client.get_version_by_epoch(epoch, table_id).await
    }

    async fn subscribe_iceberg_compaction_event(
        &self,
    ) -> Result<(
        UnboundedSender<SubscribeIcebergCompactionEventRequest>,
        BoxStream<'static, IcebergCompactionEventItem>,
    )> {
        self.meta_client.subscribe_iceberg_compaction_event().await
    }
}

```

## High-Level Overview

This file (`hummock_meta_client.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 126
- Total characters: 3989
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `BoxStream`
- `CompactionEventItem`
- `HummockEpoch`
- `HummockMetaClient`
- `HummockMetaClientChangeLogInfo`
- `HummockMetrics`
- `HummockVersion`
- `HummockVersionId`
- `IcebergCompactionEventItem`
- `MetaClient`
- `MonitoredHummockMetaClient`
- `ObjectIdRange`
- `PbHummockVersion`
- `RisingWave`
- `SubscribeCompactionEventRequest`
- `SubscribeIcebergCompactionEventRequest`
- `SyncResult`
- `UnboundedSender`
- `async_trait`
- `commit_epoch`
- `commit_epoch_with_change_log`
- `compaction_group_id`
- `get_current_version`
- `get_inner`
- `get_new_object_ids`
- `get_new_sst_ids_counts`
- `get_new_sst_ids_latency`
- `get_version_by_epoch`
- `iceberg_compaction`
- `inc`
- `meta_client`
- `new`
- `observe_duration`
- `risingwave_hummock_sdk`
- `risingwave_pb`
- `risingwave_rpc_client`
- `sst_ids`
- `sst_retention_time_sec`
- `start_timer`
- `subscribe_compaction_event`
- `subscribe_iceberg_compaction_event`
- `table_id`
- `trigger_full_gc`
- `trigger_manual_compaction`
- `unpin_version_before`

## Code Structure

### Functions/Methods (11 found)

- `new()`
- `get_inner()`
- `unpin_version_before()`
- `get_current_version()`
- `get_new_object_ids()`
- `commit_epoch_with_change_log()`
- `trigger_manual_compaction()`
- `trigger_full_gc()`
- `subscribe_compaction_event()`
- `get_version_by_epoch()`
- `subscribe_iceberg_compaction_event()`

### Types/Classes (1 found)

- `MonitoredHummockMetaClient`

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
