# Documentation: validator.rs

## File Metadata
- **Path:** `src/storage/src/hummock/validator.rs`
- **Type:** .rs
- **Size:** 4967 characters, 130 lines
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

use std::borrow::BorrowMut;
use std::cmp;
use std::collections::HashMap;
use std::sync::Arc;

use risingwave_hummock_sdk::compact_task::ValidationTask;
use risingwave_hummock_sdk::key::FullKey;

use crate::hummock::iterator::HummockIterator;
use crate::hummock::sstable::SstableIteratorReadOptions;
use crate::hummock::sstable_store::SstableStoreRef;
use crate::hummock::{CachePolicy, SstableIterator};
use crate::monitor::StoreLocalStatistic;

/// Validate SSTs in terms of Ordered, Locally unique and Globally unique.
///
/// See `src/storage/src/hummock/state_store.rs`
pub async fn validate_ssts(task: ValidationTask, sstable_store: SstableStoreRef) {
    let mut visited_keys = HashMap::new();
    let mut unused = StoreLocalStatistic::default();
    for sstable_info in task.sst_infos {
        let mut key_counts = 0;
        let worker_id = *task
            .sst_id_to_worker_id
            .get(&sstable_info.object_id)
            .expect("valid worker_id");
        tracing::debug!(
            "Validating SST sst_id {} object_id {} from worker {}",
            sstable_info.sst_id,
            sstable_info.object_id,
            worker_id,
        );
        let holder = match sstable_store
            .sstable(&sstable_info, unused.borrow_mut())
            .await
        {
            Ok(holder) => holder,
            Err(_err) => {
                // One reasonable cause is the SST has been vacuumed.
                tracing::info!(
                    "Skip sanity check for SST sst_id {} object_id {} .",
                    sstable_info.sst_id,
                    sstable_info.object_id,
                );
                continue;
            }
        };

        // TODO: to use `prefetch: false` after `prefetch` be supported by
        // SstableIteratorReadOptions
        let mut iter = SstableIterator::new(
            holder,
            sstable_store.clone(),
            Arc::new(SstableIteratorReadOptions {
                cache_policy: CachePolicy::NotFill,
                must_iterated_end_user_key: None,
                max_preload_retry_times: 0,
                prefetch_for_large_query: false,
            }),
            &sstable_info,
        );
        let mut previous_key: Option<FullKey<Vec<u8>>> = None;
        if let Err(_err) = iter.rewind().await {
            tracing::info!(
                "Skip sanity check for SST sst_id {} object_id {}.",
                sstable_info.sst_id,
                sstable_info.object_id
            );
        }
        while iter.is_valid() {
            key_counts += 1;
            let current_key = iter.key().to_vec();
            // Locally unique and Globally unique
            if let Some((duplicate_sst_object_id, duplicate_worker_id)) =
                visited_keys.get(&current_key).cloned()
            {
                panic!(
                    "SST sanity check failed: Duplicate key {:x?} in SST object {} from worker {} and SST object {} from worker {}",
                    current_key,
                    sstable_info.object_id,
                    worker_id,
                    duplicate_sst_object_id,
                    duplicate_worker_id
                )
            }
            visited_keys.insert(current_key.to_owned(), (sstable_info.object_id, worker_id));
            // Ordered and Locally unique
            if let Some(previous_key) = previous_key.take() {
                let cmp = previous_key.cmp(&current_key);
                if cmp != cmp::Ordering::Less {
                    panic!(
                        "SST sanity check failed: For SST sst_id {} object_id {}, expect {:x?} < {:x?}, got {:#?}",
                        sstable_info.sst_id, sstable_info.object_id, previous_key, current_key, cmp
                    )
                }
            }
            previous_key = Some(current_key);
            if let Err(_err) = iter.next().await {
                tracing::info!(
                    "Skip remaining sanity check for SST {}",
                    sstable_info.object_id
                );
                break;
            }
        }
        tracing::debug!(
            "Validated {} keys for SST sst_id {} object_id {}",
            key_counts,
            sstable_info.sst_id,
            sstable_info.object_id
        );
        iter.collect_local_statistic(&mut unused);
        unused.ignore();
    }
}

```

## High-Level Overview

This file (`validator.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 130
- Total characters: 4967
- Identifiers found: 54

### Extracted Identifiers

The following 54 identifiers were extracted from this file:

- `BorrowMut`
- `CachePolicy`
- `Err`
- `FullKey`
- `HashMap`
- `HummockIterator`
- `NotFill`
- `RisingWave`
- `Some`
- `SstableIterator`
- `SstableIteratorReadOptions`
- `SstableStoreRef`
- `StoreLocalStatistic`
- `ValidationTask`
- `borrow_mut`
- `cache_policy`
- `clone`
- `cloned`
- `cmp`
- `collect_local_statistic`
- `compact_task`
- `current_key`
- `default`
- `duplicate_sst_object_id`
- `duplicate_worker_id`
- `expect`
- `get`
- `ignore`
- `insert`
- `is_valid`
- `key`
- `key_counts`
- `max_preload_retry_times`
- `must_iterated_end_user_key`
- `new`
- `next`
- `object_id`
- `prefetch_for_large_query`
- `previous_key`
- `rewind`
- `risingwave_hummock_sdk`
- `sst_id`
- `sst_id_to_worker_id`
- `sst_infos`
- `sstable`
- `sstable_info`
- `sstable_store`
- `state_store`
- `take`
- `to_owned`

_(... and 4 more)_

## Code Structure

### Functions/Methods (1 found)

- `validate_ssts()`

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
