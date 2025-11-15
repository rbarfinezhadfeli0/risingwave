# Documentation: space_reclaim_selector.rs

## File Metadata
- **Path:** `src/meta/src/hummock/compaction/selector/space_reclaim_selector.rs`
- **Type:** .rs
- **Size:** 2892 characters, 80 lines
- **Language:** RS

## Original Source

```rs
//  Copyright 2025 RisingWave Labs
//
//  Licensed under the Apache License, Version 2.0 (the "License");
//  you may not use this file except in compliance with the License.
//  You may obtain a copy of the License at
//
//  http://www.apache.org/licenses/LICENSE-2.0
//
//  Unless required by applicable law or agreed to in writing, software
//  distributed under the License is distributed on an "AS IS" BASIS,
//  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
//  See the License for the specific language governing permissions and
//  limitations under the License.
//
// Copyright (c) 2011-present, Facebook, Inc.  All rights reserved.
// This source code is licensed under both the GPLv2 (found in the
// COPYING file in the root directory) and Apache 2.0 License
// (found in the LICENSE.Apache file in the root directory).

use std::collections::HashMap;

use risingwave_hummock_sdk::HummockCompactionTaskId;
use risingwave_pb::hummock::compact_task;

use super::{CompactionSelector, DynamicLevelSelectorCore};
use crate::hummock::compaction::picker::{SpaceReclaimCompactionPicker, SpaceReclaimPickerState};
use crate::hummock::compaction::selector::CompactionSelectorContext;
use crate::hummock::compaction::{CompactionTask, create_compaction_task};

#[derive(Default)]
pub struct SpaceReclaimCompactionSelector {
    state: HashMap<u64, SpaceReclaimPickerState>,
}

impl CompactionSelector for SpaceReclaimCompactionSelector {
    fn pick_compaction(
        &mut self,
        task_id: HummockCompactionTaskId,
        context: CompactionSelectorContext<'_>,
    ) -> Option<CompactionTask> {
        let CompactionSelectorContext {
            group,
            levels,
            member_table_ids,
            level_handlers,
            developer_config,
            ..
        } = context;
        let dynamic_level_core =
            DynamicLevelSelectorCore::new(group.compaction_config.clone(), developer_config);
        let mut picker = SpaceReclaimCompactionPicker::new(
            group.compaction_config.max_space_reclaim_bytes,
            member_table_ids
                .iter()
                .map(|table_id| table_id.table_id)
                .collect(),
        );
        let ctx = dynamic_level_core.calculate_level_base_size(levels);
        let state = self.state.entry(group.group_id).or_default();

        let compaction_input = picker.pick_compaction(levels, level_handlers, state)?;
        compaction_input.add_pending_task(task_id, level_handlers);

        Some(create_compaction_task(
            dynamic_level_core.get_config(),
            compaction_input,
            ctx.base_level,
            self.task_type(),
        ))
    }

    fn name(&self) -> &'static str {
        "SpaceReclaimCompaction"
    }

    fn task_type(&self) -> compact_task::TaskType {
        compact_task::TaskType::SpaceReclaim
    }
}

```

## High-Level Overview

This file (`space_reclaim_selector.rs`) is part of the RisingWave repository.

### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

## Detailed Analysis

### File Statistics
- Total lines: 80
- Total characters: 2892
- Identifiers found: 45

### Extracted Identifiers

The following 45 identifiers were extracted from this file:

- `CompactionSelector`
- `CompactionSelectorContext`
- `CompactionTask`
- `Copyright`
- `DynamicLevelSelectorCore`
- `GPLv2`
- `HashMap`
- `HummockCompactionTaskId`
- `RisingWave`
- `Some`
- `SpaceReclaim`
- `SpaceReclaimCompaction`
- `SpaceReclaimCompactionPicker`
- `SpaceReclaimCompactionSelector`
- `SpaceReclaimPickerState`
- `TaskType`
- `add_pending_task`
- `base_level`
- `calculate_level_base_size`
- `clone`
- `collect`
- `compact_task`
- `compaction_config`
- `compaction_input`
- `create_compaction_task`
- `derive`
- `developer_config`
- `dynamic_level_core`
- `entry`
- `get_config`
- `group_id`
- `iter`
- `level_handlers`
- `map`
- `max_space_reclaim_bytes`
- `member_table_ids`
- `name`
- `new`
- `or_default`
- `pick_compaction`
- `risingwave_hummock_sdk`
- `risingwave_pb`
- `table_id`
- `task_id`
- `task_type`

## Code Structure

### Functions/Methods (3 found)

- `pick_compaction()`
- `name()`
- `task_type()`

### Types/Classes (1 found)

- `SpaceReclaimCompactionSelector`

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
