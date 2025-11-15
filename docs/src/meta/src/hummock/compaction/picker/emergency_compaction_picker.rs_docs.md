# Documentation: emergency_compaction_picker.rs

## File Metadata
- **Path:** `src/meta/src/hummock/compaction/picker/emergency_compaction_picker.rs`
- **Type:** .rs
- **Size:** 4459 characters, 117 lines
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

use risingwave_hummock_sdk::level::Levels;
use risingwave_pb::hummock::{CompactionConfig, LevelType};

use super::{
    CompactionInput, CompactionPicker, CompactionTaskValidator, LevelCompactionPicker,
    LocalPickerStatistic, TierCompactionPicker,
};
use crate::hummock::compaction::CompactionDeveloperConfig;
use crate::hummock::compaction::picker::intra_compaction_picker::WholeLevelCompactionPicker;
use crate::hummock::level_handler::LevelHandler;

pub struct EmergencyCompactionPicker {
    target_level: usize,
    config: Arc<CompactionConfig>,
    developer_config: Arc<CompactionDeveloperConfig>,
}

impl EmergencyCompactionPicker {
    pub fn new(
        target_level: usize,
        config: Arc<CompactionConfig>,
        developer_config: Arc<CompactionDeveloperConfig>,
    ) -> Self {
        Self {
            target_level,
            config,
            developer_config,
        }
    }

    pub fn pick_compaction(
        &self,
        levels: &Levels,
        level_handlers: &[LevelHandler],
        stats: &mut LocalPickerStatistic,
    ) -> Option<CompactionInput> {
        let unused_validator = Arc::new(CompactionTaskValidator::unused());
        let l0 = &levels.l0;
        let overlapping_count = l0
            .sub_levels
            .iter()
            .filter(|level| level.level_type == LevelType::Overlapping)
            .count();
        let no_overlap_count = l0
            .sub_levels
            .iter()
            .filter(|level| {
                level.level_type == LevelType::Nonoverlapping && level.vnode_partition_count == 0
            })
            .count();
        let partitioned_count = l0
            .sub_levels
            .iter()
            .filter(|level| {
                level.level_type == LevelType::Nonoverlapping && level.vnode_partition_count > 0
            })
            .count();
        // We trigger `EmergencyCompactionPicker` only when some unexpected condition cause the number of l0 levels increase and the origin strategy
        // can not compact those data to lower level. But if most of these levels are overlapping level, it is dangerous to compact small data of non-overlapping sub level
        // to base level, it will cost a lot of compactor resource because of large write-amplification.
        if (self.config.split_weight_by_vnode == 0 && no_overlap_count > overlapping_count)
            || (self.config.split_weight_by_vnode > 0
                && partitioned_count > no_overlap_count
                && partitioned_count > overlapping_count)
        {
            let mut base_level_compaction_picker = LevelCompactionPicker::new_with_validator(
                self.target_level,
                self.config.clone(),
                unused_validator.clone(),
                self.developer_config.clone(),
            );

            if let Some(ret) =
                base_level_compaction_picker.pick_compaction(levels, level_handlers, stats)
            {
                return Some(ret);
            }
        }
        if self.config.split_weight_by_vnode > 0
            && no_overlap_count > partitioned_count
            && no_overlap_count > overlapping_count
        {
            let intral_level_compaction_picker =
                WholeLevelCompactionPicker::new(self.config.clone(), unused_validator.clone());

            if let Some(ret) = intral_level_compaction_picker.pick_whole_level(
                &levels.l0,
                &level_handlers[0],
                self.config.split_weight_by_vnode,
                stats,
            ) {
                return Some(ret);
            }
        }
        let mut tier_compaction_picker =
            TierCompactionPicker::new_with_validator(self.config.clone(), unused_validator);

        tier_compaction_picker.pick_compaction(levels, level_handlers, stats)
    }
}

```

## High-Level Overview

This file (`emergency_compaction_picker.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 117
- Total characters: 4459
- Identifiers found: 41

### Extracted Identifiers

The following 41 identifiers were extracted from this file:

- `CompactionConfig`
- `CompactionDeveloperConfig`
- `CompactionInput`
- `CompactionPicker`
- `CompactionTaskValidator`
- `EmergencyCompactionPicker`
- `LevelCompactionPicker`
- `LevelHandler`
- `LevelType`
- `LocalPickerStatistic`
- `RisingWave`
- `Some`
- `TierCompactionPicker`
- `WholeLevelCompactionPicker`
- `base_level_compaction_picker`
- `clone`
- `count`
- `developer_config`
- `filter`
- `intra_compaction_picker`
- `intral_level_compaction_picker`
- `iter`
- `level_handler`
- `level_handlers`
- `level_type`
- `new`
- `new_with_validator`
- `no_overlap_count`
- `overlapping_count`
- `partitioned_count`
- `pick_compaction`
- `pick_whole_level`
- `risingwave_hummock_sdk`
- `risingwave_pb`
- `split_weight_by_vnode`
- `sub_levels`
- `target_level`
- `tier_compaction_picker`
- `unused`
- `unused_validator`
- `vnode_partition_count`

## Code Structure

### Functions/Methods (2 found)

- `new()`
- `pick_compaction()`

### Types/Classes (1 found)

- `EmergencyCompactionPicker`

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
