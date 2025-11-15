# Documentation: mock_notification_client.rs

## File Metadata
- **Path:** `src/storage/hummock_test/src/mock_notification_client.rs`
- **Type:** .rs
- **Size:** 3668 characters, 113 lines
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
use std::sync::Arc;

use risingwave_common::util::addr::HostAddr;
use risingwave_common_service::{Channel, NotificationClient, ObserverError};
use risingwave_meta::controller::cluster::ClusterControllerRef;
use risingwave_meta::hummock::{HummockManager, HummockManagerRef};
use risingwave_meta::manager::{MessageStatus, MetaSrvEnv, NotificationManagerRef, WorkerKey};
use risingwave_pb::backup_service::MetaBackupManifestId;
use risingwave_pb::hummock::WriteLimits;
use risingwave_pb::meta::{MetaSnapshot, SubscribeResponse, SubscribeType};
use tokio::sync::mpsc::UnboundedReceiver;

pub struct MockNotificationClient {
    addr: HostAddr,
    notification_manager: NotificationManagerRef,
    hummock_manager: HummockManagerRef,
}

impl MockNotificationClient {
    pub fn new(
        addr: HostAddr,
        notification_manager: NotificationManagerRef,
        hummock_manager: HummockManagerRef,
    ) -> Self {
        Self {
            addr,
            notification_manager,
            hummock_manager,
        }
    }
}

#[async_trait::async_trait]
impl NotificationClient for MockNotificationClient {
    type Channel = TestChannel<SubscribeResponse>;

    async fn subscribe(
        &self,
        subscribe_type: SubscribeType,
    ) -> Result<Self::Channel, ObserverError> {
        let (tx, rx) = tokio::sync::mpsc::unbounded_channel();

        let worker_key = WorkerKey(self.addr.to_protobuf());
        self.notification_manager
            .insert_sender(subscribe_type, worker_key.clone(), tx.clone())
            .await;

        let hummock_version = self.hummock_manager.get_current_version().await;
        let meta_snapshot = MetaSnapshot {
            hummock_version: Some(hummock_version.into()),
            version: Some(Default::default()),
            meta_backup_manifest_id: Some(MetaBackupManifestId { id: 0 }),
            hummock_write_limits: Some(WriteLimits {
                write_limits: HashMap::new(),
            }),
            ..Default::default()
        };

        self.notification_manager
            .notify_snapshot(worker_key, subscribe_type, meta_snapshot);

        Ok(TestChannel(rx))
    }
}

pub async fn get_notification_client_for_test(
    env: MetaSrvEnv,
    hummock_manager_ref: Arc<HummockManager>,
    cluster_controller_ref: ClusterControllerRef,
    worker_id: i32,
) -> MockNotificationClient {
    let worker_node = cluster_controller_ref
        .get_worker_by_id(worker_id)
        .await
        .unwrap()
        .unwrap();

    MockNotificationClient::new(
        worker_node.get_host().unwrap().into(),
        env.notification_manager_ref(),
        hummock_manager_ref,
    )
}

pub struct TestChannel<T>(UnboundedReceiver<Result<T, MessageStatus>>);

#[async_trait::async_trait]
impl<T: Send + 'static> Channel for TestChannel<T> {
    type Item = T;

    async fn message(&mut self) -> Result<Option<T>, MessageStatus> {
        match self.0.recv().await {
            None => Ok(None),
            Some(result) => result.map(|r| Some(r)),
        }
    }
}

```

## High-Level Overview

This file (`mock_notification_client.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 113
- Total characters: 3668
- Identifiers found: 61

### Extracted Identifiers

The following 61 identifiers were extracted from this file:

- `Channel`
- `ClusterControllerRef`
- `HashMap`
- `HostAddr`
- `HummockManager`
- `HummockManagerRef`
- `Item`
- `MessageStatus`
- `MetaBackupManifestId`
- `MetaSnapshot`
- `MetaSrvEnv`
- `MockNotificationClient`
- `NotificationClient`
- `NotificationManagerRef`
- `ObserverError`
- `RisingWave`
- `Some`
- `SubscribeResponse`
- `SubscribeType`
- `TestChannel`
- `UnboundedReceiver`
- `WorkerKey`
- `WriteLimits`
- `async_trait`
- `backup_service`
- `clone`
- `cluster_controller_ref`
- `default`
- `get_current_version`
- `get_host`
- `get_notification_client_for_test`
- `get_worker_by_id`
- `hummock_manager`
- `hummock_manager_ref`
- `hummock_version`
- `hummock_write_limits`
- `insert_sender`
- `into`
- `let`
- `map`
- `message`
- `meta_backup_manifest_id`
- `meta_snapshot`
- `new`
- `notification_manager`
- `notification_manager_ref`
- `notify_snapshot`
- `recv`
- `risingwave_common`
- `risingwave_common_service`

_(... and 11 more)_

## Code Structure

### Functions/Methods (4 found)

- `new()`
- `subscribe()`
- `get_notification_client_for_test()`
- `message()`

### Types/Classes (2 found)

- `MockNotificationClient`
- `TestChannel`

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
