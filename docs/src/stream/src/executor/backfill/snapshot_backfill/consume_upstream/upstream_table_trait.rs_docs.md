# Documentation: upstream_table_trait.rs

## File Metadata
- **Path:** `src/stream/src/executor/backfill/snapshot_backfill/consume_upstream/upstream_table_trait.rs`
- **Type:** .rs
- **Size:** 4423 characters, 132 lines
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

use std::future::Future;
use std::sync::Arc;

use anyhow::anyhow;
use futures::TryStreamExt;
use risingwave_common::bitmap::Bitmap;
use risingwave_common::hash::VirtualNode;
use risingwave_common::row::OwnedRow;
use risingwave_common::types::DataType;
use risingwave_common::util::row_serde::OrderedRowSerde;
use risingwave_hummock_sdk::HummockReadEpoch;
use risingwave_storage::StateStore;
use risingwave_storage::store::PrefetchOptions;
use risingwave_storage::table::ChangeLogRow;
use risingwave_storage::table::batch_table::BatchTable;

use crate::executor::StreamExecutorResult;
use crate::executor::prelude::Stream;

pub trait UpstreamTable: Send + Sync + 'static {
    type SnapshotStream: Stream<Item = StreamExecutorResult<OwnedRow>> + Send + 'static;
    type ChangeLogStream: Stream<Item = StreamExecutorResult<ChangeLogRow>> + Send + 'static;

    fn pk_serde(&self) -> OrderedRowSerde;
    fn output_data_types(&self) -> Vec<DataType>;
    fn pk_in_output_indices(&self) -> Vec<usize>;
    fn next_epoch(&self, epoch: u64)
    -> impl Future<Output = StreamExecutorResult<u64>> + Send + '_;
    fn snapshot_stream(
        &self,
        vnode: VirtualNode,
        epoch: u64,
        start_pk: Option<OwnedRow>,
    ) -> impl Future<Output = StreamExecutorResult<Self::SnapshotStream>> + Send + '_;
    fn change_log_stream(
        &self,
        vnode: VirtualNode,
        epoch: u64,
        start_pk: Option<OwnedRow>,
    ) -> impl Future<Output = StreamExecutorResult<Self::ChangeLogStream>> + Send + '_;

    fn check_initial_vnode_bitmap(&self, vnodes: &Bitmap) -> StreamExecutorResult<()>;
    fn update_vnode_bitmap(&mut self, new_vnodes: Arc<Bitmap>);
}

impl<S: StateStore> UpstreamTable for BatchTable<S> {
    type ChangeLogStream = impl Stream<Item = StreamExecutorResult<ChangeLogRow>>;
    type SnapshotStream = impl Stream<Item = StreamExecutorResult<OwnedRow>>;

    fn pk_serde(&self) -> OrderedRowSerde {
        self.pk_serializer().clone()
    }

    fn output_data_types(&self) -> Vec<DataType> {
        self.schema().data_types()
    }

    fn pk_in_output_indices(&self) -> Vec<usize> {
        self.pk_in_output_indices().expect("should exist")
    }

    async fn next_epoch(&self, epoch: u64) -> StreamExecutorResult<u64> {
        self.next_epoch(epoch).await.map_err(Into::into)
    }

    async fn snapshot_stream(
        &self,
        vnode: VirtualNode,
        epoch: u64,
        start_pk: Option<OwnedRow>,
    ) -> StreamExecutorResult<Self::SnapshotStream> {
        let stream = self
            .batch_iter_vnode(
                HummockReadEpoch::Committed(epoch),
                start_pk.as_ref(),
                vnode,
                PrefetchOptions::prefetch_for_large_range_scan(),
            )
            .await?;
        Ok(stream.map_err(Into::into))
    }

    async fn change_log_stream(
        &self,
        vnode: VirtualNode,
        epoch: u64,
        start_pk: Option<OwnedRow>,
    ) -> StreamExecutorResult<Self::ChangeLogStream> {
        let stream = self
            .batch_iter_vnode_log(
                epoch,
                HummockReadEpoch::Committed(epoch),
                start_pk.as_ref(),
                vnode,
            )
            .await?;
        Ok(stream.map_err(Into::into))
    }

    fn check_initial_vnode_bitmap(&self, vnodes: &Bitmap) -> StreamExecutorResult<()> {
        let expected_vnodes = &**self.vnodes();
        if expected_vnodes != vnodes {
            Err(anyhow!(
                "mismatch initial vnode bitmap: {:?}, expect: {:?}",
                vnodes,
                self.vnodes()
            )
            .into())
        } else {
            Ok(())
        }
    }

    fn update_vnode_bitmap(&mut self, new_vnodes: Arc<Bitmap>) {
        let _ = self.update_vnode_bitmap(new_vnodes);
    }
}

```

## High-Level Overview

This file (`upstream_table_trait.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 132
- Total characters: 4423
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `BatchTable`
- `ChangeLogRow`
- `ChangeLogStream`
- `Committed`
- `DataType`
- `Err`
- `HummockReadEpoch`
- `OrderedRowSerde`
- `OwnedRow`
- `PrefetchOptions`
- `RisingWave`
- `SnapshotStream`
- `StateStore`
- `StreamExecutorResult`
- `TryStreamExt`
- `UpstreamTable`
- `VirtualNode`
- `as_ref`
- `batch_iter_vnode`
- `batch_iter_vnode_log`
- `batch_table`
- `change_log_stream`
- `check_initial_vnode_bitmap`
- `clone`
- `data_types`
- `expect`
- `expected_vnodes`
- `into`
- `map_err`
- `new_vnodes`
- `next_epoch`
- `output_data_types`
- `pk_in_output_indices`
- `pk_serde`
- `pk_serializer`
- `prefetch_for_large_range_scan`
- `risingwave_common`
- `risingwave_hummock_sdk`
- `risingwave_storage`
- `row_serde`
- `schema`
- `snapshot_stream`
- `start_pk`
- `update_vnode_bitmap`
- `vnodes`

## Code Structure

### Functions/Methods (16 found)

- `pk_serde()`
- `output_data_types()`
- `pk_in_output_indices()`
- `next_epoch()`
- `snapshot_stream()`
- `change_log_stream()`
- `check_initial_vnode_bitmap()`
- `update_vnode_bitmap()`
- `pk_serde()`
- `output_data_types()`
- `pk_in_output_indices()`
- `next_epoch()`
- `snapshot_stream()`
- `change_log_stream()`
- `check_initial_vnode_bitmap()`
- `update_vnode_bitmap()`

### Types/Classes (1 found)

- `UpstreamTable`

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
