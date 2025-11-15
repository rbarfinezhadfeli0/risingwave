# Documentation: top_n.rs

## File Metadata
- **Path:** `src/stream/src/common/state_cache/top_n.rs`
- **Type:** .rs
- **Size:** 5672 characters, 194 lines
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

use risingwave_common::array::Op;
use risingwave_common_estimate_size::EstimateSize;
use risingwave_common_estimate_size::collections::EstimatedBTreeMap;

use super::{StateCache, StateCacheFiller};

/// An implementation of [`StateCache`] that keeps a limited number of entries in an ordered in-memory map.
#[derive(Clone, EstimateSize)]
pub struct TopNStateCache<K: Ord + EstimateSize, V: EstimateSize> {
    table_row_count: Option<usize>,
    cache: EstimatedBTreeMap<K, V>,
    capacity: usize,
    synced: bool,
}

impl<K: Ord + EstimateSize, V: EstimateSize> TopNStateCache<K, V> {
    pub fn new(capacity: usize) -> Self {
        Self {
            table_row_count: None,
            cache: Default::default(),
            capacity,
            synced: false,
        }
    }

    pub fn with_table_row_count(capacity: usize, table_row_count: usize) -> Self {
        Self {
            table_row_count: Some(table_row_count),
            cache: Default::default(),
            capacity,
            synced: false,
        }
    }

    pub fn set_table_row_count(&mut self, table_row_count: usize) {
        self.table_row_count = Some(table_row_count);
    }

    #[cfg(test)]
    pub fn get_table_row_count(&self) -> &Option<usize> {
        &self.table_row_count
    }

    fn row_count_matched(&self) -> bool {
        self.table_row_count
            .map(|n| n == self.cache.len())
            .unwrap_or(false)
    }

    /// Insert an entry with the assumption that the cache is SYNCED.
    fn insert_synced(&mut self, key: K, value: V) -> Option<V> {
        let old_v = if self.row_count_matched()
            || self.cache.is_empty()
            || &key <= self.cache.last_key().unwrap()
        {
            let old_v = self.cache.insert(key, value);
            // evict if capacity is reached
            while self.cache.len() > self.capacity {
                self.cache.pop_last();
            }
            old_v
        } else {
            None
        };
        // In other cases, we can't insert this key because we're not sure whether there're keys
        // less than it in the table. So we only update table row count.
        self.table_row_count = self.table_row_count.map(|n| n + 1);
        old_v
    }

    /// Delete an entry with the assumption that the cache is SYNCED.
    fn delete_synced(&mut self, key: &K) -> Option<V> {
        let old_val = self.cache.remove(key);
        self.table_row_count = self.table_row_count.map(|n| n - 1);
        if self.cache.is_empty() && !self.row_count_matched() {
            // The cache becomes empty, but there're still rows in the table, so mark it as not
            // synced.
            self.synced = false;
        }
        old_val
    }

    pub fn capacity(&self) -> usize {
        self.capacity
    }

    pub fn len(&self) -> usize {
        self.cache.len()
    }

    pub fn is_empty(&self) -> bool {
        self.cache.is_empty()
    }
}

impl<K: Ord + EstimateSize, V: EstimateSize> StateCache for TopNStateCache<K, V> {
    type Filler<'a>
        = &'a mut Self
    where
        Self: 'a;
    type Key = K;
    type Value = V;

    fn is_synced(&self) -> bool {
        self.synced
    }

    fn begin_syncing(&mut self) -> Self::Filler<'_> {
        self.synced = false;
        self.cache.clear();
        self
    }

    fn insert(&mut self, key: Self::Key, value: Self::Value) -> Option<Self::Value> {
        if self.synced {
            self.insert_synced(key, value)
        } else {
            None
        }
    }

    fn delete(&mut self, key: &Self::Key) -> Option<Self::Value> {
        if self.synced {
            self.delete_synced(key)
        } else {
            None
        }
    }

    fn apply_batch(&mut self, batch: impl IntoIterator<Item = (Op, Self::Key, Self::Value)>) {
        if self.synced {
            for (op, key, value) in batch {
                match op {
                    Op::Insert | Op::UpdateInsert => {
                        self.insert_synced(key, value);
                    }
                    Op::Delete | Op::UpdateDelete => {
                        self.delete_synced(&key);
                        if !self.synced {
                            break;
                        }
                    }
                }
            }
        }
    }

    fn clear(&mut self) {
        self.cache.clear();
        self.synced = false;
    }

    fn values(&self) -> impl Iterator<Item = &Self::Value> {
        assert!(self.synced);
        self.cache.values()
    }

    fn first_key_value(&self) -> Option<(&Self::Key, &Self::Value)> {
        assert!(self.synced);
        self.cache.first_key_value()
    }
}

impl<K: Ord + EstimateSize, V: EstimateSize> StateCacheFiller for &mut TopNStateCache<K, V> {
    type Key = K;
    type Value = V;

    fn capacity(&self) -> Option<usize> {
        Some(TopNStateCache::capacity(self))
    }

    fn insert_unchecked(&mut self, key: Self::Key, value: Self::Value) {
        self.cache.insert(key, value);
    }

    fn finish(self) {
        self.synced = true;
    }
}

```

## High-Level Overview

This file (`top_n.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 194
- Total characters: 5672
- Identifiers found: 47

### Extracted Identifiers

The following 47 identifiers were extracted from this file:

- `EstimateSize`
- `Filler`
- `IntoIterator`
- `Key`
- `RisingWave`
- `Some`
- `StateCache`
- `StateCacheFiller`
- `TopNStateCache`
- `UpdateDelete`
- `UpdateInsert`
- `Value`
- `apply_batch`
- `begin_syncing`
- `capacity`
- `cfg`
- `clear`
- `default`
- `delete`
- `delete_synced`
- `derive`
- `finish`
- `first_key_value`
- `for`
- `get_table_row_count`
- `insert`
- `insert_synced`
- `insert_unchecked`
- `is_empty`
- `is_synced`
- `last_key`
- `len`
- `map`
- `new`
- `old_v`
- `old_val`
- `pop_last`
- `remove`
- `risingwave_common`
- `risingwave_common_estimate_size`
- `row_count_matched`
- `set_table_row_count`
- `table_row_count`
- `unwrap`
- `unwrap_or`
- `values`
- `with_table_row_count`

## Code Structure

### Functions/Methods (21 found)

- `new()`
- `with_table_row_count()`
- `set_table_row_count()`
- `get_table_row_count()`
- `row_count_matched()`
- `insert_synced()`
- `delete_synced()`
- `capacity()`
- `len()`
- `is_empty()`
- `is_synced()`
- `begin_syncing()`
- `insert()`
- `delete()`
- `apply_batch()`
- `clear()`
- `values()`
- `first_key_value()`
- `capacity()`
- `insert_unchecked()`
- `finish()`

### Types/Classes (1 found)

- `TopNStateCache`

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
