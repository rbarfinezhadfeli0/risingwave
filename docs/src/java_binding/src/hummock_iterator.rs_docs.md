# Documentation: hummock_iterator.rs

## File Metadata
- **Path:** `src/java_binding/src/hummock_iterator.rs`
- **Type:** .rs
- **Size:** 7241 characters, 193 lines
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

use anyhow::anyhow;
use bytes::Bytes;
use foyer::{Engine, HybridCacheBuilder};
use futures::{TryFutureExt, TryStreamExt};
use risingwave_common::catalog::ColumnDesc;
use risingwave_common::config::{MetricLevel, ObjectStoreConfig};
use risingwave_common::hash::VirtualNode;
use risingwave_common::row::OwnedRow;
use risingwave_common::util::value_encoding::column_aware_row_encoding::ColumnAwareSerde;
use risingwave_common::util::value_encoding::{BasicSerde, EitherSerde, ValueRowDeserializer};
use risingwave_hummock_sdk::key::{TableKeyRange, prefixed_range_with_vnode};
use risingwave_hummock_sdk::version::HummockVersion;
use risingwave_jni_core::HummockJavaBindingIterator;
use risingwave_object_store::object::build_remote_object_store;
use risingwave_object_store::object::object_metrics::ObjectStoreMetrics;
use risingwave_pb::java_binding::key_range::Bound;
use risingwave_pb::java_binding::{KeyRange, ReadPlan};
use risingwave_storage::error::{StorageError, StorageResult};
use risingwave_storage::hummock::local_version::pinned_version::PinnedVersion;
use risingwave_storage::hummock::store::HummockStorageIterator;
use risingwave_storage::hummock::store::version::HummockVersionReader;
use risingwave_storage::hummock::{
    CachePolicy, HummockError, SstableStore, SstableStoreConfig, get_committed_read_version_tuple,
};
use risingwave_storage::monitor::{HummockStateStoreMetrics, global_hummock_state_store_metrics};
use risingwave_storage::row_serde::value_serde::ValueRowSerdeNew;
use risingwave_storage::store::{ReadOptions, StateStoreIterExt};
use rw_futures_util::select_all;
use tokio::sync::mpsc::unbounded_channel;

type SingleIterStream = HummockJavaBindingIterator;

fn select_all_vnode_stream(streams: Vec<SingleIterStream>) -> HummockJavaBindingIterator {
    Box::pin(select_all(streams))
}

fn to_deserialized_stream(
    iter: HummockStorageIterator,
    row_serde: EitherSerde,
) -> SingleIterStream {
    Box::pin(
        iter.into_stream(move |(key, value)| {
            Ok((
                Bytes::copy_from_slice(key.user_key.table_key.0),
                row_serde.deserialize(value).map(OwnedRow::new)?,
            ))
        })
        .map_err(|e| anyhow!(e)),
    )
}

pub(crate) async fn new_hummock_java_binding_iter(
    read_plan: ReadPlan,
) -> StorageResult<HummockJavaBindingIterator> {
    {
        // Note(bugen): should we forward the implementation to the `StorageTable`?
        let object_store = Arc::new(
            build_remote_object_store(
                &read_plan.object_store_url,
                Arc::new(ObjectStoreMetrics::unused()),
                "Hummock",
                Arc::new(ObjectStoreConfig::default()),
            )
            .await,
        );

        let meta_cache = HybridCacheBuilder::new()
            .memory(1 << 10)
            .with_shards(2)
            .storage(Engine::Large)
            .build()
            .map_err(HummockError::foyer_error)
            .map_err(StorageError::from)
            .await?;
        let block_cache = HybridCacheBuilder::new()
            .memory(1 << 10)
            .with_shards(2)
            .storage(Engine::Large)
            .build()
            .map_err(HummockError::foyer_error)
            .map_err(StorageError::from)
            .await?;

        let sstable_store = Arc::new(SstableStore::new(SstableStoreConfig {
            store: object_store,
            path: read_plan.data_dir,
            prefetch_buffer_capacity: 1 << 10,
            max_prefetch_block_number: 16,
            recent_filter: None,
            state_store_metrics: Arc::new(global_hummock_state_store_metrics(
                MetricLevel::Disabled,
            )),
            use_new_object_prefix_strategy: read_plan.use_new_object_prefix_strategy,
            meta_cache,
            block_cache,
        }));
        let reader = HummockVersionReader::new(
            sstable_store,
            Arc::new(HummockStateStoreMetrics::unused()),
            0,
        );

        let table = read_plan.table_catalog.unwrap();
        let versioned = table.version.is_some();
        let table_columns = table
            .columns
            .into_iter()
            .map(|c| ColumnDesc::from(c.column_desc.unwrap()));

        // Decide which serializer to use based on whether the table is versioned or not.
        let row_serde: EitherSerde = if versioned {
            ColumnAwareSerde::new(
                Arc::from_iter(0..table_columns.len()),
                Arc::from_iter(table_columns),
            )
            .into()
        } else {
            BasicSerde::new(
                Arc::from_iter(0..table_columns.len()),
                Arc::from_iter(table_columns),
            )
            .into()
        };

        let mut streams = Vec::with_capacity(read_plan.vnode_ids.len());
        let key_range = read_plan.key_range.unwrap();
        let pin_version = PinnedVersion::new(
            HummockVersion::from_rpc_protobuf(&read_plan.version.unwrap()),
            unbounded_channel().0,
        );
        let table_id = read_plan.table_id.into();

        for vnode in read_plan.vnode_ids {
            let vnode = VirtualNode::from_index(vnode as usize);
            let key_range = table_key_range_from_prost(vnode, key_range.clone());
            let (key_range, read_version_tuple) = get_committed_read_version_tuple(
                pin_version.clone(),
                table_id,
                key_range,
                read_plan.epoch,
            );
            let iter = reader
                .iter(
                    key_range,
                    read_plan.epoch,
                    table_id,
                    ReadOptions {
                        cache_policy: CachePolicy::NotFill,
                        ..Default::default()
                    },
                    read_version_tuple,
                )
                .await?;
            streams.push(to_deserialized_stream(iter, row_serde.clone()));
        }

        let stream = select_all_vnode_stream(streams);

        Ok(stream)
    }
}

fn table_key_range_from_prost(vnode: VirtualNode, r: KeyRange) -> TableKeyRange {
    let map_bound = |b, v| match b {
        Bound::Unbounded => std::ops::Bound::Unbounded,
        Bound::Included => std::ops::Bound::Included(v),
        Bound::Excluded => std::ops::Bound::Excluded(v),
        _ => unreachable!(),
    };
    let left_bound = r.left_bound();
    let right_bound = r.right_bound();
    let left = map_bound(left_bound, r.left);
    let right = map_bound(right_bound, r.right);

    prefixed_range_with_vnode((left, right), vnode)
}

```

## High-Level Overview

This file (`hummock_iterator.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 193
- Total characters: 7241
- Identifiers found: 118

### Extracted Identifiers

The following 118 identifiers were extracted from this file:

- `BasicSerde`
- `CachePolicy`
- `ColumnAwareSerde`
- `ColumnDesc`
- `EitherSerde`
- `Excluded`
- `HummockError`
- `HummockJavaBindingIterator`
- `HummockStateStoreMetrics`
- `HummockStorageIterator`
- `HummockVersion`
- `HummockVersionReader`
- `HybridCacheBuilder`
- `Included`
- `KeyRange`
- `MetricLevel`
- `NotFill`
- `Note`
- `ObjectStoreConfig`
- `ObjectStoreMetrics`
- `OwnedRow`
- `PinnedVersion`
- `ReadOptions`
- `ReadPlan`
- `RisingWave`
- `SingleIterStream`
- `SstableStore`
- `SstableStoreConfig`
- `StateStoreIterExt`
- `StorageError`
- `StorageResult`
- `StorageTable`
- `TableKeyRange`
- `TryFutureExt`
- `TryStreamExt`
- `ValueRowDeserializer`
- `ValueRowSerdeNew`
- `VirtualNode`
- `block_cache`
- `build`
- `build_remote_object_store`
- `cache_policy`
- `clone`
- `column_aware_row_encoding`
- `column_desc`
- `copy_from_slice`
- `data_dir`
- `default`
- `deserialize`
- `foyer_error`

_(... and 68 more)_

## Code Structure

### Functions/Methods (4 found)

- `select_all_vnode_stream()`
- `to_deserialized_stream()`
- `new_hummock_java_binding_iter()`
- `table_key_range_from_prost()`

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
