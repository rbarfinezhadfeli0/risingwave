# Documentation: tombstone_compaction_selector.rs

## File Metadata
- **Path:** `src/meta/src/hummock/compaction/selector/tombstone_compaction_selector.rs`
- **Type:** .rs
- **Size:** 2836 characters, 78 lines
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

use risingwave_hummock_sdk::HummockCompactionTaskId;
use risingwave_pb::hummock::compact_task;

use super::{CompactionSelector, DynamicLevelSelectorCore};
use crate::hummock::compaction::picker::{
    TombstoneReclaimCompactionPicker, TombstoneReclaimPickerState,
};
use crate::hummock::compaction::selector::CompactionSelectorContext;
use crate::hummock::compaction::{CompactionTask, create_compaction_task, create_overlap_strategy};

#[derive(Default)]
pub struct TombstoneCompactionSelector {
    state: HashMap<u64, TombstoneReclaimPickerState>,
}

impl CompactionSelector for TombstoneCompactionSelector {
    fn pick_compaction(
        &mut self,
        task_id: HummockCompactionTaskId,
        context: CompactionSelectorContext<'_>,
    ) -> Option<CompactionTask> {
        let CompactionSelectorContext {
            group,
            levels,
            level_handlers,
            developer_config,
            ..
        } = context;
        if group.compaction_config.tombstone_reclaim_ratio == 0 {
            // it might cause full-compaction when tombstone_reclaim_ratio == 0
            return None;
        }

        let dynamic_level_core =
            DynamicLevelSelectorCore::new(group.compaction_config.clone(), developer_config);
        let ctx = dynamic_level_core.calculate_level_base_size(levels);
        let picker = TombstoneReclaimCompactionPicker::new(
            create_overlap_strategy(group.compaction_config.compaction_mode()),
            group.compaction_config.tombstone_reclaim_ratio as u64,
            group.compaction_config.tombstone_reclaim_ratio as u64 / 2,
        );
        let state = self.state.entry(group.group_id).or_default();
        let compaction_input = picker.pick_compaction(levels, level_handlers, state)?;
        compaction_input.add_pending_task(task_id, level_handlers);

        Some(create_compaction_task(
            group.compaction_config.as_ref(),
            compaction_input,
            ctx.base_level,
            self.task_type(),
        ))
    }

    fn name(&self) -> &'static str {
        "TombstoneCompaction"
    }

    fn task_type(&self) -> compact_task::TaskType {
        compact_task::TaskType::Tombstone
    }
}

```

## High-Level Overview

This file (`tombstone_compaction_selector.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 78
- Total characters: 2836
- Identifiers found: 39

### Extracted Identifiers

The following 39 identifiers were extracted from this file:

- `CompactionSelector`
- `CompactionSelectorContext`
- `CompactionTask`
- `DynamicLevelSelectorCore`
- `HashMap`
- `HummockCompactionTaskId`
- `RisingWave`
- `Some`
- `TaskType`
- `TombstoneCompaction`
- `TombstoneCompactionSelector`
- `TombstoneReclaimCompactionPicker`
- `TombstoneReclaimPickerState`
- `add_pending_task`
- `as_ref`
- `base_level`
- `calculate_level_base_size`
- `clone`
- `compact_task`
- `compaction_config`
- `compaction_input`
- `compaction_mode`
- `create_compaction_task`
- `create_overlap_strategy`
- `derive`
- `developer_config`
- `dynamic_level_core`
- `entry`
- `group_id`
- `level_handlers`
- `name`
- `new`
- `or_default`
- `pick_compaction`
- `risingwave_hummock_sdk`
- `risingwave_pb`
- `task_id`
- `task_type`
- `tombstone_reclaim_ratio`

## Code Structure

### Functions/Methods (3 found)

- `pick_compaction()`
- `name()`
- `task_type()`

### Types/Classes (1 found)

- `TombstoneCompactionSelector`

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
