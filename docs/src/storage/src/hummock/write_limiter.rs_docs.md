# Documentation: write_limiter.rs

## File Metadata
- **Path:** `src/storage/src/hummock/write_limiter.rs`
- **Type:** .rs
- **Size:** 3424 characters, 105 lines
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

use arc_swap::ArcSwap;
use risingwave_common::catalog::TableId;
use risingwave_hummock_sdk::CompactionGroupId;
use risingwave_pb::hummock::write_limits::WriteLimit;

pub type WriteLimiterRef = Arc<WriteLimiter>;

#[derive(Default)]
pub struct WriteLimiter {
    limits: ArcSwap<(
        HashMap<CompactionGroupId, WriteLimit>,
        HashMap<TableId, CompactionGroupId>,
    )>,
    notify: tokio::sync::Notify,
}

impl WriteLimiter {
    pub fn unused() -> Arc<Self> {
        Arc::new(WriteLimiter::default())
    }

    pub fn update_write_limits(&self, limits: HashMap<CompactionGroupId, WriteLimit>) {
        let mut index: HashMap<TableId, CompactionGroupId> = HashMap::new();
        for (group_id, limit) in &limits {
            for table_id in &limit.table_ids {
                index.insert(table_id.into(), *group_id);
            }
        }
        self.limits.store(Arc::new((limits, index)));
        self.notify.notify_waiters();
    }

    /// Returns the reason if write for `table_id` is blocked.
    fn try_find(&self, table_id: &TableId) -> Option<String> {
        let limits = self.limits.load();
        let group_id = match limits.1.get(table_id) {
            None => {
                return None;
            }
            Some(group_id) => *group_id,
        };
        let reason = limits
            .0
            .get(&group_id)
            .as_ref()
            .expect("table to group index should be accurate")
            .reason
            .clone();
        Some(reason)
    }

    /// Waits until write is permitted for `table_id`.
    pub async fn wait_permission(&self, table_id: TableId) {
        // Fast path.
        if self.try_find(&table_id).is_none() {
            return;
        }
        let mut first_block_msg = true;
        // Slow path.
        loop {
            let notified = self.notify.notified();
            match self.try_find(&table_id) {
                Some(reason) => {
                    if first_block_msg {
                        first_block_msg = false;
                        tracing::debug!(
                            "write to table {} is blocked: {}",
                            table_id.table_id,
                            reason,
                        );
                    } else {
                        tracing::debug!(
                            "write limiter is updated, but write to table {} is still blocked: {}",
                            table_id.table_id,
                            reason,
                        );
                    }
                }
                None => {
                    break;
                }
            }
            notified.await;
        }
        tracing::debug!("write to table {} is unblocked", table_id.table_id,);
    }
}

```

## High-Level Overview

This file (`write_limiter.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 105
- Total characters: 3424
- Identifiers found: 37

### Extracted Identifiers

The following 37 identifiers were extracted from this file:

- `ArcSwap`
- `CompactionGroupId`
- `HashMap`
- `RisingWave`
- `Some`
- `TableId`
- `WriteLimit`
- `WriteLimiter`
- `WriteLimiterRef`
- `arc_swap`
- `as_ref`
- `clone`
- `default`
- `derive`
- `expect`
- `first_block_msg`
- `for`
- `get`
- `group_id`
- `insert`
- `into`
- `is_none`
- `load`
- `new`
- `notified`
- `notify_waiters`
- `risingwave_common`
- `risingwave_hummock_sdk`
- `risingwave_pb`
- `store`
- `table_id`
- `table_ids`
- `try_find`
- `unused`
- `update_write_limits`
- `wait_permission`
- `write_limits`

## Code Structure

### Functions/Methods (4 found)

- `unused()`
- `update_write_limits()`
- `try_find()`
- `wait_permission()`

### Types/Classes (1 found)

- `WriteLimiter`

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
