# Documentation: utils.rs

## File Metadata
- **Path:** `src/meta/src/backup_restore/utils.rs`
- **Type:** .rs
- **Size:** 3076 characters, 77 lines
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

use risingwave_backup::error::{BackupError, BackupResult};
use risingwave_backup::storage::{MetaSnapshotStorageRef, ObjectStoreMetaSnapshotStorage};
use risingwave_common::config::{MetaBackend, MetaStoreConfig, ObjectStoreConfig};
use risingwave_object_store::object::build_remote_object_store;
use risingwave_object_store::object::object_metrics::ObjectStoreMetrics;

use crate::MetaStoreBackend;
use crate::backup_restore::RestoreOpts;
use crate::controller::SqlMetaStore;

// Code is copied from src/meta/src/rpc/server.rs. TODO #6482: extract method.
pub async fn get_meta_store(opts: RestoreOpts) -> BackupResult<SqlMetaStore> {
    let meta_store_backend = match opts.meta_store_type {
        MetaBackend::Mem => MetaStoreBackend::Mem,
        MetaBackend::Sql => MetaStoreBackend::Sql {
            endpoint: opts.sql_endpoint,
            config: MetaStoreConfig::default(),
        },
        MetaBackend::Sqlite => MetaStoreBackend::Sql {
            endpoint: format!("sqlite://{}?mode=rwc", opts.sql_endpoint),
            config: MetaStoreConfig::default(),
        },
        MetaBackend::Postgres => MetaStoreBackend::Sql {
            endpoint: format!(
                "postgres://{}:{}@{}/{}",
                opts.sql_username, opts.sql_password, opts.sql_endpoint, opts.sql_database
            ),
            config: MetaStoreConfig::default(),
        },
        MetaBackend::Mysql => MetaStoreBackend::Sql {
            endpoint: format!(
                "mysql://{}:{}@{}/{}",
                opts.sql_username, opts.sql_password, opts.sql_endpoint, opts.sql_database
            ),
            config: MetaStoreConfig::default(),
        },
    };

    SqlMetaStore::connect(meta_store_backend)
        .await
        .map_err(|e| BackupError::MetaStorage(e.into()))
}

pub async fn get_backup_store(opts: RestoreOpts) -> BackupResult<MetaSnapshotStorageRef> {
    let mut config = ObjectStoreConfig::default();
    config.retry.read_attempt_timeout_ms = opts.read_attempt_timeout_ms;
    config.retry.read_retry_attempts = opts.read_retry_attempts as usize;

    let object_store = build_remote_object_store(
        &opts.backup_storage_url,
        Arc::new(ObjectStoreMetrics::unused()),
        "Meta Backup",
        Arc::new(config),
    )
    .await;
    let backup_store =
        ObjectStoreMetaSnapshotStorage::new(&opts.backup_storage_directory, Arc::new(object_store))
            .await?;
    Ok(Arc::new(backup_store))
}

```

## High-Level Overview

This file (`utils.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 77
- Total characters: 3076
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `BackupError`
- `BackupResult`
- `MetaBackend`
- `MetaSnapshotStorageRef`
- `MetaStorage`
- `MetaStoreBackend`
- `MetaStoreConfig`
- `ObjectStoreConfig`
- `ObjectStoreMetaSnapshotStorage`
- `ObjectStoreMetrics`
- `RestoreOpts`
- `RisingWave`
- `SqlMetaStore`
- `backup_restore`
- `backup_storage_directory`
- `backup_storage_url`
- `backup_store`
- `build_remote_object_store`
- `connect`
- `default`
- `get_backup_store`
- `get_meta_store`
- `into`
- `map_err`
- `meta_store_backend`
- `meta_store_type`
- `new`
- `object_metrics`
- `object_store`
- `read_attempt_timeout_ms`
- `read_retry_attempts`
- `risingwave_backup`
- `risingwave_common`
- `risingwave_object_store`
- `sql_database`
- `sql_endpoint`
- `sql_password`
- `sql_username`
- `unused`

## Code Structure

### Functions/Methods (2 found)

- `get_meta_store()`
- `get_backup_store()`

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
