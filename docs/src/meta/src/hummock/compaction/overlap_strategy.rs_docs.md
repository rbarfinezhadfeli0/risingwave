# Documentation: overlap_strategy.rs

## File Metadata
- **Path:** `src/meta/src/hummock/compaction/overlap_strategy.rs`
- **Type:** .rs
- **Size:** 5103 characters, 153 lines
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

use std::cmp;
use std::fmt::Debug;
use std::ops::Range;

use itertools::Itertools;
use risingwave_hummock_sdk::KeyComparator;
use risingwave_hummock_sdk::key_range::{KeyRange, KeyRangeCommon};
use risingwave_hummock_sdk::sstable_info::SstableInfo;

pub trait OverlapInfo: Debug {
    fn check_overlap(&self, a: &SstableInfo) -> bool;
    fn check_multiple_overlap(&self, others: &[SstableInfo]) -> Range<usize>;
    fn check_multiple_include(&self, others: &[SstableInfo]) -> Range<usize>;
    fn update(&mut self, range: &KeyRange);
}

pub trait OverlapStrategy: Send + Sync {
    fn check_overlap(&self, a: &SstableInfo, b: &SstableInfo) -> bool;
    fn check_base_level_overlap(
        &self,
        tables: &[SstableInfo],
        others: &[SstableInfo],
    ) -> Vec<SstableInfo> {
        let mut info = self.create_overlap_info();
        for table in tables {
            info.update(&table.key_range);
        }
        let range = info.check_multiple_overlap(others);
        if range.is_empty() {
            vec![]
        } else {
            others[range].to_vec()
        }
    }
    fn check_overlap_with_range(
        &self,
        range: &KeyRange,
        others: &[SstableInfo],
    ) -> Vec<SstableInfo> {
        if others.is_empty() {
            return vec![];
        }
        let mut info = self.create_overlap_info();
        info.update(range);
        others
            .iter()
            .filter(|table| info.check_overlap(table))
            .cloned()
            .collect_vec()
    }

    fn create_overlap_info(&self) -> Box<dyn OverlapInfo>;
}

#[derive(Default, Debug)]
pub struct RangeOverlapInfo {
    target_range: Option<KeyRange>,
}

impl OverlapInfo for RangeOverlapInfo {
    fn check_overlap(&self, a: &SstableInfo) -> bool {
        match self.target_range.as_ref() {
            Some(range) => check_table_overlap(range, a),
            None => false,
        }
    }

    fn check_multiple_overlap(&self, others: &[SstableInfo]) -> Range<usize> {
        match self.target_range.as_ref() {
            Some(key_range) => {
                let overlap_begin = others.partition_point(|table_status| {
                    table_status.key_range.compare_right_with(&key_range.left)
                        == cmp::Ordering::Less
                });
                if overlap_begin >= others.len() {
                    return overlap_begin..overlap_begin;
                }
                let overlap_end = others.partition_point(|table_status| {
                    key_range.compare_right_with(&table_status.key_range.left)
                        != cmp::Ordering::Less
                });
                overlap_begin..overlap_end
            }
            None => others.len()..others.len(),
        }
    }

    fn check_multiple_include(&self, others: &[SstableInfo]) -> Range<usize> {
        match self.target_range.as_ref() {
            Some(key_range) => {
                let overlap_begin = others.partition_point(|table_status| {
                    KeyComparator::compare_encoded_full_key(
                        &table_status.key_range.left,
                        &key_range.left,
                    ) == cmp::Ordering::Less
                });
                if overlap_begin >= others.len() {
                    return overlap_begin..overlap_begin;
                }
                let mut overlap_end = overlap_begin;
                for table in &others[overlap_begin..] {
                    if key_range.compare_right_with(&table.key_range.right) == cmp::Ordering::Less {
                        break;
                    }
                    overlap_end += 1;
                }
                overlap_begin..overlap_end
            }
            None => others.len()..others.len(),
        }
    }

    fn update(&mut self, range: &KeyRange) {
        let other = range;
        if let Some(range) = self.target_range.as_mut() {
            range.full_key_extend(other);
            return;
        }
        self.target_range = Some(other.clone());
    }
}

#[derive(Default)]
pub struct RangeOverlapStrategy {}

impl OverlapStrategy for RangeOverlapStrategy {
    fn check_overlap(&self, a: &SstableInfo, b: &SstableInfo) -> bool {
        check_table_overlap(&a.key_range, b)
    }

    fn create_overlap_info(&self) -> Box<dyn OverlapInfo> {
        Box::<RangeOverlapInfo>::default()
    }
}

fn check_table_overlap(key_range: &KeyRange, table: &SstableInfo) -> bool {
    key_range.sstable_overlap(&table.key_range)
}

```

## High-Level Overview

This file (`overlap_strategy.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 153
- Total characters: 5103
- Identifiers found: 42

### Extracted Identifiers

The following 42 identifiers were extracted from this file:

- `KeyComparator`
- `KeyRange`
- `KeyRangeCommon`
- `OverlapInfo`
- `OverlapStrategy`
- `RangeOverlapInfo`
- `RangeOverlapStrategy`
- `RisingWave`
- `Some`
- `SstableInfo`
- `as_mut`
- `as_ref`
- `check_base_level_overlap`
- `check_multiple_include`
- `check_multiple_overlap`
- `check_overlap`
- `check_overlap_with_range`
- `check_table_overlap`
- `clone`
- `cloned`
- `collect_vec`
- `compare_encoded_full_key`
- `compare_right_with`
- `create_overlap_info`
- `default`
- `derive`
- `filter`
- `full_key_extend`
- `is_empty`
- `iter`
- `key_range`
- `len`
- `overlap_begin`
- `overlap_end`
- `partition_point`
- `risingwave_hummock_sdk`
- `sstable_info`
- `sstable_overlap`
- `table_status`
- `target_range`
- `to_vec`
- `update`

## Code Structure

### Functions/Methods (15 found)

- `check_overlap()`
- `check_multiple_overlap()`
- `check_multiple_include()`
- `update()`
- `check_overlap()`
- `check_base_level_overlap()`
- `check_overlap_with_range()`
- `create_overlap_info()`
- `check_overlap()`
- `check_multiple_overlap()`
- `check_multiple_include()`
- `update()`
- `check_overlap()`
- `create_overlap_info()`
- `check_table_overlap()`

### Types/Classes (4 found)

- `OverlapInfo`
- `OverlapStrategy`
- `RangeOverlapInfo`
- `RangeOverlapStrategy`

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
