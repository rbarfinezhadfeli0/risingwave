# Documentation: mod.rs

## File Metadata
- **Path:** `src/meta/src/hummock/compaction/picker/mod.rs`
- **Type:** .rs
- **Size:** 3504 characters, 99 lines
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

mod base_level_compaction_picker;
mod emergency_compaction_picker;
mod intra_compaction_picker;
mod manual_compaction_picker;
mod min_overlap_compaction_picker;
mod space_reclaim_compaction_picker;
mod tier_compaction_picker;
mod tombstone_reclaim_compaction_picker;
mod trivial_move_compaction_picker;
mod ttl_reclaim_compaction_picker;

mod compaction_task_validator;
mod vnode_watermark_picker;

pub use base_level_compaction_picker::LevelCompactionPicker;
pub use compaction_task_validator::{CompactionTaskValidator, ValidationRuleType};
pub use emergency_compaction_picker::EmergencyCompactionPicker;
pub use intra_compaction_picker::IntraCompactionPicker;
pub use manual_compaction_picker::ManualCompactionPicker;
pub use min_overlap_compaction_picker::MinOverlappingPicker;
use risingwave_hummock_sdk::level::{InputLevel, Levels};
pub use space_reclaim_compaction_picker::{SpaceReclaimCompactionPicker, SpaceReclaimPickerState};
pub use tier_compaction_picker::TierCompactionPicker;
pub use tombstone_reclaim_compaction_picker::{
    TombstoneReclaimCompactionPicker, TombstoneReclaimPickerState,
};
pub use trivial_move_compaction_picker::TrivialMovePicker;
pub use ttl_reclaim_compaction_picker::{TtlPickerState, TtlReclaimCompactionPicker};
pub use vnode_watermark_picker::VnodeWatermarkCompactionPicker;

use crate::hummock::level_handler::LevelHandler;

#[derive(Default, Debug)]
pub struct LocalPickerStatistic {
    pub skip_by_write_amp_limit: u64,
    pub skip_by_count_limit: u64,
    pub skip_by_pending_files: u64,
    pub skip_by_overlapping: u64,
}

#[derive(Default, Debug)]
pub struct CompactionInput {
    pub input_levels: Vec<InputLevel>,
    pub target_level: usize,
    pub target_sub_level_id: u64,
    pub select_input_size: u64,
    pub target_input_size: u64,
    pub total_file_count: u64,
    pub vnode_partition_count: u32,
}

impl CompactionInput {
    pub fn add_pending_task(&self, task_id: u64, level_handlers: &mut [LevelHandler]) {
        let mut has_l0 = false;
        for level in &self.input_levels {
            if level.level_idx != 0 {
                level_handlers[level.level_idx as usize].add_pending_task(
                    task_id,
                    self.target_level,
                    &level.table_infos,
                );
            } else {
                has_l0 = true;
            }
        }
        if has_l0 {
            let table_infos = self
                .input_levels
                .iter()
                .filter(|level| level.level_idx == 0)
                .flat_map(|level| level.table_infos.iter());
            level_handlers[0].add_pending_task(task_id, self.target_level, table_infos);
        }
    }
}

pub trait CompactionPicker {
    fn pick_compaction(
        &mut self,
        levels: &Levels,
        level_handlers: &[LevelHandler],
        stats: &mut LocalPickerStatistic,
    ) -> Option<CompactionInput>;
}

```

## High-Level Overview

This file (`mod.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 99
- Total characters: 3504
- Identifiers found: 57

### Extracted Identifiers

The following 57 identifiers were extracted from this file:

- `CompactionInput`
- `CompactionPicker`
- `CompactionTaskValidator`
- `EmergencyCompactionPicker`
- `InputLevel`
- `IntraCompactionPicker`
- `LevelCompactionPicker`
- `LevelHandler`
- `LocalPickerStatistic`
- `ManualCompactionPicker`
- `MinOverlappingPicker`
- `RisingWave`
- `SpaceReclaimCompactionPicker`
- `SpaceReclaimPickerState`
- `TierCompactionPicker`
- `TombstoneReclaimCompactionPicker`
- `TombstoneReclaimPickerState`
- `TrivialMovePicker`
- `TtlPickerState`
- `TtlReclaimCompactionPicker`
- `ValidationRuleType`
- `VnodeWatermarkCompactionPicker`
- `add_pending_task`
- `base_level_compaction_picker`
- `compaction_task_validator`
- `derive`
- `emergency_compaction_picker`
- `filter`
- `flat_map`
- `input_levels`
- `intra_compaction_picker`
- `iter`
- `level_handler`
- `level_handlers`
- `level_idx`
- `manual_compaction_picker`
- `min_overlap_compaction_picker`
- `pick_compaction`
- `risingwave_hummock_sdk`
- `select_input_size`
- `skip_by_count_limit`
- `skip_by_overlapping`
- `skip_by_pending_files`
- `skip_by_write_amp_limit`
- `space_reclaim_compaction_picker`
- `table_infos`
- `target_input_size`
- `target_level`
- `target_sub_level_id`
- `task_id`

_(... and 7 more)_

## Code Structure

### Functions/Methods (2 found)

- `add_pending_task()`
- `pick_compaction()`

### Types/Classes (3 found)

- `LocalPickerStatistic`
- `CompactionInput`
- `CompactionPicker`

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
