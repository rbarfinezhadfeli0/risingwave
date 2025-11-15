# Documentation: source_backfill_state_table.rs

## File Metadata
- **Path:** `src/stream/src/executor/source/source_backfill_state_table.rs`
- **Type:** .rs
- **Size:** 6405 characters, 179 lines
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

use std::ops::Bound;

use futures::{StreamExt, pin_mut};
use risingwave_common::row;
use risingwave_common::row::{OwnedRow, Row};
use risingwave_common::types::{ScalarImpl, ScalarRef, ScalarRefImpl};
use risingwave_common::util::epoch::EpochPair;
use risingwave_connector::source::SplitId;
use risingwave_pb::catalog::PbTable;
use risingwave_storage::StateStore;

use super::source_backfill_executor::{BackfillStateWithProgress, BackfillStates};
use crate::common::table::state_table::StateTable;
use crate::executor::StreamExecutorResult;

pub struct BackfillStateTableHandler<S: StateStore> {
    state_store: StateTable<S>,
}

impl<S: StateStore> BackfillStateTableHandler<S> {
    /// See also [`super::SourceStateTableHandler::from_table_catalog`] for how the state table looks like.
    pub async fn from_table_catalog(table_catalog: &PbTable, store: S) -> Self {
        Self {
            state_store: StateTable::from_table_catalog(table_catalog, store, None).await,
        }
    }

    pub async fn init_epoch(&mut self, epoch: EpochPair) -> StreamExecutorResult<()> {
        self.state_store.init_epoch(epoch).await
    }

    fn string_to_scalar(rhs: impl Into<String>) -> ScalarImpl {
        ScalarImpl::Utf8(rhs.into().into_boxed_str())
    }

    pub(crate) async fn get(&self, key: &SplitId) -> StreamExecutorResult<Option<OwnedRow>> {
        self.state_store
            .get_row(row::once(Some(Self::string_to_scalar(key.as_ref()))))
            .await
    }

    /// XXX: we might get stale data for other actors' writes, but it's fine?
    pub async fn scan_may_stale(&self) -> StreamExecutorResult<Vec<BackfillStateWithProgress>> {
        let sub_range: &(Bound<OwnedRow>, Bound<OwnedRow>) = &(Bound::Unbounded, Bound::Unbounded);

        let state_table_iter = self
            .state_store
            .iter_with_prefix(None::<OwnedRow>, sub_range, Default::default())
            .await?;
        pin_mut!(state_table_iter);

        let mut ret = vec![];
        while let Some(item) = state_table_iter.next().await {
            let row = item?.into_owned_row();
            let state = match row.datum_at(1) {
                Some(ScalarRefImpl::Jsonb(jsonb_ref)) => {
                    BackfillStateWithProgress::restore_from_json(jsonb_ref.to_owned_scalar())?
                }
                _ => unreachable!(),
            };
            ret.push(state);
        }
        tracing::trace!("scan SourceBackfill state table: {:?}", ret);
        Ok(ret)
    }

    async fn set(
        &mut self,
        key: SplitId,
        state: BackfillStateWithProgress,
    ) -> StreamExecutorResult<()> {
        let row = [
            Some(Self::string_to_scalar(key.as_ref())),
            Some(ScalarImpl::Jsonb(state.encode_to_json())),
        ];
        match self.get(&key).await? {
            Some(prev_row) => {
                self.state_store.update(prev_row, row);
            }
            None => {
                self.state_store.insert(row);
            }
        }
        Ok(())
    }

    pub async fn delete(&mut self, key: &SplitId) -> StreamExecutorResult<()> {
        if let Some(prev_row) = self.get(key).await? {
            self.state_store.delete(prev_row);
        }

        Ok(())
    }

    pub async fn set_states(&mut self, states: BackfillStates) -> StreamExecutorResult<()> {
        for (split_id, state) in states {
            self.set(split_id, state).await?;
        }
        Ok(())
    }

    pub async fn trim_state(
        &mut self,
        to_trim: impl IntoIterator<Item = SplitId>,
    ) -> StreamExecutorResult<()> {
        for split_id in to_trim {
            tracing::info!("trimming source state for split {}", split_id);
            self.delete(&split_id).await?;
        }

        Ok(())
    }

    pub(super) fn state_store(&self) -> &StateTable<S> {
        &self.state_store
    }

    pub(super) async fn commit(&mut self, epoch: EpochPair) -> StreamExecutorResult<()> {
        self.state_store
            .commit_assert_no_update_vnode_bitmap(epoch)
            .await?;
        Ok(())
    }

    /// When calling `try_recover_from_state_store`, we may read the state written by other source parallelisms in
    /// the previous `epoch`. Therefore, we need to explicitly create a `BackfillStateTableCommittedReader` to do
    /// `try_recover_from_state_store`. Before returning the reader, we will do `try_wait_committed_epoch` to ensure
    /// that we are able to read all data committed in `epoch`.
    ///
    /// Note that, we need to ensure that the barrier of `epoch` must have been yielded before creating the committed reader,
    /// and otherwise the `try_wait_committed_epoch` will block the barrier of `epoch`, and cause deadlock.
    pub(super) async fn new_committed_reader(
        &self,
        epoch: EpochPair,
    ) -> StreamExecutorResult<BackfillStateTableCommittedReader<'_, S>> {
        self.state_store
            .try_wait_committed_epoch(epoch.prev)
            .await?;
        Ok(BackfillStateTableCommittedReader { handle: self })
    }
}

pub(super) struct BackfillStateTableCommittedReader<'a, S: StateStore> {
    handle: &'a BackfillStateTableHandler<S>,
}

impl<S: StateStore> BackfillStateTableCommittedReader<'_, S> {
    pub(super) async fn try_recover_from_state_store(
        &self,
        split_id: &SplitId,
    ) -> StreamExecutorResult<Option<BackfillStateWithProgress>> {
        Ok(self
            .handle
            .get(split_id)
            .await?
            .map(|row| match row.datum_at(1) {
                Some(ScalarRefImpl::Jsonb(jsonb_ref)) => {
                    BackfillStateWithProgress::restore_from_json(jsonb_ref.to_owned_scalar())
                }
                _ => unreachable!(),
            })
            .transpose()?)
    }
}

```

## High-Level Overview

This file (`source_backfill_state_table.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 179
- Total characters: 6405
- Identifiers found: 71

### Extracted Identifiers

The following 71 identifiers were extracted from this file:

- `BackfillStateTableCommittedReader`
- `BackfillStateTableHandler`
- `BackfillStateWithProgress`
- `BackfillStates`
- `EpochPair`
- `IntoIterator`
- `Jsonb`
- `OwnedRow`
- `PbTable`
- `RisingWave`
- `ScalarImpl`
- `ScalarRef`
- `ScalarRefImpl`
- `Some`
- `SourceBackfill`
- `SourceStateTableHandler`
- `SplitId`
- `StateStore`
- `StateTable`
- `StreamExecutorResult`
- `StreamExt`
- `Utf8`
- `as_ref`
- `commit`
- `commit_assert_no_update_vnode_bitmap`
- `datum_at`
- `default`
- `delete`
- `encode_to_json`
- `for`
- `from_table_catalog`
- `get`
- `get_row`
- `init_epoch`
- `insert`
- `into`
- `into_boxed_str`
- `into_owned_row`
- `iter_with_prefix`
- `jsonb_ref`
- `map`
- `new_committed_reader`
- `next`
- `once`
- `pin_mut`
- `prev_row`
- `pub`
- `push`
- `restore_from_json`
- `risingwave_common`

_(... and 21 more)_

## Code Structure

### Functions/Methods (13 found)

- `from_table_catalog()`
- `init_epoch()`
- `string_to_scalar()`
- `get()`
- `scan_may_stale()`
- `set()`
- `delete()`
- `set_states()`
- `trim_state()`
- `state_store()`
- `commit()`
- `new_committed_reader()`
- `try_recover_from_state_store()`

### Types/Classes (2 found)

- `BackfillStateTableHandler`
- `BackfillStateTableCommittedReader`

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
