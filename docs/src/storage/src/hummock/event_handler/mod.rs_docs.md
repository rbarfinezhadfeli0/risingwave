# Documentation: mod.rs

## File Metadata
- **Path:** `src/storage/src/hummock/event_handler/mod.rs`
- **Type:** .rs
- **Size:** 7408 characters, 237 lines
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

use std::collections::{HashMap, HashSet};
use std::sync::Arc;

use parking_lot::{RwLock, RwLockReadGuard};
use risingwave_common::bitmap::Bitmap;
use risingwave_common::catalog::TableId;
use risingwave_hummock_sdk::{HummockEpoch, HummockRawObjectId};
use thiserror_ext::AsReport;
use tokio::sync::oneshot;

use crate::hummock::HummockResult;
use crate::hummock::shared_buffer::shared_buffer_batch::{SharedBufferBatch, SharedBufferBatchId};
use crate::mem_table::ImmutableMemtable;
use crate::store::SealCurrentEpochOptions;

pub mod hummock_event_handler;
pub mod refiller;
pub mod uploader;

pub use hummock_event_handler::HummockEventHandler;
use risingwave_hummock_sdk::version::{HummockVersion, HummockVersionDelta};

use super::store::version::HummockReadVersion;
use crate::hummock::event_handler::hummock_event_handler::HummockEventSender;
use crate::hummock::event_handler::uploader::SyncedData;

#[derive(Debug)]
pub struct BufferWriteRequest {
    pub batch: SharedBufferBatch,
    pub epoch: HummockEpoch,
    pub grant_sender: oneshot::Sender<()>,
}

#[derive(Debug)]
pub enum HummockVersionUpdate {
    VersionDeltas(Vec<HummockVersionDelta>),
    PinnedVersion(Box<HummockVersion>),
}

pub enum HummockEvent {
    /// Notify that we may flush the shared buffer.
    BufferMayFlush,

    /// An epoch is going to be synced. Once the event is processed, there will be no more flush
    /// task on this epoch. Previous concurrent flush task join handle will be returned by the join
    /// handle sender.
    SyncEpoch {
        sync_result_sender: oneshot::Sender<HummockResult<SyncedData>>,
        sync_table_epochs: Vec<(HummockEpoch, HashSet<TableId>)>,
    },

    /// Clear shared buffer and reset all states
    Clear(oneshot::Sender<()>, Option<HashSet<TableId>>),

    Shutdown,

    ImmToUploader {
        instance_id: SharedBufferBatchId,
        imm: ImmutableMemtable,
    },

    StartEpoch {
        epoch: HummockEpoch,
        table_ids: HashSet<TableId>,
    },

    InitEpoch {
        instance_id: LocalInstanceId,
        init_epoch: HummockEpoch,
    },

    LocalSealEpoch {
        instance_id: LocalInstanceId,
        next_epoch: HummockEpoch,
        opts: SealCurrentEpochOptions,
    },

    #[cfg(any(test, feature = "test"))]
    /// Flush all previous event. When all previous events has been consumed, the event handler
    /// will notify
    FlushEvent(oneshot::Sender<()>),

    RegisterReadVersion {
        table_id: TableId,
        new_read_version_sender: oneshot::Sender<(HummockReadVersionRef, LocalInstanceGuard)>,
        is_replicated: bool,
        vnodes: Arc<Bitmap>,
    },

    DestroyReadVersion {
        instance_id: LocalInstanceId,
    },

    GetMinUncommittedObjectId {
        result_tx: oneshot::Sender<Option<HummockRawObjectId>>,
    },
}

impl HummockEvent {
    fn to_debug_string(&self) -> String {
        match self {
            HummockEvent::BufferMayFlush => "BufferMayFlush".to_owned(),

            HummockEvent::SyncEpoch {
                sync_result_sender: _,
                sync_table_epochs,
            } => format!("AwaitSyncEpoch epoch {:?}", sync_table_epochs),

            HummockEvent::Clear(_, table_ids) => {
                format!("Clear {:?}", table_ids)
            }

            HummockEvent::Shutdown => "Shutdown".to_owned(),

            HummockEvent::StartEpoch { epoch, table_ids } => {
                format!("StartEpoch {} {:?}", epoch, table_ids)
            }

            HummockEvent::InitEpoch {
                instance_id,
                init_epoch,
            } => {
                format!("InitEpoch {} {}", instance_id, init_epoch)
            }

            HummockEvent::ImmToUploader { instance_id, imm } => {
                format!("ImmToUploader {} {}", instance_id, imm.batch_id())
            }

            HummockEvent::LocalSealEpoch {
                instance_id,
                next_epoch,
                opts,
            } => {
                format!(
                    "LocalSealEpoch next_epoch: {}, instance_id: {}, opts: {:?}",
                    next_epoch, instance_id, opts
                )
            }

            HummockEvent::RegisterReadVersion {
                table_id,
                new_read_version_sender: _,
                is_replicated,
                vnodes: _,
            } => format!(
                "RegisterReadVersion table_id {:?}, is_replicated: {:?}",
                table_id, is_replicated
            ),

            HummockEvent::DestroyReadVersion { instance_id } => {
                format!("DestroyReadVersion instance_id {:?}", instance_id)
            }

            #[cfg(any(test, feature = "test"))]
            HummockEvent::FlushEvent(_) => "FlushEvent".to_owned(),
            HummockEvent::GetMinUncommittedObjectId { .. } => {
                "GetMinUncommittedObjectId".to_owned()
            }
        }
    }
}

impl std::fmt::Debug for HummockEvent {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("HummockEvent")
            .field("debug_string", &self.to_debug_string())
            .finish()
    }
}

pub type LocalInstanceId = u64;
pub const TEST_LOCAL_INSTANCE_ID: LocalInstanceId = 233;
pub type HummockReadVersionRef = Arc<RwLock<HummockReadVersion>>;
pub type ReadVersionMappingType = HashMap<TableId, HashMap<LocalInstanceId, HummockReadVersionRef>>;
pub type ReadOnlyReadVersionMapping = ReadOnlyRwLockRef<ReadVersionMappingType>;

pub struct ReadOnlyRwLockRef<T>(Arc<RwLock<T>>);

impl<T> Clone for ReadOnlyRwLockRef<T> {
    fn clone(&self) -> Self {
        Self(self.0.clone())
    }
}

impl<T> ReadOnlyRwLockRef<T> {
    pub fn new(inner: Arc<RwLock<T>>) -> Self {
        Self(inner)
    }

    pub fn read(&self) -> RwLockReadGuard<'_, T> {
        self.0.read()
    }
}

pub struct LocalInstanceGuard {
    pub table_id: TableId,
    pub instance_id: LocalInstanceId,
    // Only send destroy event when event_sender when is_some
    event_sender: Option<HummockEventSender>,
}

impl Drop for LocalInstanceGuard {
    fn drop(&mut self) {
        if let Some(sender) = self.event_sender.take() {
            // If sending fails, it means that event_handler and event_channel have been destroyed, no
            // need to handle failure
            sender
                .send(HummockEvent::DestroyReadVersion {
                    instance_id: self.instance_id,
                })
                .unwrap_or_else(|err| {
                    tracing::debug!(
                        error = %err.as_report(),
                        table_id = %self.table_id,
                        instance_id = self.instance_id,
                        "LocalInstanceGuard Drop SendError",
                    )
                })
        }
    }
}

```

## High-Level Overview

This file (`mod.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 237
- Total characters: 7408
- Identifiers found: 88

### Extracted Identifiers

The following 88 identifiers were extracted from this file:

- `AsReport`
- `AwaitSyncEpoch`
- `BufferMayFlush`
- `BufferWriteRequest`
- `Clear`
- `DestroyReadVersion`
- `FlushEvent`
- `GetMinUncommittedObjectId`
- `HashMap`
- `HashSet`
- `HummockEpoch`
- `HummockEvent`
- `HummockEventHandler`
- `HummockEventSender`
- `HummockRawObjectId`
- `HummockReadVersion`
- `HummockReadVersionRef`
- `HummockResult`
- `HummockVersion`
- `HummockVersionDelta`
- `HummockVersionUpdate`
- `ImmToUploader`
- `ImmutableMemtable`
- `InitEpoch`
- `LocalInstanceGuard`
- `LocalInstanceId`
- `LocalSealEpoch`
- `PinnedVersion`
- `ReadOnlyReadVersionMapping`
- `ReadOnlyRwLockRef`
- `ReadVersionMappingType`
- `RegisterReadVersion`
- `RisingWave`
- `RwLock`
- `RwLockReadGuard`
- `SealCurrentEpochOptions`
- `Self`
- `SendError`
- `SharedBufferBatch`
- `SharedBufferBatchId`
- `Some`
- `StartEpoch`
- `SyncEpoch`
- `SyncedData`
- `TableId`
- `VersionDeltas`
- `any`
- `as_report`
- `batch_id`
- `cfg`

_(... and 38 more)_

## Code Structure

### Functions/Methods (6 found)

- `to_debug_string()`
- `fmt()`
- `clone()`
- `new()`
- `read()`
- `drop()`

### Types/Classes (5 found)

- `BufferWriteRequest`
- `HummockVersionUpdate`
- `HummockEvent`
- `ReadOnlyRwLockRef`
- `LocalInstanceGuard`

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
