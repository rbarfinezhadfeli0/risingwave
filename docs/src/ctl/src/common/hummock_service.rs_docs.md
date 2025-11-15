# Documentation: hummock_service.rs

## File Metadata
- **Path:** `src/ctl/src/common/hummock_service.rs`
- **Type:** .rs
- **Size:** 7540 characters, 207 lines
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

use std::env;
use std::sync::Arc;
use std::time::Duration;

use anyhow::{Result, anyhow, bail};
use foyer::{Engine, HybridCacheBuilder};
use risingwave_common::config::{MetricLevel, ObjectStoreConfig};
use risingwave_object_store::object::build_remote_object_store;
use risingwave_rpc_client::MetaClient;
use risingwave_storage::hummock::hummock_meta_client::MonitoredHummockMetaClient;
use risingwave_storage::hummock::{HummockStorage, SstableStore, SstableStoreConfig};
use risingwave_storage::monitor::{
    CompactorMetrics, HummockMetrics, HummockStateStoreMetrics, MonitoredStateStore,
    MonitoredStorageMetrics, ObjectStoreMetrics, global_hummock_state_store_metrics,
};
use risingwave_storage::opts::StorageOpts;
use risingwave_storage::{StateStore, StateStoreImpl};
use tokio::sync::oneshot::Sender;
use tokio::task::JoinHandle;

pub struct HummockServiceOpts {
    pub hummock_url: String,
    pub data_dir: Option<String>,

    use_new_object_prefix_strategy: bool,

    heartbeat_handle: Option<JoinHandle<()>>,
    heartbeat_shutdown_sender: Option<Sender<()>>,
}

#[derive(Clone)]
pub struct Metrics {
    pub hummock_metrics: Arc<HummockMetrics>,
    pub state_store_metrics: Arc<HummockStateStoreMetrics>,
    pub object_store_metrics: Arc<ObjectStoreMetrics>,
    pub storage_metrics: Arc<MonitoredStorageMetrics>,
    pub compactor_metrics: Arc<CompactorMetrics>,
}

impl HummockServiceOpts {
    /// Recover hummock service options from env variable
    ///
    /// Currently, we will read these variables for meta:
    ///
    /// * `RW_HUMMOCK_URL`: hummock store address
    pub fn from_env(
        data_dir: Option<String>,
        use_new_object_prefix_strategy: bool,
    ) -> Result<Self> {
        let hummock_url = match env::var("RW_HUMMOCK_URL") {
            Ok(url) => {
                if !url.starts_with("hummock+") {
                    return Err(anyhow!(
                        "only url starting with 'hummock+' is supported in risectl"
                    ));
                }
                tracing::info!("using Hummock URL from `RW_HUMMOCK_URL`: {}", url);
                url
            }
            Err(_) => {
                const MESSAGE: &str = "env variable `RW_HUMMOCK_URL` not found.
                    For `./risedev d` use cases, please do the following.
                    * start the cluster with shared storage:
                    - consider adding `use: minio` in the risedev config,
                    - or directly use `./risedev d for-ctl` to start the cluster.
                    * use `./risedev ctl` to use risectl.

                    For production use cases,
                    * please set `RW_HUMMOCK_URL` to the same address specified for the meta node.
                ";
                bail!(MESSAGE);
            }
        };

        Ok(Self {
            hummock_url,
            data_dir,
            heartbeat_handle: None,
            heartbeat_shutdown_sender: None,
            use_new_object_prefix_strategy,
        })
    }

    fn get_storage_opts(&self) -> StorageOpts {
        let mut opts = StorageOpts {
            share_buffer_compaction_worker_threads_number: 0,
            meta_cache_capacity_mb: 1,
            block_cache_capacity_mb: 1,
            meta_cache_shard_num: 1,
            block_cache_shard_num: 1,
            ..Default::default()
        };

        if let Some(dir) = &self.data_dir {
            opts.data_directory.clone_from(dir);
        }

        opts
    }

    pub async fn create_hummock_store_with_metrics(
        &mut self,
        meta_client: &MetaClient,
    ) -> Result<(MonitoredStateStore<HummockStorage>, Metrics)> {
        let (heartbeat_handle, heartbeat_shutdown_sender) =
            MetaClient::start_heartbeat_loop(meta_client.clone(), Duration::from_millis(1000));
        self.heartbeat_handle = Some(heartbeat_handle);
        self.heartbeat_shutdown_sender = Some(heartbeat_shutdown_sender);

        // FIXME: allow specify custom config
        let opts = self.get_storage_opts();

        tracing::info!("using StorageOpts: {:#?}", opts);

        let metrics = Metrics {
            hummock_metrics: Arc::new(HummockMetrics::unused()),
            state_store_metrics: Arc::new(HummockStateStoreMetrics::unused()),
            object_store_metrics: Arc::new(ObjectStoreMetrics::unused()),
            storage_metrics: Arc::new(MonitoredStorageMetrics::unused()),
            compactor_metrics: Arc::new(CompactorMetrics::unused()),
        };

        let state_store_impl = StateStoreImpl::new(
            &self.hummock_url,
            Arc::new(opts),
            Arc::new(MonitoredHummockMetaClient::new(
                meta_client.clone(),
                metrics.hummock_metrics.clone(),
            )),
            metrics.state_store_metrics.clone(),
            metrics.object_store_metrics.clone(),
            metrics.storage_metrics.clone(),
            metrics.compactor_metrics.clone(),
            None,
            self.use_new_object_prefix_strategy,
        )
        .await?;

        if let Some(hummock_state_store) = state_store_impl.as_hummock() {
            Ok((
                hummock_state_store
                    .clone()
                    .monitored(metrics.storage_metrics.clone()),
                metrics,
            ))
        } else {
            Err(anyhow!("only Hummock state store is supported in risectl"))
        }
    }

    pub async fn create_sstable_store(
        &self,
        use_new_object_prefix_strategy: bool,
    ) -> Result<Arc<SstableStore>> {
        let object_store = build_remote_object_store(
            self.hummock_url.strip_prefix("hummock+").unwrap(),
            Arc::new(ObjectStoreMetrics::unused()),
            "Hummock",
            Arc::new(ObjectStoreConfig::default()),
        )
        .await;

        let opts = self.get_storage_opts();

        let meta_cache = HybridCacheBuilder::new()
            .memory(opts.meta_cache_capacity_mb * (1 << 20))
            .with_shards(opts.meta_cache_shard_num)
            .storage(Engine::Large)
            .build()
            .await?;
        let block_cache = HybridCacheBuilder::new()
            .memory(opts.block_cache_capacity_mb * (1 << 20))
            .with_shards(opts.block_cache_shard_num)
            .storage(Engine::Large)
            .build()
            .await?;

        Ok(Arc::new(SstableStore::new(SstableStoreConfig {
            store: Arc::new(object_store),
            path: opts.data_directory,
            prefetch_buffer_capacity: opts.block_cache_capacity_mb * (1 << 20),
            max_prefetch_block_number: opts.max_prefetch_block_number,
            recent_filter: None,
            state_store_metrics: Arc::new(global_hummock_state_store_metrics(
                MetricLevel::Disabled,
            )),
            use_new_object_prefix_strategy,
            meta_cache,
            block_cache,
        })))
    }
}

```

## High-Level Overview

This file (`hummock_service.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 207
- Total characters: 7540
- Identifiers found: 78

### Extracted Identifiers

The following 78 identifiers were extracted from this file:

- `CompactorMetrics`
- `Err`
- `HummockMetrics`
- `HummockServiceOpts`
- `HummockStateStoreMetrics`
- `HummockStorage`
- `HybridCacheBuilder`
- `JoinHandle`
- `MetaClient`
- `MetricLevel`
- `Metrics`
- `MonitoredHummockMetaClient`
- `MonitoredStateStore`
- `MonitoredStorageMetrics`
- `ObjectStoreConfig`
- `ObjectStoreMetrics`
- `RisingWave`
- `Some`
- `SstableStore`
- `SstableStoreConfig`
- `StateStore`
- `StateStoreImpl`
- `StorageOpts`
- `as_hummock`
- `block_cache`
- `block_cache_capacity_mb`
- `block_cache_shard_num`
- `build`
- `build_remote_object_store`
- `clone`
- `clone_from`
- `compactor_metrics`
- `create_hummock_store_with_metrics`
- `create_sstable_store`
- `data_dir`
- `data_directory`
- `default`
- `derive`
- `from_env`
- `from_millis`
- `get_storage_opts`
- `global_hummock_state_store_metrics`
- `heartbeat_handle`
- `heartbeat_shutdown_sender`
- `hummock_meta_client`
- `hummock_metrics`
- `hummock_state_store`
- `hummock_url`
- `let`
- `max_prefetch_block_number`

_(... and 28 more)_

## Code Structure

### Functions/Methods (4 found)

- `from_env()`
- `get_storage_opts()`
- `create_hummock_store_with_metrics()`
- `create_sstable_store()`

### Types/Classes (2 found)

- `HummockServiceOpts`
- `Metrics`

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
